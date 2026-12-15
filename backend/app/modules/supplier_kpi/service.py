from __future__ import annotations

import re
from calendar import monthrange
from collections import defaultdict
from dataclasses import dataclass, field
from datetime import date, datetime, timezone
from decimal import Decimal, InvalidOperation
from html import escape
from io import BytesIO
from math import ceil
from typing import Literal
from zipfile import ZIP_DEFLATED, ZipFile

from sqlalchemy import and_, or_
from sqlalchemy.orm import Session, joinedload, selectinload

from app.modules.acquisition.models import (
    AcquisitionHistoryEvent, AcquisitionRow, CertificateMatch, Document, DocumentEvidence,
)
from app.modules.acquisition.service import _compute_block_states, _is_row_documentally_confirmed
from app.modules.supplier_kpi.schemas import (
    SupplierKpiMetrics,
    SupplierKpiMonthBucket,
    SupplierKpiSummaryResponse,
    SupplierKpiSupplierBucket,
)
from app.modules.supplier_calendar.service import business_days_delta, load_non_working_dates_for_ranges

MONTH_LABELS = {
    1: "Gen",
    2: "Feb",
    3: "Mar",
    4: "Apr",
    5: "Mag",
    6: "Giu",
    7: "Lug",
    8: "Ago",
    9: "Set",
    10: "Ott",
    11: "Nov",
    12: "Dic",
}

QUARTER_MONTHS = {
    1: (1, 2, 3),
    2: (1, 2, 3, 4, 5, 6),
    3: (1, 2, 3, 4, 5, 6, 7, 8, 9),
    4: (1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12),
}

INVALID_SHEET_NAME_CHARS = set("[]:*?/\\")
MIN_EXCEL_COLUMN_WIDTH = 8.0
MAX_EXCEL_COLUMN_WIDTH = 48.0
EXCEL_COLUMN_WIDTH_PADDING = 2.0
EXCEL_FILTER_HEADER_PADDING = 4.0
DEFAULT_EXCEL_ROW_HEIGHT = 15.0
MAX_EXCEL_ROW_HEIGHT = 409.0
SUPPLIER_DETAIL_HEADER_ROW = 5
PENDING_PROPERTIES = "Da valutare – proprietà da completare"
PENDING_JUDGMENT = "Da valutare"

_POINT_DECIMAL = re.compile(
    r"(?P<prefix>(?:[<>]=?|[≤≥≈])?\s*[+-]?)(?P<whole>[0-9]*)\.(?P<fraction>[0-9]+)"
    r"(?P<suffix>(?:[eE][+-]?[0-9]+)?(?:\s*%)?)"
)

CHEMISTRY_EXPORT_FIELDS = [
    ("Si", ("si",)),
    ("Fe", ("fe",)),
    ("Cu", ("cu",)),
    ("Mn", ("mn",)),
    ("Mg", ("mg",)),
    ("Cr", ("cr",)),
    ("Ni", ("ni",)),
    ("Zn", ("zn",)),
    ("Ti", ("ti",)),
    ("Pb", ("pb",)),
    ("V", ("v",)),
    ("Bi", ("bi",)),
    ("Sn", ("sn",)),
    ("Zr", ("zr",)),
    ("Be", ("be",)),
    ("Zr+Ti", ("zr+ti", "zrti", "zr_ti")),
    ("Mn+Cr", ("mn+cr", "mncr", "mn_cr")),
    ("Bi+Pb", ("bi+pb", "bipb", "bi_pb")),
]

PROPERTY_EXPORT_FIELDS = [
    ("HB", ("hb",)),
    ("Rp0,2", ("rp0.2", "rp02", "rp0,2", "rp 0.2", "rp 0,2")),
    ("Rm", ("rm",)),
    ("A", ("a%", "a", "a5", "a5%")),
    ("Rp0,2/Rm", ("rp0.2/rm", "rp02/rm", "rp0,2/rm", "rp_rm", "rp/rm")),
    ("IACS%", ("iacs%", "iacs")),
]


@dataclass
class _Accumulator:
    kg: Decimal = Decimal("0")
    total: int = 0
    accepted: int = 0
    reserve: int = 0
    rejected: int = 0
    unvalued: int = 0
    delays: list[int] = field(default_factory=list)
    control_times: list[int] = field(default_factory=list)

    def add(self, row: AcquisitionRow, *, closed: bool, delay: int | None, control_time: int | None) -> None:
        if closed:
            self.total += 1
            self.kg += _parse_decimal(row.peso)

            if row.qualita_valutazione == "accettato":
                self.accepted += 1
            elif row.qualita_valutazione == "accettato_con_riserva":
                self.reserve += 1
            elif row.qualita_valutazione == "respinto":
                self.rejected += 1
            else:
                self.unvalued += 1

        if delay is not None:
            self.delays.append(delay)
        if control_time is not None:
            self.control_times.append(control_time)

    def to_metrics(self) -> SupplierKpiMetrics:
        return SupplierKpiMetrics(
            tonnellate=round(float(self.kg / Decimal("1000")), 3),
            lotti_totali=self.total,
            lotti_accettati=self.accepted,
            lotti_deroga=self.reserve,
            lotti_scarti=self.rejected,
            lotti_non_valutati=self.unvalued,
            ritardo_medio_giorni=_average(self.delays),
            tempo_medio_controllo_giorni=_average(self.control_times),
        )


