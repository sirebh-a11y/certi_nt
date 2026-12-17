"""Impol: isolate a rejected certificate without losing the batch or re-reading it."""
import hashlib
import io
import json
import unittest
from contextlib import ExitStack
from types import SimpleNamespace as NS
from unittest.mock import patch

from fastapi import UploadFile
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.database import Base
from app.core.departments.models import Department  # noqa: F401
from app.core.users.models import User  # noqa: F401
from app.modules.notes.models import AcquisitionRowNoteTemplate, NoteTemplate  # noqa: F401
from app.modules.suppliers.models import Supplier
from app.modules.acquisition import service as s, certificate_ai_reuse as reuse
from app.modules.acquisition.models import (
    AcquisitionRow, AcquisitionUploadBatch, AutonomousProcessingRun, Document, DocumentPage,
)


class ImpolUploadTest(unittest.TestCase):
    def setUp(self):
        engine = create_engine("sqlite:///:memory:")
        self.addCleanup(engine.dispose)
        Base.metadata.create_all(engine)
        self.sessions = sessionmaker(bind=engine, autoflush=False)
        self.db = self.sessions()
        self.addCleanup(self.db.close)
        self.db.add_all([Supplier(id=5, ragione_sociale="Impol d.o.o."), AcquisitionUploadBatch(id="impol")])
        self.db.commit()
        self.blocked = set()
        self.masked = []
        self.ai = []

    def doc(self, number, kind="certificato", archive=False):
        name = f"CQF_{number}.pdf" if kind == "certificato" else f"{number}-11.pdf"
        doc = Document(fornitore_id=5, tipo_documento=kind, nome_file_originale=name,
                       storage_key=name, hash_file=hashlib.sha256(name.encode()).hexdigest(),
                       numero_pagine=1, stato_upload="persistente" if archive else "temporaneo",
                       stato_elaborazione="letto" if archive else "caricato",
                       upload_batch_id=None if archive else "impol")
        self.db.add(doc)
        self.db.flush()
        text = f"Inspection certificate\nNo. {number}" if kind == "certificato" else f"DDT {number}-11"
        self.db.add(DocumentPage(document_id=doc.id, numero_pagina=1, ocr_text=text,
                                 immagine_pagina_storage_key=name + ".png"))
        self.db.commit()
        return doc.id

    def crops(self, pages):
        page = pages[0]
        self.masked.append(page.document_id)
        if page.document_id in self.blocked:
            raise s.ImpolMaskReviewRequired("intestazione del certificato non riconosciuta")
        return {"p1": {"page_number": 1, "page_id": page.id, "role": "certificate_core_context"}}

    def extract(self, images, **kwargs):
        page = self.db.get(DocumentPage, images["p1"]["page_id"])
        doc = self.db.get(Document, page.document_id)
        number = doc.nome_file_originale[4:9]
        self.ai.append(doc.id)
        return {"core": {"numero_certificato": number, "ordine_cliente": number,
                         "packing_list_no": number, "lega": "6082", "colata": "A" + number,
                         "diameter_raw": "60", "peso_netto": "13492" if number == "31482" else "1000"}}

    def ddt_rows(self, db, ddt_document, run_id, **kwargs):
        number = ddt_document.nome_file_originale[:5]
        row = AcquisitionRow(document_ddt_id=ddt_document.id, fornitore_id=5, ai_processing_run_id=run_id,
                             ai_processing_status="in_lavorazione", ordine=number, lega_base="6082",
                             diametro="60", colata="A" + number, ddt=number + "-11",
                             peso="12220" if number == "31482" else "1000")
        db.add(row)
        db.commit()
        return [row], 1

    def process(self):
        run = AutonomousProcessingRun(upload_batch_id="impol")
        self.db.add(run)
        self.db.commit()
        run_id = run.id
        with ExitStack() as stack:
            def replace(name, **kwargs):
                return stack.enter_context(patch.object(s, name, **kwargs))
            replace("SessionLocal", side_effect=self.sessions)
            replace("prepare_document_for_reader", side_effect=lambda db, doc: doc)
            replace("build_document_row_split_plan", return_value=NS(row_split_candidates=[]))
            replace("_ensure_autonomous_rows_with_ai", side_effect=self.ddt_rows)
            replace("_build_impol_certificate_safe_crops", side_effect=self.crops)
            replace("_extract_impol_certificate_payload_from_openai", side_effect=self.extract)
            client = replace("_make_openai_client", side_effect=AssertionError("unexpected live call"))
            notify = replace("_send_autonomous_run_notification")
            stack.enter_context(patch.object(s.log_service, "record"))
            s.run_autonomous_processing(run_id=run_id, ddt_document_ids=[], certificate_document_ids=[],
                actor_id=None, actor_email="test@example.invalid", openai_api_key="unused",
                use_ddt_vision=True, use_ai_intervention=True)
            client.assert_not_called()
        self.db.expire_all()
        result = self.db.get(AutonomousProcessingRun, run_id)
        self.assertEqual(result.stato, "completato", result.ultimo_errore)
        self.assertTrue(notify.call_args.kwargs["success"])
        self.failures = notify.call_args.kwargs["failed_items"]
        return result

    def test_mixed_batch_keeps_good_matches_and_rejects_wrong_weight(self):
        ddts = [self.doc(n, "ddt") for n in (31482, 31486, 31487)]
        mismatch, bad, good = [self.doc(n) for n in (31482, 31487, 31486)]
        self.blocked.add(bad)
        result = self.process()
        self.assertEqual(self.masked, [mismatch, bad, good])
        self.assertEqual(self.ai, [mismatch, good])
        self.assertEqual(json.loads(result.certificate_document_ids), [mismatch, bad, good])
        self.assertEqual(result.totale_documenti_certificato, 3)
        self.assertEqual(len(self.failures), 1)
        self.assertIn("CQF_31487.pdf", result.ultimo_errore)
        self.assertIn("fallback manuale", result.ultimo_errore)
        with patch.object(s, "get_effective_email_settings", return_value=NS(mail_always_cc_email=None)), \
                patch.object(s.email_service, "send_notification") as send:
            s._send_autonomous_run_notification(db=self.db, run=result, actor_email="test@example.invalid",
                                                 success=True, failed_items=self.failures)
        message = send.call_args.args[0]
        self.assertIn("completato con errori", message.subject)
        self.assertEqual(message.body.count("CQF_31487.pdf"), 1)
        self.assertIn("fallback manuale", message.body)
        self.assertIn("da verificare", self.db.get(AcquisitionUploadBatch, "impol").message)
        for doc in self.db.query(Document):
            self.assertEqual(doc.stato_upload, "persistente")
            self.assertIsNone(doc.upload_batch_id)
            self.assertEqual(doc.stato_elaborazione, "errore" if doc.id == bad else "indicizzato")
        self.assertCountEqual([(r.document_ddt_id, r.document_certificato_id) for r in self.db.query(AcquisitionRow)],
                              [(ddts[0], None), (None, mismatch), (ddts[1], good), (ddts[2], None)])

    def test_only_bad_certificate_is_preserved_and_reused_for_manual_entry(self):
        bad = self.doc(31487)
        self.blocked.add(bad)
        result = self.process()
        self.assertEqual(self.masked, [bad])
        self.assertEqual(self.ai, [])
        self.assertEqual(result.righe_create, 0)
        self.assertEqual(self.db.get(Document, bad).stato_elaborazione, "errore")
        name = "CQF_31487.pdf"
        with patch.object(s.log_service, "record"):
            manual = s.upload_or_reuse_manual_document(self.db, tipo_documento="certificato", fornitore_id=5,
                actor_id=None, actor_email="test@example.invalid",
                uploaded_file=UploadFile(filename=name, file=io.BytesIO(name.encode())))
            s.create_manual_document_row(self.db, document=self.db.get(Document, bad),
                payload=s.ManualDocumentRowCreateRequest(side="certificato", fornitore_id=5,
                    fields={"cdq": "31487", "colata": "A31487", "peso": "2204"}),
                actor_id=None, actor_email="test@example.invalid")
        self.assertTrue(manual.reused_existing)
        self.assertEqual(manual.document.id, bad)
        self.assertEqual(self.db.query(Document).count(), 1)
        self.assertEqual(self.db.query(AcquisitionRow).one().document_certificato_id, bad)
        self.assertEqual(self.db.get(Document, bad).stato_elaborazione, "letto")
        self.assertTrue(s.automatic_ai_disabled(self.db, self.db.get(Document, bad)))

    def test_historical_certificate_failure_does_not_change_archive_or_supply_matches(self):
        old = self.doc(31487, archive=True)
        self.blocked.add(old)
        row = AcquisitionRow(fornitore_id=5, document_certificato_id=old, cdq="31487", ordine="31487",
                             lega_base="6082", diametro="60", colata="A31487", peso="1000")
        self.db.add(row)
        self.db.commit()
        ddt = self.doc(31487, "ddt")
        self.process()
        self.assertEqual(self.masked, [old])
        self.assertEqual(self.db.get(Document, old).stato_elaborazione, "letto")
        self.assertIsNone(row.document_ddt_id)
        self.assertEqual(row.peso, "1000")
        self.assertIsNone(self.db.query(AcquisitionRow).filter_by(document_ddt_id=ddt).one().document_certificato_id)

    def test_paid_reading_only_retries_save_and_can_finish(self):
        good = self.doc(31486)
        save = reuse._save
        attempts = []
        def delayed(*args, **kwargs):
            attempts.append(True)
            if len(attempts) <= 2:
                raise RuntimeError("unavailable")
            return save(*args, **kwargs)
        with patch.object(reuse, "_save", side_effect=delayed):
            self.process()
        self.assertEqual(len(attempts), 3)
        self.assertEqual(self.ai, [good])
        self.assertEqual(self.failures, [])
        self.assertEqual(self.db.get(Document, good).stato_elaborazione, "indicizzato")

    def test_permanent_save_failure_never_repeats_ai_or_marks_file_as_processed(self):
        bad = self.doc(31487)
        with patch.object(reuse, "_save", side_effect=RuntimeError("unavailable")):
            self.process()
        self.assertEqual(self.ai, [bad])
        self.assertEqual(self.db.query(AcquisitionRow).count(), 0)
        self.assertEqual(self.db.get(Document, bad).stato_elaborazione, "errore")
        self.assertIn("salvataggio non riuscito", self.failures[0]["reason"])

    def test_network_retry_can_still_succeed(self):
        good = self.doc(31486)
        extract = self.extract
        def delayed(*args, **kwargs):
            if len(self.masked) == 1:
                raise s.HTTPException(502, "connection timeout")
            return extract(*args, **kwargs)
        with patch.object(self, "extract", side_effect=delayed), patch.object(s.time, "sleep"):
            result = self.process()
        self.assertIsNone(result.ultimo_errore)
        self.assertEqual(self.masked, [good, good])
        self.assertEqual(self.ai, [good])
        self.assertEqual(self.failures, [])
        self.assertEqual(self.db.get(Document, good).stato_elaborazione, "indicizzato")

    def test_long_name_in_error_does_not_overflow_postgres_progress_column(self):
        bad = self.doc(31487)
        name = "CQF_31487_" + "A" * 241 + ".pdf"
        self.db.get(Document, bad).nome_file_originale = name
        self.blocked.add(bad)
        messages = []
        save = s._save_run
        def capture(*args, **kwargs):
            result = save(*args, **kwargs)
            messages.append(result.messaggio_corrente or "")
            return result
        with patch.object(s, "_save_run", side_effect=capture):
            result = self.process()
        self.assertTrue(all(len(m) <= 255 for m in messages))
        self.assertIn(name, result.ultimo_errore)