def build_supplier_kpi_summary(
    db: Session,
    *,
    year: int,
    supplier_id: int | None = None,
    month: int | None = None,
    quarter: int | None = None,
) -> SupplierKpiSummaryResponse:
    period_months = _period_months(month=month, quarter=quarter)
    rows, pending_labels = _eligible_kpi_rows(db, year=year, supplier_id=supplier_id, period_months=period_months)
    return _summarize_kpi_rows(rows, year, supplier_id, period_months, _kpi_calendar(db, rows), pending_labels)


def _summarize_kpi_rows(
    rows: list[AcquisitionRow], year: int, supplier_id: int | None,
    period_months: tuple[int, ...], non_working_dates: set[date], pending_labels: dict[int, str],
) -> SupplierKpiSummaryResponse:
    total_accumulator = _Accumulator()
    supplier_accumulators: dict[tuple[int | None, str], _Accumulator] = defaultdict(_Accumulator)
    month_accumulators: dict[int, _Accumulator] = defaultdict(_Accumulator)

    for row in rows:
        closed = row.id not in pending_labels
        delay = _delay_value(row)
        control_time = _control_time_value(row, non_working_dates)
        if not closed and delay is None and control_time is None:
            continue
        supplier_name = _supplier_name(row)
        supplier_key = (row.fornitore_id, supplier_name)
        total_accumulator.add(row, closed=closed, delay=delay, control_time=control_time)
        supplier_accumulators[supplier_key].add(row, closed=closed, delay=delay, control_time=control_time)
        if row.qualita_data_ricezione:
            month_accumulators[row.qualita_data_ricezione.month].add(
                row, closed=closed, delay=delay, control_time=control_time,
            )

    by_supplier = [
        SupplierKpiSupplierBucket(supplier_id=key[0], fornitore=key[1], metrics=accumulator.to_metrics())
        for key, accumulator in supplier_accumulators.items()
    ]
    by_supplier.sort(key=lambda item: (-item.metrics.tonnellate, item.fornitore.lower()))

    by_month = [
        SupplierKpiMonthBucket(
            month=period_month,
            label=MONTH_LABELS[period_month],
            metrics=month_accumulators[period_month].to_metrics(),
        )
        for period_month in period_months
    ]

    return SupplierKpiSummaryResponse(
        year=year,
        supplier_id=supplier_id,
        generated_at=datetime.now(timezone.utc),
        totals=total_accumulator.to_metrics(),
        by_supplier=by_supplier,
        by_month=by_month,
    )


def build_supplier_kpi_xlsx(
    db: Session,
    *,
    year: int,
    supplier_id: int | None = None,
    month: int | None = None,
    quarter: int | None = None,
) -> bytes:
    period_label = _period_label(year=year, month=month, quarter=quarter)
    period_months = _period_months(month=month, quarter=quarter)
    detail_rows, pending_labels = _eligible_kpi_rows(
        db, year=year, supplier_id=supplier_id, period_months=period_months, for_export=True,
    )
    non_working_dates = _kpi_calendar(db, detail_rows)
    summary = _summarize_kpi_rows(detail_rows, year, supplier_id, period_months, non_working_dates, pending_labels)
    supplier_label = _supplier_name(detail_rows[0]) if supplier_id is not None and detail_rows else "Tutti i fornitori"

    sheets = [
        (
            "Sintesi periodo",
            [
                ["Periodo", period_label],
                ["Fornitore", supplier_label],
                [],
                ["Tonnellate", _format_decimal_it(summary.totals.tonnellate, digits=3)],
                ["Lotti totali", summary.totals.lotti_totali],
                ["Accettati", summary.totals.lotti_accettati],
                ["Accettati con riserva", summary.totals.lotti_deroga],
                ["Respinti", summary.totals.lotti_scarti],
                ["Ritardo medio", _format_decimal_it(summary.totals.ritardo_medio_giorni, digits=2), "giorni"],
                ["Tempo medio controllo", _format_decimal_it(summary.totals.tempo_medio_controllo_giorni, digits=2), "giorni lavorativi"],
            ],
        ),
        (
            "Fornitori",
            [
                [
                    "Fornitore",
                    "Tonnellate",
                    "Lotti",
                    "Accettati",
                    "Riserva",
                    "Respinti",
                    "Ritardo medio",
                    "Tempo controllo",
                ],
                *[
                    [
                        row.fornitore,
                        _format_decimal_it(row.metrics.tonnellate, digits=3),
                        row.metrics.lotti_totali,
                        row.metrics.lotti_accettati,
                        row.metrics.lotti_deroga,
                        row.metrics.lotti_scarti,
                        _format_decimal_it(row.metrics.ritardo_medio_giorni, digits=2),
                        _format_decimal_it(row.metrics.tempo_medio_controllo_giorni, digits=2),
                    ]
                    for row in summary.by_supplier
                ],
            ],
        ),
        (
            "Mesi",
            [
                ["Mese", "Lotti", "Accettati", "Riserva", "Respinti", "Tonnellate"],
                *[
                    [
                        row.label,
                        row.metrics.lotti_totali,
                        row.metrics.lotti_accettati,
                        row.metrics.lotti_deroga,
                        row.metrics.lotti_scarti,
                        _format_decimal_it(row.metrics.tonnellate, digits=3),
                    ]
                    for row in summary.by_month
                ],
            ],
        ),
    ]
    detail_sheets = _supplier_detail_sheets(
        detail_rows,
        period_label=period_label,
        supplier_label=supplier_label,
        non_working_dates=non_working_dates,
        pending_labels=pending_labels,
    )
    return _write_xlsx(
        [*sheets, *detail_sheets],
        filter_header_rows={name: SUPPLIER_DETAIL_HEADER_ROW for name, _ in detail_sheets},
        kpi_numbers=True,
    )


def _kpi_calendar(db: Session, rows: list[AcquisitionRow]) -> set[date]:
    return load_non_working_dates_for_ranges(
        db, [(row.qualita_data_ricezione, row.qualita_data_accettazione) for row in rows],
    )


def _eligible_kpi_rows(
    db: Session,
    *,
    year: int,
    supplier_id: int | None,
    period_months: tuple[int, ...],
    for_export: bool = False,
) -> tuple[list[AcquisitionRow], dict[int, str]]:
    open_candidate = and_(
        AcquisitionRow.qualita_valutazione.is_(None),
        AcquisitionRow.document_ddt_id.is_not(None),
        AcquisitionRow.document_certificato_id.is_not(None),
        AcquisitionRow.ai_processing_status.is_distinct_from("in_lavorazione"),
        AcquisitionRow.certificate_match.has(CertificateMatch.stato == "confermato"),
    )
    details = (
        selectinload(AcquisitionRow.values),
        joinedload(AcquisitionRow.ddt_document).joinedload(Document.supplier),
        joinedload(AcquisitionRow.certificate_document).joinedload(Document.supplier),
        joinedload(AcquisitionRow.certificate_match),
        selectinload(AcquisitionRow.history_events).load_only(AcquisitionHistoryEvent.blocco, AcquisitionHistoryEvent.azione),
        # The canonical match check only reads the text for Leichtmetall group markers.
        selectinload(AcquisitionRow.evidences).load_only(DocumentEvidence.tipo_evidenza),
    )
    # Months supplied by _period_months are contiguous (one month, cumulative quarter, or year).
    first, last = period_months[0], period_months[-1]
    start, end = date(year, first, 1), date(year, last, monthrange(year, last)[1])
    query = (
        db.query(AcquisitionRow)
        .options(joinedload(AcquisitionRow.supplier))
        .filter(or_(AcquisitionRow.validata_finale.is_(True), open_candidate))
        .filter(AcquisitionRow.qualita_data_ricezione.between(start, end))
    )
    if supplier_id is not None:
        query = query.filter(AcquisitionRow.fornitore_id == supplier_id)
    if for_export:
        query = query.options(*details)

    candidates = query.all()
    if not for_export:
        # Load the confirmation evidence in batches only for open rows. The summary
        # needs no document details for already closed lots, especially on year views.
        open_ids = [row.id for row in candidates if not row.validata_finale]
        for offset in range(0, len(open_ids), 500):
            db.query(AcquisitionRow).filter(AcquisitionRow.id.in_(open_ids[offset:offset + 500])).options(*details).all()

    # Classify once for each request: the same pending labels drive both detail and totals.
    rows: list[AcquisitionRow] = []
    pending_labels: dict[int, str] = {}
    for row in candidates:
        if not row.validata_finale:
            blocks = _compute_block_states(row)
            if not _is_row_documentally_confirmed(blocks) or blocks["chimica"] != "verde" or blocks["note"] != "verde":
                continue
            pending_labels[row.id] = PENDING_JUDGMENT if blocks["proprieta"] == "verde" else PENDING_PROPERTIES
        rows.append(row)
    rows.sort(key=lambda row: (_supplier_name(row).lower(), row.qualita_data_ricezione or date.min, row.id))
    return rows, pending_labels


def _supplier_detail_sheets(
    rows: list[AcquisitionRow],
    *,
    period_label: str,
    supplier_label: str,
    non_working_dates: set[date] | None = None,
    pending_labels: dict[int, str] | None = None,
) -> list[tuple[str, list[list[object]]]]:
    rows_by_supplier: dict[tuple[int | None, str], list[AcquisitionRow]] = defaultdict(list)
    for row in rows:
        rows_by_supplier[(row.fornitore_id, _supplier_name(row))].append(row)

    sheets: list[tuple[str, list[list[object]]]] = []
    used_names = {"Sintesi periodo", "Fornitori", "Mesi"}
    for (_supplier_id, name), supplier_rows in sorted(rows_by_supplier.items(), key=lambda item: item[0][1].lower()):
        sheet_name = _unique_sheet_name(_sanitize_sheet_name(name), used_names)
        used_names.add(sheet_name)
        sheets.append(
            (
                sheet_name,
                _supplier_detail_rows(
                    supplier_rows,
                    period_label=period_label,
                    supplier_label=name if supplier_label == "Tutti i fornitori" else supplier_label,
                    non_working_dates=non_working_dates,
                    pending_labels=pending_labels,
                ),
            )
        )
    return sheets


def _supplier_detail_rows(
    rows: list[AcquisitionRow],
    *,
    period_label: str,
    supplier_label: str,
    non_working_dates: set[date] | None = None,
    pending_labels: dict[int, str] | None = None,
) -> list[list[object]]:
    pending_labels = pending_labels or {}
    headers = [
        "N.",
        "Data ricezione",
        "Data accettazione",
        "Fornitore",
        "Lega",
        "Ø",
        "CDQ",
        "Colata",
        "DDT",
        "Peso Kg",
        "Vs. ODV",
        "Data richiesta",
        "Tipo estrusione",
        "Valutazione",
        "N° colli",
        "Note",
        "Ritardo giorni",
        "Tempo controllo giorni",
        *[label for label, _aliases in CHEMISTRY_EXPORT_FIELDS],
        *[label for label, _aliases in PROPERTY_EXPORT_FIELDS],
    ]
    table_rows = [
        [
            row.id,
            _format_date(row.qualita_data_ricezione),
            _format_date(row.qualita_data_accettazione),
            _supplier_name(row),
            _clean_cell(row.lega_base or row.lega_designazione),
            _format_export_measure(row.diametro),
            _clean_cell(row.cdq),
            _clean_cell(row.colata),
            _clean_cell(row.ddt),
            _format_export_measure(row.peso, weight=True),
            _clean_cell(row.ordine),
            _format_date(row.qualita_data_richiesta),
            _quality_control_type_label(row.qualita_tipo_controllo),
            pending_labels.get(row.id) or _quality_label(row.qualita_valutazione),
            row.qualita_numero_colli if row.qualita_numero_colli is not None else "",
            _clean_cell(row.qualita_note),
            _delay_days(row),
            _control_time_days(row, non_working_dates, missing="" if row.id in pending_labels else "-"),
            *[_read_value(row, "chimica", aliases) for _label, aliases in CHEMISTRY_EXPORT_FIELDS],
            *[_read_value(row, "proprieta", aliases, confirmed_only=pending_labels.get(row.id) == PENDING_PROPERTIES)
              for _label, aliases in PROPERTY_EXPORT_FIELDS],
        ]
        for row in rows
    ]
    return [
        ["Fornitore", supplier_label],
        ["Periodo", period_label],
        ["Righe", len(rows)],
        [],
        headers,
        *table_rows,
    ]


def _sanitize_sheet_name(name: str) -> str:
    sanitized = "".join("_" if char in INVALID_SHEET_NAME_CHARS else char for char in name).strip()
    return (sanitized or "Fornitore")[:31]


def _unique_sheet_name(name: str, used_names: set[str]) -> str:
    if name not in used_names:
        return name
    base = name[:28].rstrip() or "Foglio"
    counter = 2
    while True:
        candidate = f"{base}_{counter}"[:31]
        if candidate not in used_names:
            return candidate
        counter += 1


def _read_value(row: AcquisitionRow, block: str, aliases: tuple[str, ...], *, confirmed_only: bool = False) -> str:
    alias_keys = {_field_key(alias) for alias in aliases}
    for value in row.values:
        if confirmed_only and value.stato != "confermato":
            continue
        if _field_key(value.blocco) == _field_key(block) and _field_key(value.campo) in alias_keys:
            return _format_export_measure(value.valore_finale or value.valore_standardizzato or value.valore_grezzo)
    return "-"


def _field_key(value: str | None) -> str:
    if value is None:
        return ""
    return "".join(char.lower() for char in str(value).strip() if char.isalnum())


def _format_date(value: date | None) -> str:
    if value is None:
        return "-"
    return value.strftime("%d/%m/%Y")


def _clean_cell(value: object | None) -> str:
    if value is None:
        return "-"
    text = str(value).strip()
    return text if text else "-"


def _format_export_measure(value: object | None, *, weight: bool = False) -> str:
    """Apply the system decimal-comma convention to KPI measures, not to arbitrary text."""
    text = _clean_cell(value)
    match = _POINT_DECIMAL.fullmatch(text)
    if match is None:
        return text
    prefix, whole, fraction, suffix = match.groups()
    if weight and not suffix and prefix in {"", "+", "-"} and len(fraction) == 3:
        # KPI weight totals already interpret these legacy values as grouped
        # kilograms (e.g. 6.958 -> 6958). Do not reinterpret them in the display.
        return text
    return f"{prefix}{whole or '0'},{fraction}{suffix}"


def _quality_label(value: str | None) -> str:
    labels = {
        "accettato": "Accettato",
        "accettato_con_riserva": "Accettato con riserva",
        "respinto": "Respinto",
    }
    return labels.get(value or "", _clean_cell(value))


def _quality_control_type_label(value: str | None) -> str:
    labels = {
        "diretta": "Diretta",
        "inversa": "Inversa",
        "billetta": "Billetta",
    }
    return labels.get(value or "", "")


def _delay_value(row: AcquisitionRow) -> int | None:
    if row.qualita_data_ricezione is None or row.qualita_data_richiesta is None:
        return None
    return (row.qualita_data_ricezione - row.qualita_data_richiesta).days


def _control_time_value(row: AcquisitionRow, non_working_dates: set[date] | None = None) -> int | None:
    if row.qualita_data_ricezione is None or row.qualita_data_accettazione is None:
        return None
    return business_days_delta(row.qualita_data_ricezione, row.qualita_data_accettazione, non_working_dates)


def _delay_days(row: AcquisitionRow) -> str:
    value = _delay_value(row)
    return "-" if value is None else str(value)


def _control_time_days(row: AcquisitionRow, non_working_dates: set[date] | None = None, *, missing: str = "-") -> str:
    value = _control_time_value(row, non_working_dates)
    return missing if value is None else str(value)


def _supplier_name(row: AcquisitionRow) -> str:
    if row.supplier and row.supplier.ragione_sociale:
        return row.supplier.ragione_sociale
    if row.fornitore_raw:
        return row.fornitore_raw
    return "Senza fornitore"


def _period_months(*, month: int | None, quarter: int | None) -> tuple[int, ...]:
    if month is not None:
        return (month,)
    if quarter is not None:
        return QUARTER_MONTHS.get(quarter, tuple(range(1, 13)))
    return tuple(range(1, 13))


def _period_label(*, year: int, month: int | None, quarter: int | None) -> str:
    if month is not None:
        return f"{MONTH_LABELS.get(month, 'Mese')} {year}"
    if quarter is not None:
        return f"Q{quarter} {year}"
    return f"Tutto anno {year}"


def _format_decimal_it(value: float | None, *, digits: int) -> str:
    if value is None:
        return "-"
    return f"{value:.{digits}f}".replace(".", ",")


_NumberKind = Literal["integer", "measure", "weight", "percent_points"]
_IT_XLSX_DECIMAL = re.compile(r"[+-]?(?:[0-9]+(?:,[0-9]+)?|,[0-9]+)(?:[eE][+-]?[0-9]{1,3})?")
_IT_XLSX_GROUPED = re.compile(
    r"[+-]?[0-9]{1,3}(?P<separator>[. \u00a0\u202f])[0-9]{3}(?:(?P=separator)[0-9]{3})*(?:,[0-9]+)?"
)

_KPI_DETAILS: dict[str, _NumberKind] = {
    "Ø": "measure", "Peso Kg": "weight", "N° colli": "integer",
    "Ritardo giorni": "integer", "Tempo controllo giorni": "integer",
    **{label: "percent_points" for label, _ in CHEMISTRY_EXPORT_FIELDS},
    **{label: "measure" for label, _ in PROPERTY_EXPORT_FIELDS},
    "A": "percent_points", "IACS%": "percent_points",
}
_KPI_SUMMARY: dict[str, _NumberKind] = {
    "Tonnellate": "measure", "Ritardo medio": "measure", "Tempo medio controllo": "measure",
    "Lotti totali": "integer", "Accettati": "integer", "Accettati con riserva": "integer", "Respinti": "integer",
}
_KPI_BUCKETS: dict[str, _NumberKind] = {
    "Tonnellate": "measure", "Ritardo medio": "measure", "Tempo controllo": "measure",
    "Lotti": "integer", "Accettati": "integer", "Riserva": "integer", "Respinti": "integer",
}


@dataclass(frozen=True)
class _KpiNumberCells:
    header_row: int = 0
    columns: dict[int, _NumberKind] = field(default_factory=dict)
    cells: dict[tuple[int, int], _NumberKind] = field(default_factory=dict)

    def kind_at(self, row: int, column: int) -> _NumberKind | None:
        return self.cells.get((row, column)) or (self.columns.get(column) if row > self.header_row else None)


def _kpi_number_cells(name: str, rows: list[list[object]], detail_header: int | None) -> _KpiNumberCells:
    if detail_header is not None and 1 <= detail_header <= len(rows):
        return _KpiNumberCells(
            detail_header,
            {i: _KPI_DETAILS[label] for i, label in enumerate(rows[detail_header - 1], 1)
             if isinstance(label, str) and label in _KPI_DETAILS},
            {(3, 2): "integer"},
        )
    if name == "Sintesi periodo":
        return _KpiNumberCells(cells={
            (i, 2): _KPI_SUMMARY[row[0]] for i, row in enumerate(rows, 1)
            if len(row) >= 2 and isinstance(row[0], str) and row[0] in _KPI_SUMMARY
        })
    if rows and name in {"Fornitori", "Mesi"}:
        return _KpiNumberCells(1, {
            i: _KPI_BUCKETS[label] for i, label in enumerate(rows[0], 1)
            if isinstance(label, str) and label in _KPI_BUCKETS
        })
    return _KpiNumberCells()


def _xlsx_number(formatted: str, kind: _NumberKind) -> tuple[Decimal, str] | None:
    """Encode an unambiguous, already formatted KPI value as an Excel number."""
    number = formatted.strip()
    suffix = ""
    if kind == "percent_points" and number.endswith("%"):
        without_percent = number[:-1].rstrip()
        # A bare 12,5 and an explicit 12,5% represent the same number in these columns.
        # Quote the symbol in the display format so Excel does not multiply by 100.
        suffix = '"%"' if without_percent == number[:-1] else '" %"'
        number = without_percent
    if kind == "integer" and re.fullmatch(r"[+-]?[0-9]+", number) is None:
        return None

    grouped = _IT_XLSX_GROUPED.fullmatch(number)
    if kind == "weight" and grouped is not None and grouped["separator"] not in {".", " "}:
        return None  # The existing KPI weight total does not interpret non-breaking separators.
    if grouped is not None and (kind == "weight" or "," in number):
        number = number.replace(grouped["separator"], "")
    elif _IT_XLSX_DECIMAL.fullmatch(number) is None:
        return None

    mantissa, exponent, exp_value = number.lower().partition("e")
    if kind == "weight" and exponent:
        # Older weight totals can treat some dotted mantissas as grouping.
        # The localized display no longer distinguishes these from decimal commas.
        return None
    decimals = len(mantissa.partition(",")[2])
    value = Decimal(number.replace(",", "."))
    significant_digits = len("".join(map(str, value.as_tuple().digits)).rstrip("0"))
    if decimals > 30 or significant_digits > 15 or not -307 <= value.adjusted() <= (307 if exponent else 14):
        return None  # Excel cannot safely preserve the value or its precision.
    # A number with an exponent retains scientific notation, not its expanded decimal.
    if exponent and abs(int(exp_value)) > 307:
        return None
    format_code = "#,##0" if grouped is not None else "0"
    if decimals:
        format_code += "." + "0" * decimals
    if exponent:
        format_code += "E+00"
    return value, format_code + suffix


@dataclass(frozen=True)
class _SheetTableFilter:
    header_row: int
    last_column: str
    last_row: int

    def range_ref(self, *, absolute: bool = False) -> str:
        marker = "$" if absolute else ""
        return f"{marker}A{marker}{self.header_row}:{marker}{self.last_column}{marker}{self.last_row}"


def _write_xlsx(
    sheets: list[tuple[str, list[list[object]]]],
    *,
    filter_header_rows: dict[str, int] | None = None,
    kpi_numbers: bool = False,
) -> bytes:
    output = BytesIO()
    with ZipFile(output, "w", ZIP_DEFLATED) as archive:
        archive.writestr(
            "_rels/.rels",
            """<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  <Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="xl/workbook.xml"/>
  <Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>
  <Relationship Id="rId3" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/extended-properties" Target="docProps/app.xml"/>
</Relationships>""",
        )
        generated_at = datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
        archive.writestr(
            "docProps/core.xml",
            f"""<?xml version="1.0" encoding="UTF-8"?>
<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance">
  <dc:creator>CertI_nt</dc:creator>
  <cp:lastModifiedBy>CertI_nt</cp:lastModifiedBy>
  <dcterms:created xsi:type="dcterms:W3CDTF">{generated_at}</dcterms:created>
  <dcterms:modified xsi:type="dcterms:W3CDTF">{generated_at}</dcterms:modified>
</cp:coreProperties>""",
        )
        archive.writestr(
            "docProps/app.xml",
            """<?xml version="1.0" encoding="UTF-8"?>
<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties" xmlns:vt="http://schemas.openxmlformats.org/officeDocument/2006/docPropsVTypes">
  <Application>CertI_nt</Application>
</Properties>""",
        )
        workbook_sheets = []
        workbook_rels = []
        overrides = []
        filter_names = []
        number_formats: dict[str, int] = {}
        for index, (name, rows) in enumerate(sheets, start=1):
            workbook_sheets.append(f'<sheet name="{escape(name)}" sheetId="{index}" r:id="rId{index}"/>')
            workbook_rels.append(
                f'<Relationship Id="rId{index}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/worksheet" Target="worksheets/sheet{index}.xml"/>'
            )
            overrides.append(
                f'<Override PartName="/xl/worksheets/sheet{index}.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.worksheet+xml"/>'
            )
            table_filter = None
            header_row = (filter_header_rows or {}).get(name)
            if header_row is not None and 1 <= header_row < len(rows) and rows[header_row - 1]:
                table_filter = _SheetTableFilter(header_row, _column_name(len(rows[header_row - 1])), len(rows))
                # Excel's hidden, sheet-local name for the same range, including names with apostrophes.
                sheet_ref = name.replace("'", "''")
                filter_name_ref = escape(f"'{sheet_ref}'!{table_filter.range_ref(absolute=True)}")
                filter_names.append(
                    f'<definedName name="_xlnm._FilterDatabase" localSheetId="{index - 1}" hidden="1">'
                    f"{filter_name_ref}</definedName>"
                )
            number_cells = _kpi_number_cells(name, rows, header_row) if kpi_numbers else None
            archive.writestr(
                f"xl/worksheets/sheet{index}.xml",
                _sheet_xml(rows, table_filter=table_filter, number_cells=number_cells, number_formats=number_formats),
            )

        book_views = "<bookViews><workbookView/></bookViews>" if filter_names else ""
        defined_names = f"<definedNames>{''.join(filter_names)}</definedNames>" if filter_names else ""

        archive.writestr(
            "[Content_Types].xml",
            f"""<?xml version="1.0" encoding="UTF-8"?>
<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">
  <Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>
  <Default Extension="xml" ContentType="application/xml"/>
  <Override PartName="/xl/workbook.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet.main+xml"/>
  <Override PartName="/xl/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.spreadsheetml.styles+xml"/>
  <Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>
  <Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>
  {''.join(overrides)}
</Types>""",
        )
        archive.writestr(
            "xl/workbook.xml",
            f"""<?xml version="1.0" encoding="UTF-8"?>
<workbook xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main" xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships">
  {book_views}<sheets>{''.join(workbook_sheets)}</sheets>{defined_names}
</workbook>""",
        )
        archive.writestr(
            "xl/_rels/workbook.xml.rels",
            f"""<?xml version="1.0" encoding="UTF-8"?>
<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">
  {''.join(workbook_rels)}
  <Relationship Id="rId{len(sheets) + 1}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/styles" Target="styles.xml"/>
</Relationships>""",
        )
        number_format_xml = ""
        number_style_xml = ""
        for code, style in number_formats.items():
            # Styles 0/1 keep the existing plain/wrapped cells. Custom number formats start at 164.
            number_format_id = style + 162
            number_format_xml += f'<numFmt numFmtId="{number_format_id}" formatCode="{escape(code)}"/>'
            number_style_xml += (
                f'<xf numFmtId="{number_format_id}" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'
            )
        archive.writestr(
            "xl/styles.xml",
            f"""<?xml version="1.0" encoding="UTF-8"?>
<styleSheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  <numFmts count="{len(number_formats)}">{number_format_xml}</numFmts>
  <fonts count="1"><font><sz val="11"/><color theme="1"/><name val="Calibri"/><family val="2"/></font></fonts>
  <fills count="2"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill></fills>
  <borders count="1"><border><left/><right/><top/><bottom/><diagonal/></border></borders>
  <cellStyleXfs count="1"><xf numFmtId="0" fontId="0" fillId="0" borderId="0"/></cellStyleXfs>
  <cellXfs count="{len(number_formats) + 2}"><xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/>
    <xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment wrapText="1" vertical="top"/></xf>
  {number_style_xml}</cellXfs>
  <cellStyles count="1"><cellStyle name="Normal" xfId="0" builtinId="0"/></cellStyles>
  <dxfs count="0"/>
  <tableStyles count="0" defaultTableStyle="TableStyleMedium9" defaultPivotStyle="PivotStyleLight16"/>
</styleSheet>""",
        )
    return output.getvalue()


def _sheet_xml(
    rows: list[list[object]],
    *,
    table_filter: _SheetTableFilter | None = None,
    number_cells: _KpiNumberCells | None = None,
    number_formats: dict[str, int] | None = None,
) -> str:
    column_widths = _column_widths(rows)
    # Reserve room for the drop-down without widening columns that already have enough space.
    sheet_views = auto_filter = ""
    if table_filter is not None:
        for index, label in enumerate(rows[table_filter.header_row - 1]):
            width_with_button = len(str(label)) + EXCEL_FILTER_HEADER_PADDING
            column_widths[index] = min(MAX_EXCEL_COLUMN_WIDTH, max(column_widths[index], width_with_button))
        first_data_cell = f"A{table_filter.header_row + 1}"
        sheet_views = (
            '<sheetViews><sheetView workbookViewId="0">'
            f'<pane ySplit="{table_filter.header_row}" topLeftCell="{first_data_cell}" '
            'activePane="bottomLeft" state="frozen"/>'
            f'<selection pane="bottomLeft" activeCell="{first_data_cell}" sqref="{first_data_cell}"/>'
            '</sheetView></sheetViews>'
        )
        auto_filter = f'<autoFilter ref="{table_filter.range_ref()}"/>'
    # Preserve the type of the package-count column and of all other legacy export cells.
    package_header = rows[SUPPLIER_DETAIL_HEADER_ROW - 1] if len(rows) >= SUPPLIER_DETAIL_HEADER_ROW else []
    package_column = package_header.index("N° colli") + 1 if "N° colli" in package_header else None
    xml_columns = "".join(
        f'<col min="{column_index}" max="{column_index}" width="{width:.2f}" customWidth="1"/>'
        for column_index, width in enumerate(column_widths, start=1)
    )
    xml_rows = []
    for row_index, row in enumerate(rows, start=1):
        cells = []
        row_line_count = 1
        for column_index, value in enumerate(row, start=1):
            cell_ref = f"{_column_name(column_index)}{row_index}"
            text_value = str(value)
            line_count = _wrapped_line_count(text_value, column_widths[column_index - 1])
            row_line_count = max(row_line_count, line_count)
            style_attribute = ' s="1"' if line_count > 1 else ""
            kind = number_cells.kind_at(row_index, column_index) if number_cells is not None else None
            numeric = _xlsx_number(text_value, kind) if kind is not None else None
            if numeric is not None and number_formats is not None:
                excel_value, format_code = numeric
                style = number_formats.setdefault(format_code, len(number_formats) + 2)
                cells.append(f'<c r="{cell_ref}" s="{style}" t="n"><v>{excel_value}</v></c>')
            elif (kind is None and row_index > SUPPLIER_DETAIL_HEADER_ROW
                  and column_index == package_column and type(value) is int):
                cells.append(f'<c r="{cell_ref}"{style_attribute} t="n"><v>{value}</v></c>')
            else:
                cells.append(f'<c r="{cell_ref}"{style_attribute} t="inlineStr"><is><t>{escape(text_value)}</t></is></c>')
        row_attributes = f' r="{row_index}"'
        if row_line_count > 1:
            row_height = min(MAX_EXCEL_ROW_HEIGHT, DEFAULT_EXCEL_ROW_HEIGHT * row_line_count)
            row_attributes += f' ht="{row_height:.2f}" customHeight="1"'
        xml_rows.append(f'<row{row_attributes}>{"".join(cells)}</row>')
    columns_section = f"<cols>{xml_columns}</cols>" if xml_columns else ""
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<worksheet xmlns="http://schemas.openxmlformats.org/spreadsheetml/2006/main">
  {sheet_views}{columns_section}
  <sheetData>{''.join(xml_rows)}</sheetData>{auto_filter}
</worksheet>"""


def _column_widths(rows: list[list[object]]) -> list[float]:
    column_count = max((len(row) for row in rows), default=0)
    widths: list[float] = []
    for column_index in range(column_count):
        longest_line = max(
            (
                max((len(line) for line in str(row[column_index]).splitlines()), default=0)
                for row in rows
                if column_index < len(row)
            ),
            default=0,
        )
        widths.append(
            min(
                MAX_EXCEL_COLUMN_WIDTH,
                max(MIN_EXCEL_COLUMN_WIDTH, longest_line + EXCEL_COLUMN_WIDTH_PADDING),
            )
        )
    return widths


def _wrapped_line_count(value: str, column_width: float) -> int:
    usable_width = max(1, int(column_width - 1))
    lines = value.splitlines() or [""]
    return sum(max(1, ceil(len(line) / usable_width)) for line in lines)


def _column_name(index: int) -> str:
    name = ""
    while index:
        index, remainder = divmod(index - 1, 26)
        name = chr(65 + remainder) + name
    return name


def _parse_decimal(value: str | None) -> Decimal:
    if value is None:
        return Decimal("0")
    normalized = str(value).strip().replace(" ", "")
    if not normalized:
        return Decimal("0")
    if "," in normalized:
        normalized = normalized.replace(".", "").replace(",", ".")
    elif "." in normalized:
        parts = normalized.split(".")
        if len(parts) > 1 and all(len(part) == 3 for part in parts[1:]):
            normalized = "".join(parts)
    try:
        return Decimal(normalized)
    except InvalidOperation:
        return Decimal("0")


def _average(values: list[int]) -> float | None:
    if not values:
        return None
    return round(sum(values) / len(values), 2)
