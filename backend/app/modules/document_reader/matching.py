from __future__ import annotations

import re
from pathlib import Path

import pytesseract
from PIL import Image

from app.core.config import settings
from app.modules.acquisition.models import AcquisitionRow, DocumentPage
from app.modules.document_reader import bozen_fields


def _string_or_none(value: str | int | None) -> str | None:
    if value is None:
        return None
    string_value = str(value).strip()
    return string_value or None


def _normalize_text(value: str | None) -> str | None:
    return value.strip() if value and value.strip() else None


def _pdf_text_needs_ocr_fallback(value: str | None) -> bool:
    normalized = _normalize_text(value)
    if normalized is None:
        return True

    ascii_alnum_count = len(re.findall(r"[A-Za-z0-9]", normalized))
    extended_latin_count = len(re.findall(r"[À-ÿ]", normalized))
    word_count = len(normalized.split())
    mojibake_markers = len(re.findall(r"[ßÝÛÒÑÞÔ×ØÐ]", normalized))

    if ascii_alnum_count == 0 and extended_latin_count >= 4:
        return True
    if extended_latin_count >= 6 and ascii_alnum_count < 12:
        return True
    if word_count <= 3 and extended_latin_count > ascii_alnum_count:
        return True
    if mojibake_markers >= 12 and mojibake_markers * 3 >= max(ascii_alnum_count, 1):
        return True
    return False


def _best_page_text(page: DocumentPage) -> str:
    pdf_text = _normalize_text(page.testo_estratto)
    ocr_text = _normalize_text(page.ocr_text)
    if ocr_text and _pdf_text_needs_ocr_fallback(pdf_text):
        return ocr_text
    return pdf_text or ocr_text or ""


def _page_lines(page: DocumentPage) -> list[str]:
    return [line.strip() for line in _best_page_text(page).splitlines() if line.strip()]


def _build_match(page_id: int, snippet: str, value: str) -> dict[str, str | int]:
    return {
        "page_id": page_id,
        "snippet": snippet,
        "standardized": value,
        "final": value,
    }


def detect_ddt_core_matches(
    pages: list[DocumentPage],
    *,
    supplier_key: str | None = None,
) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}

    supplier_detector = {
        "leichtmetall": _detect_leichtmetall_ddt_core_matches,
        "metalba": _detect_metalba_ddt_core_matches,
        "aww": _detect_aww_ddt_core_matches,
        "aluminium_bozen": _detect_aluminium_bozen_ddt_core_matches,
        "zalco": _detect_zalco_ddt_core_matches,
        "arconic_hannover": _detect_arconic_hannover_ddt_core_matches,
        "neuman": _detect_neuman_ddt_core_matches,
        "grupa_kety": _detect_grupa_kety_ddt_core_matches,
        "impol": _detect_impol_ddt_core_matches,
    }.get(supplier_key)
    if supplier_detector is not None:
        matches.update(supplier_detector(pages))

    for page in pages:
        lines = _page_lines(page)
        for line in lines:
            normalized_line = line.lower()
            if "ddt" not in matches:
                ddt_number = _extract_ddt_number_from_line(normalized_line)
                if ddt_number is not None:
                    matches["ddt"] = _build_match(page.id, line, ddt_number)
            if "cdq" not in matches:
                explicit_cdq = _extract_explicit_cdq_from_line(line)
                if explicit_cdq is not None:
                    matches["cdq"] = _build_match(page.id, line, explicit_cdq)
            if supplier_key != "aww" and "diametro" not in matches:
                diameter = _extract_diameter_from_line(normalized_line)
                if diameter is not None:
                    matches["diametro"] = _build_match(page.id, line, diameter)
            if supplier_key != "aww" and "peso" not in matches:
                weight = _extract_weight_from_line(normalized_line)
                if weight is not None:
                    matches["peso"] = _build_match(page.id, line, _normalize_weight(weight))
    return matches


def extract_supplier_match_fields(
    pages: list[DocumentPage],
    supplier_key: str | None,
    document_type: str,
) -> dict[str, str]:
    if supplier_key is None:
        return {}
    lines: list[str] = []
    for page in pages:
        lines.extend(_page_lines(page))
    if not lines:
        return {}

    supplier_match_extractor = {
        "metalba": lambda current_lines, current_type: _extract_metalba_match_fields(current_lines, document_type=current_type),
        "aww": lambda current_lines, current_type: _extract_aww_match_fields(current_lines, document_type=current_type),
        "aluminium_bozen": lambda current_lines, current_type: {
            "article": _extract_code_pattern(current_lines, bozen_fields.TEXT_ARTICLE_PATTERN),
            "profile_code": _extract_aluminium_bozen_profile_code(current_lines),
            "customer_order_normalized": _extract_aluminium_bozen_customer_order(current_lines, document_type=current_type),
        },
        "leichtmetall": lambda current_lines, current_type: _extract_leichtmetall_match_fields(current_lines, document_type=current_type),
        "zalco": lambda current_lines, current_type: _extract_zalco_match_fields(current_lines, document_type=current_type),
        "arconic_hannover": lambda current_lines, current_type: _extract_arconic_hannover_match_fields(current_lines, document_type=current_type),
        "neuman": lambda current_lines, current_type: _extract_neuman_match_fields(current_lines, document_type=current_type),
        "grupa_kety": lambda current_lines, current_type: _extract_grupa_kety_match_fields(current_lines, document_type=current_type),
        "impol": lambda current_lines, current_type: _extract_impol_match_fields(current_lines, document_type=current_type),
    }.get(supplier_key)

    if supplier_match_extractor is None:
        return {}
    return supplier_match_extractor(lines, document_type)


def _extract_leichtmetall_match_fields(lines: list[str], document_type: str) -> dict[str, str]:
    po_no = (
        _extract_leichtmetall_purchase_number(lines)
        if document_type == "ddt"
        else _extract_leichtmetall_po_no(lines)
    )
    charge_cast_no = _extract_leichtmetall_charge_cast_no(lines)
    alloy = _extract_leichtmetall_alloy(lines)
    diameter = _extract_leichtmetall_diameter(lines)
    weight = (
        _extract_leichtmetall_header_weight(lines)
        if document_type == "ddt"
        else _extract_leichtmetall_certificate_weight(lines)
    )

    payload = {
        "po_no": po_no or "",
        "customer_order_no": po_no or "",
        "charge_cast_no": charge_cast_no or "",
        "cdq": charge_cast_no or "",
        "alloy": alloy or "",
        "diameter": diameter or "",
        "weight": weight or "",
    }
    if document_type == "ddt":
        payload["supplier_order_no"] = _extract_leichtmetall_order_confirmation(lines) or ""
    return {key: value for key, value in payload.items() if value}


def _extract_leichtmetall_purchase_number(lines: list[str]) -> str | None:
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line).upper()
        match = re.search(r"\bPURCHASE\s+NUMBER\s*:?\s*([0-9][0-9.+/\-\s]{1,})\b", normalized)
        if match is not None:
            return _normalize_leichtmetall_order_token(match.group(1))
    return None


def _extract_leichtmetall_po_no(lines: list[str]) -> str | None:
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line).upper()
        match = re.search(r"\bPO-NO\.?\s*:?\s*([0-9][0-9.+/\-\s]{1,})\b", normalized)
        if match is not None:
            return _normalize_leichtmetall_order_token(match.group(1))
    return None


def _extract_leichtmetall_order_confirmation(lines: list[str]) -> str | None:
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line).upper()
        match = re.search(r"\bORDER\s+CONFIRMATION\s*:?\s*([0-9][0-9./-]{3,})\b", normalized)
        if match is not None:
            return match.group(1).replace("/", "-")
    return None


def _extract_leichtmetall_charge_cast_no(lines: list[str]) -> str | None:
    from app.modules.acquisition.leichtmetall_groups import cast_text
    direct = _extract_anchor_value_from_lines(
        lines,
        anchors=("charge/ cast no", "charge/cast no", "charge / cast no", "cast no"),
        pattern=r"\b\d{5,6}(?:(?:\s*[`'\"]*\s*[./,;:+\-·•|–—]\s*[`'\"]*\s*|\s+(?:AND|UND)\s+)\d+)*\b",
        exclude_tokens=set(),
        lookahead=6,
    )
    if direct is not None:
        _, value = direct
        return cast_text(value)
    return None


def _extract_leichtmetall_alloy(lines: list[str]) -> str | None:
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line).upper()
        match = re.search(r"\b(?:ALLOY|ALLOY NO\.?)\s*:?\s*(?:EN\s+AW-?)?([0-9]{4}[A-Z]?)\b", normalized)
        if match is not None:
            return _normalize_leichtmetall_alloy(match.group(1))
    return None


def _extract_leichtmetall_diameter(lines: list[str]) -> str | None:
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line).upper()
        match = re.search(r"\bDIAMETER\s*:?\s*([0-9]+(?:[.,][0-9]+)?)\b", normalized)
        if match is not None:
            return _normalize_decimal_value(match.group(1))
    return None


def _extract_leichtmetall_header_weight(lines: list[str]) -> str | None:
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line).upper()
        match = re.search(r"\bQUANTITY\s*:?\s*([0-9]{1,3}(?:[.,][0-9]{3})+|\d+)\s*KG\b", normalized)
        if match is not None:
            return _normalize_leichtmetall_weight(match.group(1))
    return None


def _extract_leichtmetall_certificate_weight(lines: list[str]) -> str | None:
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line).upper()
        if "WEIGHT" not in normalized and "KG" not in normalized:
            continue
        match = re.search(r"\bWEIGHT\s*:?\s*([0-9]{1,3}(?:[.,][0-9]{3})+|\d+)\s*KG\b", normalized)
        if match is not None:
            return _normalize_leichtmetall_weight(match.group(1))
    return None


def _normalize_leichtmetall_weight(value: str | None) -> str | None:
    parsed = _parse_leichtmetall_weight_token(value)
    if parsed is None:
        return None
    return str(parsed)


def _normalize_leichtmetall_alloy(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    return cleaned


def _parse_leichtmetall_weight_token(value: str | None) -> int | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    token = cleaned.replace(" ", "")
    if re.fullmatch(r"\d{1,3}(?:[.,]\d{3})+", token):
        return int(re.sub(r"[.,]", "", token))
    if re.fullmatch(r"\d+", token):
        return int(token)
    if re.fullmatch(r"\d+[.,]\d+", token):
        integer_part, decimal_part = re.split(r"[.,]", token, maxsplit=1)
        if len(decimal_part) == 3:
            return int(integer_part + decimal_part)
    return None


def _normalize_leichtmetall_order_token(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    parts = [part for part in re.split(r"\s*\+\s*", cleaned) if part]
    return " + ".join(parts) if parts else None


def _extract_ddt_number_from_line(line: str) -> str | None:
    delivery_match = re.search(r"\b(?:delivery\s+note|beleg)\s*:?\s*([0-9]{5,})\b", line)
    if delivery_match is not None:
        return delivery_match.group(1)
    delivery_num_match = re.search(r"(?:delivery\s+note|documento\s+di\s+trasporto).*?\bnum\.?\s*([0-9]{2,})\b", line)
    if delivery_num_match is not None:
        return delivery_num_match.group(1)
    transport_match = re.search(r"\bddt\s*([0-9]{2}[-/][0-9]{5})\b", line)
    if transport_match is not None:
        return transport_match.group(1).replace("/", "-").upper()
    plain_transport_match = re.search(r"\bddt(?:\s*n[or°.]*)?[:\s-]*([0-9][0-9/-]{4,})\b", line)
    if plain_transport_match is not None:
        return plain_transport_match.group(1).replace("/", "-").upper()
    return None


def _extract_explicit_cdq_from_line(line: str) -> str | None:
    if "cdq" not in line.casefold():
        return None
    explicit = _extract_by_keywords(line, ("cdq",))
    if explicit is None or explicit.upper() in {"3.1", "31"}:
        return None
    return explicit


def _extract_diameter_from_line(line: str) -> str | None:
    patterns = (
        r"\bdiam(?:eter)?\s*[:=]?\s*([0-9]+(?:[.,][0-9]+)?)\s*mm\b",
        r"\bouter\s+di\s*[:=]?\s*([0-9]+(?:[.,][0-9]+)?)\s*mm\b",
        r"\bbarra\s+tonda\s+diam\s*([0-9]+(?:[.,][0-9]+)?)\s*mm\b",
        r"\bø\s*([0-9]+(?:[.,][0-9]+)?)\s*mm\b",
    )
    for pattern in patterns:
        match = re.search(pattern, line)
        if match is not None:
            return _normalize_decimal_value(match.group(1))
    return None


def _extract_by_keywords(line: str, keywords: tuple[str, ...]) -> str | None:
    if not any(keyword.casefold() in line.casefold() for keyword in keywords):
        return None
    pattern = re.compile(r"(?:[:=\-]|\b)([a-z0-9][a-z0-9/#-]{2,})\s*$", re.IGNORECASE)
    tail_match = pattern.search(line)
    if tail_match is not None:
        return tail_match.group(1)

    token_pattern = re.compile(r"([a-z0-9][a-z0-9/#-]{2,})", re.IGNORECASE)
    tokens = token_pattern.findall(line)
    for token in reversed(tokens):
        if token.casefold() not in {"cast", "charge", "batch", "colata", "heat", "cdq", "cert", "certificate"}:
            return token
    return None


def _extract_weight_from_line(line: str) -> str | None:
    if not any(keyword in line for keyword in ("net weight", "peso netto", "peso net", "netto", "quantity", "net kg", "totali", "gross weight", "gross kg")):
        return None
    matches = re.findall(r"\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?", line)
    if not matches:
        return None
    return matches[-1]


def _normalize_weight(value: str) -> str:
    return _normalize_decimal_value(value)


def _normalize_decimal_value(value: str) -> str:
    normalized = value.strip().replace(" ", "")
    if "," in normalized and "." in normalized:
        if normalized.rfind(",") > normalized.rfind("."):
            normalized = normalized.replace(".", "").replace(",", ".")
        else:
            normalized = normalized.replace(",", "")
    else:
        normalized = normalized.replace(",", ".")
    return normalized


def _detect_leichtmetall_ddt_core_matches(pages: list[DocumentPage]) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    batch_counts: dict[str, tuple[int, int, str]] = {}
    lines: list[str] = []
    first_page_id = pages[0].id if pages else 0
    for page in pages:
        page_lines = _page_lines(page)
        lines.extend(page_lines)
        for line in page_lines:
            lowered = line.casefold()
            if "ddt" not in matches:
                match = re.search(r"\b(?:delivery\s+note|beleg)\s*:?\s*([0-9]{5,})\b", lowered)
                if match is not None:
                    matches["ddt"] = _build_match(page.id, line, match.group(1))
            if "diametro" not in matches:
                match = re.search(r"\bdiameter\s+([0-9]+(?:[.,][0-9]+)?)\s*mm\b", lowered)
                if match is not None:
                    matches["diametro"] = _build_match(page.id, line, _normalize_decimal_value(match.group(1)))
            batch_match = re.search(r"\b(\d{5})\b\s+\d+\s*$", line)
            if batch_match is not None:
                token = batch_match.group(1)
                count, page_id, snippet = batch_counts.get(token, (0, page.id, line))
                batch_counts[token] = (count + 1, page_id, snippet)
    supplier_fields = _extract_leichtmetall_match_fields(lines, document_type="ddt")
    if "ordine" not in matches and supplier_fields.get("customer_order_no"):
        snippet = _find_line_containing_token(lines, "PURCHASE NUMBER") or supplier_fields["customer_order_no"]
        matches["ordine"] = _build_match(first_page_id, snippet, supplier_fields["customer_order_no"])
    if "lega" not in matches and supplier_fields.get("alloy"):
        snippet = _find_line_containing_token(lines, "ALLOY") or supplier_fields["alloy"]
        matches["lega"] = _build_match(first_page_id, snippet, supplier_fields["alloy"])
    if "peso" not in matches and supplier_fields.get("weight"):
        snippet = _find_line_containing_token(lines, "QUANTITY") or supplier_fields["weight"]
        matches["peso"] = _build_match(first_page_id, snippet, supplier_fields["weight"])
    if "colata" not in matches and batch_counts:
        token, (count, page_id, snippet) = max(batch_counts.items(), key=lambda item: item[1][0])
        if count >= 2:
            matches["colata"] = _build_match(page_id, snippet, token)
            matches["cdq"] = _build_match(page_id, snippet, token)
    return matches


def _detect_metalba_ddt_core_matches(pages: list[DocumentPage]) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    for page in pages:
        for line in _page_lines(page):
            lowered = line.casefold()
            if "ddt" not in matches:
                match = re.search(r"\bddt\s*([0-9]{2}[-/][0-9]{5})\b", lowered)
                if match is not None:
                    matches["ddt"] = _build_match(page.id, line, match.group(1).replace("/", "-").upper())
            if "diametro" not in matches:
                match = re.search(r"\bbarra\s+tonda\s+diam\s*([0-9]+(?:[.,][0-9]+)?)\s*mm\b", lowered)
                if match is not None:
                    matches["diametro"] = _build_match(page.id, line, _normalize_decimal_value(match.group(1)))
            if "peso" not in matches:
                match = re.search(r"\bpeso\s+netto\s+kg\s*([0-9]+(?:[.,]\d{3})*(?:[.,]\d+)?)\b", lowered)
                if match is not None:
                    matches["peso"] = _build_match(page.id, line, _normalize_weight(match.group(1)))
    return matches


def _detect_aww_ddt_core_matches(pages: list[DocumentPage]) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    position_count = 0
    for page in pages:
        for line in _page_lines(page):
            lowered = line.casefold()
            if re.match(r"^\d{3}\s+[a-z0-9-]{4,}", lowered):
                position_count += 1
            if "ddt" not in matches:
                match = re.search(r"\bdelivery\s+note\s+([0-9]{5,})\b", lowered)
                if match is not None:
                    matches["ddt"] = _build_match(page.id, line, match.group(1))
            if "ordine" not in matches:
                match = re.search(r"\border\s+confirmation\s*:\s*([0-9][0-9-]{5,})\b", lowered)
                if match is not None:
                    matches["ordine"] = _build_match(page.id, line, match.group(1))
    if position_count <= 1:
        for page in pages:
            for line in _page_lines(page):
                lowered = line.casefold()
                if "diametro" not in matches:
                    match = re.search(r"\bouter\s+di\s*[:=]?\s*([0-9]+(?:[.,][0-9]+)?)\s*mm\b", lowered)
                    if match is not None:
                        matches["diametro"] = _build_match(page.id, line, _normalize_decimal_value(match.group(1)))
                if "peso" not in matches:
                    match = re.search(r"\bnet\s+weight\b.*?([0-9]+(?:[.,]\d{3})*(?:[.,]\d+)?)\b", lowered)
                    if match is not None:
                        matches["peso"] = _build_match(page.id, line, _normalize_weight(match.group(1)))
    return matches


def _detect_aww_certificate_core_matches(
    pages: list[DocumentPage],
) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    for page in pages:
        lines = _page_lines(page)
        supplier_fields = _extract_aww_match_fields(lines, document_type="certificato")
        certificate_no = _extract_aww_certificate_number(lines)
        charge_no = _extract_aww_charge_number(lines)
        if certificate_no is not None and "numero_certificato_certificato" not in matches:
            snippet = _find_line_containing_token(lines, "ZEUGNIS-NR") or certificate_no
            matches["numero_certificato_certificato"] = _build_match(page.id, snippet, certificate_no)
        if charge_no is not None and "colata_certificato" not in matches:
            snippet = _find_line_containing_token(lines, "CHARGE NR") or charge_no
            matches["colata_certificato"] = _build_match(page.id, snippet, charge_no)
        if supplier_fields.get("alloy") and "lega_certificato" not in matches:
            snippet = _find_line_containing_token(lines, "WERKSTOFF") or supplier_fields["alloy"]
            matches["lega_certificato"] = _build_match(page.id, snippet, supplier_fields["alloy"])
        if supplier_fields.get("diameter") and "diametro_certificato" not in matches:
            snippet = _find_line_containing_token(lines, "ABMESSUNG") or supplier_fields["diameter"]
            matches["diametro_certificato"] = _build_match(page.id, snippet, supplier_fields["diameter"])
        if supplier_fields.get("weight") and "peso_certificato" not in matches:
            snippet = (
                _find_line_containing_token(lines, "NET WEIGHT")
                or _find_line_containing_token(lines, "DELIVERY QUANTITY")
                or supplier_fields["weight"]
            )
            matches["peso_certificato"] = _build_match(page.id, snippet, supplier_fields["weight"])
    return matches


def _detect_aluminium_bozen_ddt_core_matches(pages: list[DocumentPage]) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    packing_section_active = False
    current_cert_number: str | None = None
    for page in pages:
        for line in _page_lines(page):
            normalized = _normalize_mojibake_numeric_text(line)
            lowered = normalized.casefold()
            if "ddt" not in matches:
                ddt_match = _extract_ddt_number_from_line(lowered)
                if ddt_match is not None:
                    matches["ddt"] = _build_match(page.id, line, ddt_match)
            if "ordine" not in matches:
                order_match = re.search(r"\brif\.\s*ns\.\s*odv\s*n\.?\s*([0-9]+(?:[./][0-9]+)?)", lowered)
                if order_match is not None:
                    matches["ordine"] = _build_match(page.id, line, order_match.group(1).replace("/", "."))
            if "diametro" not in matches:
                diameter_match = re.search(r"\bbarra\s+tonda\s+([0-9]+(?:[.,][0-9]+)?)\b", lowered)
                if diameter_match is not None:
                    matches["diametro"] = _build_match(page.id, line, _normalize_decimal_value(diameter_match.group(1)))
            if "colata" not in matches:
                cast_match = re.search(r"\bcast\s+nr\.?\s*([0-9]{6,}[A-Z0-9])\b", normalized, re.IGNORECASE)
                if cast_match is not None:
                    matches["colata"] = _build_match(page.id, line, cast_match.group(1).upper())
            cert_match = re.search(r"\bcert\.\s*n[°o.]?\s*([0-9]{4,})\b", lowered)
            if cert_match is not None:
                current_cert_number = cert_match.group(1)
                if "numero_certificato_ddt" not in matches:
                    matches["numero_certificato_ddt"] = _build_match(page.id, line, current_cert_number)
                packing_section_active = True
                continue
            if packing_section_active:
                if current_cert_number and "numero_certificato_ddt" not in matches and current_cert_number in lowered:
                    matches["numero_certificato_ddt"] = _build_match(page.id, line, current_cert_number)
                if "rif. ordine cliente" in lowered or "articolo" in lowered or "lega stato fisico" in lowered:
                    continue
                if "totali" in lowered:
                    packing_section_active = False
                    continue
                row_match = re.search(
                    r"\b\d{4}-\d{6,}\s+\d+\s+([0-9]+(?:[.,][0-9]+)?)\s+([0-9]+(?:[.,][0-9]+)?)\s+\d+\s+([0-9]{6,}[A-Z0-9]?)\b",
                    normalized,
                    re.IGNORECASE,
                )
                if row_match is not None:
                    if "peso" not in matches:
                        matches["peso"] = _build_match(page.id, line, _normalize_weight(row_match.group(2)))
                    if "colata" not in matches:
                        matches["colata"] = _build_match(page.id, line, row_match.group(3).upper())
                    continue
            if "peso" not in matches:
                inline_weight_match = re.search(r"\bbarra\s+tonda\s+\d+(?:[.,]\d+)?\b.*?\b(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?)\)?\s*$", lowered)
                if inline_weight_match is not None:
                    matches["peso"] = _build_match(page.id, line, _normalize_weight(inline_weight_match.group(1)))
    return matches


def _detect_zalco_ddt_core_matches(pages: list[DocumentPage]) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    for page in pages:
        for line in _page_lines(page):
            normalized = _normalize_mojibake_numeric_text(line)
            lowered = normalized.casefold()
            if "ddt" not in matches:
                order_line_match = re.search(r"\border\b.*?\b(\d{8})\b.*?\b(0{0,4}\d{5})\b", lowered)
                if order_line_match is not None:
                    matches["ddt"] = _build_match(page.id, line, str(int(order_line_match.group(2))))
            if "ordine" not in matches:
                order_match = re.search(r"\border\b.*?\b(\d{8})\b", lowered)
                if order_match is not None:
                    matches["ordine"] = _build_match(page.id, line, order_match.group(1))
            if "diametro" not in matches:
                diameter_match = re.search(r"\bformat\s*:\s*([0-9]+(?:[.,][0-9]+)?)\b", lowered)
                if diameter_match is not None:
                    matches["diametro"] = _build_match(page.id, line, _normalize_decimal_value(diameter_match.group(1)))
            if "peso" not in matches:
                weight_match = re.search(r"\bpoids\s*net\s*:\s*([0-9]+(?:[.,][0-9]+)?)\b", lowered)
                if weight_match is not None:
                    matches["peso"] = _build_match(page.id, line, _normalize_weight(weight_match.group(1)))
            if "colata" not in matches:
                cast_match = re.search(r"^\s*(?:\d{4}\s+)?(\d{5})\s+\d{3}\s+\d+\s+[0-9]+", normalized)
                if cast_match is not None:
                    matches["colata"] = _build_match(page.id, line, cast_match.group(1))
    return matches


def _detect_arconic_hannover_ddt_core_matches(pages: list[DocumentPage]) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    for page in pages:
        for line in _page_lines(page):
            normalized = _normalize_mojibake_numeric_text(line)
            lowered = normalized.casefold()
            if "ddt" not in matches:
                delivery_match = re.search(r"\bdelivery\s+note\s+(\d{6,})\b", lowered)
                if delivery_match is not None:
                    matches["ddt"] = _build_match(page.id, line, delivery_match.group(1))
            if "ordine" not in matches:
                customer_po_match = re.search(r"\bcustomer\s+purchase\s+order\s+([0-9][0-9A-Z/-]{1,})\b", normalized, re.IGNORECASE)
                if customer_po_match is not None:
                    matches["ordine"] = _build_match(page.id, line, customer_po_match.group(1).upper())
            if "diametro" not in matches:
                diameter_match = re.search(r"\b(?:die\s*/\s*dimension|die\s*dimension)\s*RD\s*([0-9]+(?:[.,][0-9]+)?)\b", normalized, re.IGNORECASE)
                if diameter_match is not None:
                    matches["diametro"] = _build_match(page.id, line, _normalize_decimal_value(diameter_match.group(1)))
            if "colata" not in matches:
                cast_match = re.search(r"\b(C\d{9,})\b", normalized, re.IGNORECASE)
                if cast_match is not None:
                    matches["colata"] = _build_match(page.id, line, cast_match.group(1).upper())
            if "peso" not in matches and "line total" in lowered:
                total_match = re.search(
                    r"\bline\s+total\b.*?\b\d+\s+([0-9]+(?:[.,][0-9]+)?)\s+([0-9]+(?:[.,]\d{3})*(?:[.,]\d+)?)\s+([0-9]+(?:[.,]\d{3})*(?:[.,]\d+)?)\s+\d+\b",
                    normalized,
                    re.IGNORECASE,
                )
                if total_match is not None:
                    matches["peso"] = _build_match(page.id, line, _normalize_weight(total_match.group(2)))
    return matches


def _detect_neuman_ddt_core_matches(pages: list[DocumentPage]) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    lines: list[str] = []
    first_page_id = pages[0].id if pages else 0
    for page in pages:
        page_lines = _page_lines(page)
        lines.extend(page_lines)
        for line in page_lines:
            normalized = _normalize_mojibake_numeric_text(line)
            lowered = normalized.casefold()
            if "ddt" not in matches:
                delivery_match = re.search(r"\bdelivery\s+note\s+(\d{6,})\b", lowered)
                if delivery_match is not None:
                    matches["ddt"] = _build_match(page.id, line, delivery_match.group(1))
            if "ordine" not in matches:
                order_match = re.search(r"\bcustomer\s+order\s+number\s*:?\s*([0-9]{1,6})\b", normalized, re.IGNORECASE)
                if order_match is not None:
                    matches["ordine"] = _build_match(page.id, line, order_match.group(1))
                else:
                    inline_order = re.search(r"\b([0-9]{1,6})\s+OF\s+\d{2}\.\d{2}\.\d{4}\b", normalized.upper())
                    if inline_order is not None:
                        matches["ordine"] = _build_match(page.id, line, inline_order.group(1))
            if "diametro" not in matches:
                diameter_match = re.search(r"(?:[Ø@]\s*|DIAMETER\s+)([0-9]+(?:[.,][0-9]+)?)\s*(?:MM\b|±)", normalized, re.IGNORECASE)
                if diameter_match is not None:
                    matches["diametro"] = _build_match(page.id, line, _normalize_decimal_value(diameter_match.group(1)))
            if "lega" not in matches:
                alloy_match = re.search(r"\b(?:WERKSTOFF|MATERIAL)\s*:?\s*EN\s+AW[-\s]*([0-9]{4}[A-Z]{0,3})\b", normalized, re.IGNORECASE)
                if alloy_match is not None:
                    matches["lega"] = _build_match(page.id, line, alloy_match.group(1))
    supplier_fields = _extract_neuman_match_fields(lines, document_type="ddt")
    lot_value = _string_or_none(supplier_fields.get("lot_number"))
    if "colata" not in matches and lot_value is not None:
        matches["colata"] = _build_match(first_page_id, lot_value, lot_value)
        matches["cdq"] = _build_match(first_page_id, lot_value, lot_value)
    if "peso" not in matches and supplier_fields.get("weight"):
        snippet = next((line for line in lines if "LOT:" in line.upper() and "NET" in line.upper()), supplier_fields["weight"])
        matches["peso"] = _build_match(first_page_id, snippet, supplier_fields["weight"])
    return matches


def _detect_neuman_certificate_core_matches(
    pages: list[DocumentPage],
) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    for page in pages:
        lines = _page_lines(page)
        supplier_fields = _extract_neuman_match_fields(lines, document_type="certificato")
        lot_value = _string_or_none(supplier_fields.get("lot_number"))
        if lot_value is not None:
            if "numero_certificato_certificato" not in matches:
                snippet = _find_line_containing_token(lines, "LOT NUMBER") or lot_value
                matches["numero_certificato_certificato"] = _build_match(page.id, snippet, lot_value)
            if "colata_certificato" not in matches:
                snippet = _find_line_containing_token(lines, "LOT NUMBER") or lot_value
                matches["colata_certificato"] = _build_match(page.id, snippet, lot_value)
        if "lega_certificato" not in matches and supplier_fields.get("alloy"):
            snippet = _find_line_containing_token(lines, "MATERIAL") or supplier_fields["alloy"]
            matches["lega_certificato"] = _build_match(page.id, snippet, supplier_fields["alloy"])
        if "diametro_certificato" not in matches and supplier_fields.get("diameter"):
            snippet = _find_line_containing_token(lines, "PRODUCT") or _find_line_containing_token(lines, "DIAMETER") or supplier_fields["diameter"]
            matches["diametro_certificato"] = _build_match(page.id, snippet, supplier_fields["diameter"])
        if "peso_certificato" not in matches and supplier_fields.get("weight"):
            snippet = _find_line_containing_token(lines, "NET WEIGHT") or _find_line_containing_token(lines, "TOTAL") or supplier_fields["weight"]
            matches["peso_certificato"] = _build_match(page.id, snippet, supplier_fields["weight"])
    return matches


def _detect_grupa_kety_ddt_core_matches(pages: list[DocumentPage]) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    heat_candidates: set[str] = set()
    for page in pages:
        for line in _page_lines(page):
            normalized = _normalize_mojibake_numeric_text(line)
            lowered = normalized.casefold()
            if "ddt" not in matches:
                delivery_match = re.search(r"\bdelivery\s+note\s*:?\s*(\d{4,})\b", lowered)
                if delivery_match is not None:
                    matches["ddt"] = _build_match(page.id, line, delivery_match.group(1))
            if "ordine" not in matches:
                order_match = re.search(r"\bpo\s+number\s+([0-9]{1,6})\b", normalized, re.IGNORECASE)
                if order_match is not None:
                    matches["ordine"] = _build_match(page.id, line, order_match.group(1))
            if "diametro" not in matches:
                diameter_match = re.search(r"\bextruded\s+round\s+bar\s+([0-9]+(?:[.,][0-9]+)?)\b", lowered)
                if diameter_match is not None:
                    matches["diametro"] = _build_match(page.id, line, _normalize_decimal_value(diameter_match.group(1)))
            heat_matches = re.findall(r"\b\d{2}[A-Z]-\d{4}\b", normalized, re.IGNORECASE)
            for token in heat_matches:
                heat_candidates.add(token.upper())
    if "colata" not in matches and len(heat_candidates) == 1:
        token = next(iter(heat_candidates))
        page = pages[0]
        matches["colata"] = _build_match(page.id, token, token)
    return matches


def _detect_impol_ddt_core_matches(pages: list[DocumentPage]) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    lines: list[str] = []
    first_page_id = pages[0].id if pages else 0
    for page in pages:
        page_lines = _page_lines(page)
        lines.extend(page_lines)
        for line in page_lines:
            normalized = _normalize_mojibake_numeric_text(line).upper()
            if "ddt" in matches:
                continue
            match = re.search(r"\bPACKING\s+LIST(?:[\s_]+)?(\d{1,6})\s*[-/]\s*(\d{1,2})\b", normalized)
            if match is not None:
                document_number = f"{int(match.group(1))}-{int(match.group(2))}"
                matches["ddt"] = _build_match(page.id, line, document_number)
    impol_fields = _extract_impol_match_fields(lines, document_type="ddt")
    if "ordine" not in matches and impol_fields.get("customer_order_no"):
        snippet = _find_impol_field_snippet(lines, "ordine", impol_fields["customer_order_no"])
        matches["ordine"] = _build_match(first_page_id, snippet, impol_fields["customer_order_no"])
    if "colata" not in matches and impol_fields.get("charge"):
        snippet = _find_impol_field_snippet(lines, "colata", impol_fields["charge"])
        matches["colata"] = _build_match(first_page_id, snippet, impol_fields["charge"])
    if "diametro" not in matches and impol_fields.get("diameter"):
        snippet = _find_impol_field_snippet(lines, "diametro", impol_fields["diameter"])
        matches["diametro"] = _build_match(first_page_id, snippet, impol_fields["diameter"])
    if "peso" not in matches and impol_fields.get("net_weight"):
        snippet = _find_impol_field_snippet(lines, "peso", impol_fields["net_weight"])
        matches["peso"] = _build_match(first_page_id, snippet, impol_fields["net_weight"])
    return matches


def _find_impol_field_snippet(lines: list[str], field_name: str, value: str) -> str:
    normalized_value = _normalize_mojibake_numeric_text(value).upper()
    for line in lines:
        normalized_line = _normalize_mojibake_numeric_text(line).upper()
        if field_name == "diametro" and "DIA" in normalized_line and normalized_value in normalized_line:
            return line
        if field_name == "peso" and "POS. TOTAL" in normalized_line:
            return line
        if field_name == "colata" and normalized_value in normalized_line:
            return line
        if field_name == "ordine" and normalized_value in normalized_line:
            return line
    return value


def merge_row_supplier_fields(
    document_fields: dict[str, str | None],
    row_fields: dict[str, str | None],
) -> dict[str, str | None]:
    merged = dict(document_fields)
    for field_name, field_value in row_fields.items():
        normalized_value = _string_or_none(field_value)
        if normalized_value is not None:
            merged[field_name] = normalized_value
    return merged


def detect_certificate_core_matches(
    pages: list[DocumentPage],
    *,
    supplier_key: str | None = None,
) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    supplier_detector = {
        "aluminium_bozen": _detect_aluminium_bozen_certificate_core_matches,
        "aww": _detect_aww_certificate_core_matches,
        "impol": _detect_impol_certificate_core_matches,
        "leichtmetall": _detect_leichtmetall_certificate_core_matches,
        "metalba": _detect_metalba_certificate_core_matches,
        "neuman": _detect_neuman_certificate_core_matches,
    }.get(supplier_key)
    if supplier_detector is not None:
        matches.update(supplier_detector(pages))

    for page in pages:
        lines = [line.strip() for line in _best_page_text(page).splitlines() if line.strip()]
        if "numero_certificato_certificato" not in matches:
            cert_payload = _extract_certificate_number_payload(lines, page.id)
            if cert_payload is not None:
                matches["numero_certificato_certificato"] = cert_payload
        if "colata_certificato" not in matches:
            cast_payload = _extract_certificate_cast_payload(lines, page.id)
            if cast_payload is not None:
                matches["colata_certificato"] = cast_payload
        if "peso_certificato" not in matches:
            weight_payload = _extract_certificate_weight_payload(lines, page.id)
            if weight_payload is not None:
                matches["peso_certificato"] = weight_payload
    return matches


def _detect_impol_certificate_core_matches(
    pages: list[DocumentPage],
) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    for page in pages:
        for line in _page_lines(page):
            certificate_number = _extract_impol_certificate_number(line)
            if certificate_number is not None:
                matches["numero_certificato_certificato"] = _build_match(page.id, line, certificate_number)
                return matches
    return matches


def _extract_impol_certificate_number(line: str) -> str | None:
    normalized_line = _normalize_mojibake_numeric_text(line)
    patterns = (
        r"^\s*NO\.?\s*:?\s*(\d{1,6}\s*(?:[#/-]\s*[A-Z0-9]{1,2})?)\b",
        r"\bCERTIFICATE\s+NO\.?\s*:?\s*(\d{1,6}\s*(?:[#/-]\s*[A-Z0-9]{1,2})?)\b",
        r"\bCERT\.?\s+NO\.?\s*:?\s*(\d{1,6}\s*(?:[#/-]\s*[A-Z0-9]{1,2})?)\b",
    )
    for pattern in patterns:
        match = re.search(pattern, normalized_line, re.IGNORECASE)
        if match is not None:
            token = re.sub(r"\s+", "", match.group(1))
            if token.upper() not in {"10204", "0000"}:
                return token
    return None


def _detect_leichtmetall_certificate_core_matches(
    pages: list[DocumentPage],
) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    for page in pages:
        lines = _page_lines(page)
        supplier_fields = _extract_leichtmetall_match_fields(lines, document_type="certificato")
        cast_value = _string_or_none(supplier_fields.get("charge_cast_no"))
        if cast_value is not None:
            if "colata_certificato" not in matches:
                snippet = _find_line_containing_token(lines, "CHARGE / CAST NO") or cast_value
                matches["colata_certificato"] = _build_match(page.id, snippet, cast_value)
            if "numero_certificato_certificato" not in matches:
                snippet = _find_line_containing_token(lines, "CHARGE / CAST NO") or cast_value
                matches["numero_certificato_certificato"] = _build_match(page.id, snippet, cast_value)
        if "lega_certificato" not in matches and supplier_fields.get("alloy"):
            snippet = _find_line_containing_token(lines, "ALLOY") or supplier_fields["alloy"]
            matches["lega_certificato"] = _build_match(page.id, snippet, supplier_fields["alloy"])
        if "diametro_certificato" not in matches and supplier_fields.get("diameter"):
            snippet = _find_line_containing_token(lines, "DIAMETER") or supplier_fields["diameter"]
            matches["diametro_certificato"] = _build_match(page.id, snippet, supplier_fields["diameter"])
        if "peso_certificato" not in matches and supplier_fields.get("weight"):
            snippet = _find_line_containing_token(lines, "WEIGHT") or supplier_fields["weight"]
            matches["peso_certificato"] = _build_match(page.id, snippet, supplier_fields["weight"])
    return matches


def _detect_metalba_certificate_core_matches(
    pages: list[DocumentPage],
) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    for page in pages:
        lines = _page_lines(page)
        supplier_fields = _extract_metalba_match_fields(lines, document_type="certificato")
        if "ordine_cliente_certificato" not in matches and supplier_fields.get("ordine_cliente"):
            snippet = _find_line_containing_token(lines, supplier_fields["ordine_cliente"]) or supplier_fields["ordine_cliente"]
            matches["ordine_cliente_certificato"] = _build_match(page.id, snippet, supplier_fields["ordine_cliente"])
        if "lega_certificato" not in matches and supplier_fields.get("alloy"):
            snippet = (
                _find_line_containing_token(lines, "BARRA TONDA")
                or _find_line_containing_token(lines, "ESTRUSO")
                or supplier_fields.get("product_description_raw")
                or supplier_fields["alloy"]
            )
            matches["lega_certificato"] = _build_match(page.id, snippet, supplier_fields["alloy"])
        if "diametro_certificato" not in matches and supplier_fields.get("diameter"):
            snippet = (
                _find_line_containing_token(lines, "BARRA TONDA")
                or supplier_fields.get("product_description_raw")
                or supplier_fields["diameter"]
            )
            matches["diametro_certificato"] = _build_match(page.id, snippet, supplier_fields["diameter"])
        if "peso_certificato" not in matches and supplier_fields.get("net_weight"):
            snippet = (
                _find_line_containing_token(lines, "NETTO")
                or _find_line_containing_token(lines, "PESO")
                or _find_line_containing_token(lines, "WEIGHT")
                or supplier_fields["net_weight"]
            )
            matches["peso_certificato"] = _build_match(page.id, snippet, supplier_fields["net_weight"])
    return matches


def _detect_aluminium_bozen_certificate_core_matches(
    pages: list[DocumentPage],
) -> dict[str, dict[str, str | int]]:
    matches: dict[str, dict[str, str | int]] = {}
    crop_cache: dict[tuple[int, str], list[str]] = {}
    for page in pages:
        lines = _page_lines(page)
        normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]

        if "numero_certificato_certificato" not in matches:
            certificate_number = _extract_aluminium_bozen_certificate_number(lines, normalized_lines)
            if certificate_number is not None:
                matches["numero_certificato_certificato"] = _build_match(page.id, certificate_number[0], certificate_number[1])

        if "articolo_certificato" not in matches:
            article = _extract_value_near_anchor(lines, ("article",), pattern=bozen_fields.TEXT_ARTICLE_PATTERN)
            if article is not None:
                matches["articolo_certificato"] = _build_match(page.id, f"ARTICLE | {article}", article)

        if "codice_cliente_certificato" not in matches:
            profile_code = _extract_aluminium_bozen_profile_code(lines)
            if profile_code is not None:
                matches["codice_cliente_certificato"] = _build_match(page.id, profile_code, profile_code)

        if "ordine_cliente_certificato" not in matches:
            customer_order = _extract_aluminium_bozen_customer_order(lines, document_type="certificato")
            if customer_order is not None:
                snippet = _find_line_containing_token(lines, "CUSTOMER") or customer_order
                matches["ordine_cliente_certificato"] = _build_match(page.id, snippet, customer_order)

        if "lega_certificato" not in matches:
            alloy_payload = _extract_aluminium_bozen_certificate_alloy(lines, normalized_lines)
            if alloy_payload is not None:
                matches["lega_certificato"] = _build_match(page.id, alloy_payload[0], alloy_payload[1])

        if "diametro_certificato" not in matches:
            diameter_payload = _extract_aluminium_bozen_certificate_diameter(lines, normalized_lines)
            if diameter_payload is not None:
                matches["diametro_certificato"] = _build_match(page.id, diameter_payload[0], diameter_payload[1])

        if "colata_certificato" not in matches:
            cast_payload = _extract_aluminium_bozen_certificate_cast(lines, normalized_lines)
            if cast_payload is not None:
                matches["colata_certificato"] = _build_match(page.id, cast_payload[0], cast_payload[1])

        if "peso_certificato" not in matches:
            weight_payload = _extract_aluminium_bozen_certificate_weight(lines, normalized_lines)
            if weight_payload is not None:
                matches["peso_certificato"] = _build_match(page.id, weight_payload[0], weight_payload[1])

        identity_crop_lines = _extract_aluminium_bozen_certificate_crop_lines(page, "identity", crop_cache)
        if identity_crop_lines:
            identity_normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in identity_crop_lines]

            if "codice_cliente_certificato" not in matches:
                profile_code = _extract_aluminium_bozen_profile_code(identity_crop_lines)
                if profile_code is not None:
                    matches["codice_cliente_certificato"] = _build_match(page.id, profile_code, profile_code)

            if "diametro_certificato" not in matches:
                diameter_payload = _extract_aluminium_bozen_certificate_diameter(identity_crop_lines, identity_normalized_lines)
                if diameter_payload is not None:
                    matches["diametro_certificato"] = _build_match(page.id, diameter_payload[0], diameter_payload[1])

            if "peso_certificato" not in matches:
                weight_payload = _extract_aluminium_bozen_certificate_weight(identity_crop_lines, identity_normalized_lines)
                if weight_payload is not None:
                    matches["peso_certificato"] = _build_match(page.id, weight_payload[0], weight_payload[1])

        chemistry_crop_lines = _extract_aluminium_bozen_certificate_crop_lines(page, "chemistry", crop_cache)
        if chemistry_crop_lines:
            chemistry_normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in chemistry_crop_lines]

            if "colata_certificato" not in matches:
                cast_payload = _extract_aluminium_bozen_certificate_cast(chemistry_crop_lines, chemistry_normalized_lines)
                if cast_payload is not None:
                    matches["colata_certificato"] = _build_match(page.id, cast_payload[0], cast_payload[1])

    return matches


def _extract_aluminium_bozen_certificate_crop_lines(
    page: DocumentPage,
    crop_name: str,
    cache: dict[tuple[int, str], list[str]],
) -> list[str]:
    cache_key = (page.id, crop_name)
    if cache_key in cache:
        return cache[cache_key]

    storage_key = getattr(page, "immagine_pagina_storage_key", None)
    if not storage_key:
        cache[cache_key] = []
        return []

    image_path = Path(settings.document_storage_root) / Path(str(storage_key))
    if not image_path.exists():
        cache[cache_key] = []
        return []

    crop_specs: dict[str, tuple[tuple[float, float, float, float], tuple[str, ...]]] = {
        "identity": ((0.08, 0.10, 0.92, 0.40), ("--psm 4", "--psm 6")),
        "chemistry": ((0.08, 0.38, 0.92, 0.62), ("--psm 4", "--psm 11")),
    }
    spec = crop_specs.get(crop_name)
    if spec is None:
        cache[cache_key] = []
        return []

    (left_ratio, top_ratio, right_ratio, bottom_ratio), psm_modes = spec

    try:
        with Image.open(image_path) as image:
            width, height = image.size
            left = int(width * left_ratio)
            top = int(height * top_ratio)
            right = int(width * right_ratio)
            bottom = int(height * bottom_ratio)
            if right <= left or bottom <= top:
                cache[cache_key] = []
                return []
            crop = image.crop((left, top, right, bottom))
    except OSError:
        cache[cache_key] = []
        return []

    seen_lines: set[str] = set()
    merged_lines: list[str] = []
    for config in psm_modes:
        try:
            text = pytesseract.image_to_string(crop, lang="eng+ita+deu", config=config)
        except (OSError, pytesseract.TesseractNotFoundError):
            continue
        for line in text.splitlines():
            cleaned = line.strip()
            if not cleaned:
                continue
            if cleaned in seen_lines:
                continue
            seen_lines.add(cleaned)
            merged_lines.append(cleaned)

    cache[cache_key] = merged_lines
    return merged_lines


def normalize_impol_packing_list_root(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    match = re.search(r"\b(\d{1,6})\s*[-/]\s*\d{1,2}\b", cleaned)
    if match is not None:
        return str(int(match.group(1)))
    match = re.search(r"\b(\d{1,6})\b", cleaned)
    if match is not None:
        return str(int(match.group(1)))
    return None


def extract_row_supplier_match_fields(
    *,
    row: AcquisitionRow,
    ddt_values: dict[str, str | None],
    supplier_key: str | None,
) -> dict[str, str | None]:
    if supplier_key == "grupa_kety":
        return {
            "delivery_note_no": _string_or_none(row.ddt),
            "lot_number": _string_or_none(ddt_values.get("lot_batch_no")),
            "order_no": _string_or_none(row.ordine) or _string_or_none(ddt_values.get("ordine")),
            "heat": _string_or_none(ddt_values.get("heat_no")),
            "customer_part_number": _string_or_none(ddt_values.get("product_code")),
        }

    if supplier_key == "aww":
        return {
            "your_part_number": _string_or_none(ddt_values.get("article_code")),
            "part_number": _string_or_none(ddt_values.get("profile_code")) or _string_or_none(ddt_values.get("product_code")),
            "order_confirmation_root": _normalize_order_confirmation_root(
                _string_or_none(ddt_values.get("order_confirmation_root"))
                or _string_or_none(ddt_values.get("supplier_order_no"))
                or _string_or_none(ddt_values.get("batch_number_oc_raw"))
            ),
            "alloy": _string_or_none(row.lega_base) or _string_or_none(ddt_values.get("lega")),
            "diameter": _string_or_none(row.diametro) or _string_or_none(ddt_values.get("diametro")),
            "weight": _string_or_none(row.peso) or _string_or_none(ddt_values.get("peso")),
        }

    if supplier_key == "impol":
        return {
            "packing_list_no": normalize_impol_packing_list_root(row.ddt) or _string_or_none(ddt_values.get("ddt")),
            "customer_order_no": _string_or_none(row.ordine) or _string_or_none(ddt_values.get("ordine")),
            "supplier_order_no": _string_or_none(ddt_values.get("supplier_order_no")),
            "product_code": _string_or_none(ddt_values.get("product_code")),
            "charge": _string_or_none(row.colata) or _string_or_none(ddt_values.get("colata")),
            "diameter": _string_or_none(row.diametro) or _string_or_none(ddt_values.get("diametro")),
            "net_weight": _string_or_none(row.peso) or _string_or_none(ddt_values.get("peso")),
        }

    if supplier_key == "leichtmetall":
        charge_cast = (
            _string_or_none(row.colata)
            or _string_or_none(ddt_values.get("colata"))
            or _string_or_none(ddt_values.get("lot_batch_no"))
            or _string_or_none(row.cdq)
            or _string_or_none(ddt_values.get("cdq"))
        )
        return {
            "po_no": _string_or_none(row.ordine) or _string_or_none(ddt_values.get("customer_order_no")) or _string_or_none(ddt_values.get("ordine")),
            "customer_order_no": _string_or_none(row.ordine) or _string_or_none(ddt_values.get("customer_order_no")) or _string_or_none(ddt_values.get("ordine")),
            "supplier_order_no": _string_or_none(ddt_values.get("supplier_order_no")),
            "charge_cast_no": charge_cast,
            "cdq": charge_cast,
            "alloy": _string_or_none(row.lega_base) or _string_or_none(ddt_values.get("lega")),
            "diameter": _string_or_none(row.diametro) or _string_or_none(ddt_values.get("diametro")),
            "weight": _string_or_none(row.peso) or _string_or_none(ddt_values.get("peso")),
        }

    if supplier_key == "metalba":
        return {
            "vs_rif": _string_or_none(ddt_values.get("vs_rif")) or _string_or_none(row.ordine) or _string_or_none(ddt_values.get("ordine")),
            "rif_ord_root": _string_or_none(ddt_values.get("rif_ord_root")) or _normalize_commessa_root(_string_or_none(ddt_values.get("rif_ord"))),
        }

    if supplier_key == "aluminium_bozen":
        return {
            "article": _string_or_none(ddt_values.get("article_code")),
            "profile_code": _string_or_none(ddt_values.get("profile_code")) or _string_or_none(ddt_values.get("customer_code")),
            "customer_order_normalized": _string_or_none(ddt_values.get("customer_order_no")),
        }

    if supplier_key == "neuman":
        lot_token = (
            _string_or_none(row.colata)
            or _string_or_none(row.cdq)
            or _string_or_none(ddt_values.get("lot_batch_no"))
            or _string_or_none(ddt_values.get("colata"))
            or _string_or_none(ddt_values.get("cdq"))
        )
        return {
            "delivery_note_no": _string_or_none(row.ddt) or _string_or_none(ddt_values.get("ddt")),
            "lot_number": lot_token,
            "customer_material_number": _string_or_none(ddt_values.get("article_code")) or _string_or_none(ddt_values.get("product_code")),
            "customer_order_number": _string_or_none(row.ordine) or _string_or_none(ddt_values.get("customer_order_no")) or _string_or_none(ddt_values.get("ordine")),
            "alloy": _string_or_none(row.lega_base) or _string_or_none(ddt_values.get("lega")),
            "diameter": _string_or_none(row.diametro) or _string_or_none(ddt_values.get("diametro")),
            "weight": _string_or_none(row.peso) or _string_or_none(ddt_values.get("peso")),
        }

    return {}


def score_supplier_field_matches(
    *,
    supplier_key: str | None,
    row: AcquisitionRow,
    ddt_supplier_fields: dict[str, str | None],
    certificate_supplier_fields: dict[str, str | None],
) -> list[tuple[int, str]]:
    reasons: list[tuple[int, str]] = []

    def add_reason(points: int, label: str) -> None:
        reasons.append((points, label))

    if supplier_key == "metalba":
        if same_token(ddt_supplier_fields.get("vs_rif"), certificate_supplier_fields.get("ordine_cliente")):
            add_reason(95, "Vs. Rif. / Ordine Cliente coerenti")
    elif supplier_key == "leichtmetall":
        if same_token(ddt_supplier_fields.get("po_no"), certificate_supplier_fields.get("po_no")):
            add_reason(120, "PO-No coerente")
        elif same_token(ddt_supplier_fields.get("customer_order_no"), certificate_supplier_fields.get("customer_order_no")):
            add_reason(120, "PO-No coerente")
        if same_token(ddt_supplier_fields.get("charge_cast_no"), certificate_supplier_fields.get("charge_cast_no")):
            add_reason(110, "Charge/Cast coerente")
    elif supplier_key == "aww":
        if same_token(ddt_supplier_fields.get("your_part_number"), certificate_supplier_fields.get("kunden_teile_nr")):
            add_reason(110, "Your part number coerente")
        if same_token(ddt_supplier_fields.get("part_number"), certificate_supplier_fields.get("artikel_nr")):
            add_reason(100, "Part number / Artikel-Nr. coerenti")
        if same_token(ddt_supplier_fields.get("order_confirmation_root"), certificate_supplier_fields.get("auftragsbestaetigung_root")):
            add_reason(95, "Order confirmation root coerente")
        if same_token(ddt_supplier_fields.get("alloy"), certificate_supplier_fields.get("alloy")):
            add_reason(55, "Lega coerente")
        if same_token(ddt_supplier_fields.get("diameter"), certificate_supplier_fields.get("diameter")):
            add_reason(45, "Diametro coerente")
        if aww_weights_are_compatible(ddt_supplier_fields.get("weight"), certificate_supplier_fields.get("weight")):
            add_reason(25, "Peso coerente")
    elif supplier_key == "aluminium_bozen":
        if same_token(ddt_supplier_fields.get("article"), certificate_supplier_fields.get("article")):
            add_reason(100, "Article coerente")
        if same_token(ddt_supplier_fields.get("profile_code"), certificate_supplier_fields.get("profile_code")):
            add_reason(100, "Codice profilo coerente")
        if same_token(ddt_supplier_fields.get("customer_order_normalized"), certificate_supplier_fields.get("customer_order_normalized")):
            add_reason(45, "Ordine cliente normalizzato coerente")
    elif supplier_key == "zalco":
        if same_token(ddt_supplier_fields.get("tally_sheet_no"), certificate_supplier_fields.get("tally_sheet_no")):
            add_reason(120, "Tally sheet coerente")
        if same_token(ddt_supplier_fields.get("cast_no"), certificate_supplier_fields.get("cast_no")):
            add_reason(85, "Cast coerente")
        if same_token(ddt_supplier_fields.get("symbol"), certificate_supplier_fields.get("symbol")):
            add_reason(85, "Symbole coerente")
        if same_token(ddt_supplier_fields.get("code_art"), certificate_supplier_fields.get("code_art")):
            add_reason(85, "Code art coerente")
    elif supplier_key == "arconic_hannover":
        if same_token(ddt_supplier_fields.get("cast_number"), certificate_supplier_fields.get("cast_number")):
            add_reason(130, "Cast Number coerente")
        elif same_token(ddt_supplier_fields.get("cast_job_number"), certificate_supplier_fields.get("cast_job_number")):
            add_reason(110, "Cast/Job coerente")
        if same_token(ddt_supplier_fields.get("customer_item_number"), certificate_supplier_fields.get("customer_item_number")):
            add_reason(115, "Customer item coerente")
        if same_token(ddt_supplier_fields.get("arconic_item_number"), certificate_supplier_fields.get("arconic_item_number")):
            add_reason(110, "Arconic item coerente")
        if same_token(ddt_supplier_fields.get("line_no"), certificate_supplier_fields.get("line_no")):
            add_reason(90, "Line No. coerente")
        if same_token(ddt_supplier_fields.get("delivery_note_no"), certificate_supplier_fields.get("delivery_note_no")):
            add_reason(80, "Delivery note coerente")
        if same_token(ddt_supplier_fields.get("sales_order_number"), certificate_supplier_fields.get("sales_order_number")):
            add_reason(75, "Sales order coerente")
        if same_token(ddt_supplier_fields.get("customer_po"), certificate_supplier_fields.get("customer_po")):
            add_reason(75, "Customer P/O coerente")
        if same_token(ddt_supplier_fields.get("alloy"), certificate_supplier_fields.get("alloy")):
            add_reason(55, "Lega coerente")
        if same_token(ddt_supplier_fields.get("diameter"), certificate_supplier_fields.get("diameter")):
            add_reason(55, "Diametro coerente")
    elif supplier_key == "neuman":
        if same_token(ddt_supplier_fields.get("lot_number"), certificate_supplier_fields.get("lot_number")):
            add_reason(110, "Lot coerente")
        if same_token(ddt_supplier_fields.get("customer_material_number"), certificate_supplier_fields.get("customer_material_number")):
            add_reason(110, "Customer material number coerente")
        if same_token(ddt_supplier_fields.get("alloy"), certificate_supplier_fields.get("alloy")):
            add_reason(90, "Materiale coerente")
        if same_token(ddt_supplier_fields.get("diameter"), certificate_supplier_fields.get("diameter")):
            add_reason(90, "Diametro coerente")
        if neuman_weights_are_compatible(ddt_supplier_fields.get("weight"), certificate_supplier_fields.get("weight")):
            add_reason(70, "Peso coerente")
        if same_token(ddt_supplier_fields.get("delivery_note_no"), certificate_supplier_fields.get("delivery_note_no")):
            add_reason(45, "Delivery note coerente")
        if same_token(ddt_supplier_fields.get("customer_order_number"), certificate_supplier_fields.get("customer_order_number")):
            add_reason(35, "Customer order number coerente")
    elif supplier_key == "grupa_kety":
        if same_token(ddt_supplier_fields.get("delivery_note_no"), certificate_supplier_fields.get("delivery_note_no")):
            add_reason(120, "Delivery note coerente")
        if same_token(ddt_supplier_fields.get("lot_number"), certificate_supplier_fields.get("lot_number")):
            add_reason(120, "Lot coerente")
        if same_token(ddt_supplier_fields.get("order_no"), certificate_supplier_fields.get("order_no")):
            add_reason(90, "Order no coerente")
        if same_token(ddt_supplier_fields.get("heat"), certificate_supplier_fields.get("heat")):
            add_reason(100, "Heat coerente")
        if same_token(ddt_supplier_fields.get("customer_part_number"), certificate_supplier_fields.get("customer_part_number")):
            add_reason(90, "Customer part coerente")
    elif supplier_key == "impol":
        row_packing_list_root = normalize_impol_packing_list_root(row.ddt) or ddt_supplier_fields.get("packing_list_no")
        if same_token(row_packing_list_root, certificate_supplier_fields.get("packing_list_no")):
            add_reason(45, "Packing list coerente")
        if same_token(row.ordine, certificate_supplier_fields.get("customer_order_no")):
            add_reason(120, "Customer order coerente")
        elif same_token(ddt_supplier_fields.get("customer_order_no"), certificate_supplier_fields.get("customer_order_no")):
            add_reason(120, "Customer order coerente")
        if same_token(ddt_supplier_fields.get("supplier_order_no"), certificate_supplier_fields.get("supplier_order_no")):
            add_reason(70, "Supplier order coerente")
        if same_token(ddt_supplier_fields.get("product_code"), certificate_supplier_fields.get("product_code")):
            add_reason(60, "Product code coerente")
        if same_token(row.colata, certificate_supplier_fields.get("charge")):
            add_reason(110, "Charge coerente")
        elif same_token(ddt_supplier_fields.get("charge"), certificate_supplier_fields.get("charge")):
            add_reason(110, "Charge coerente")

    return reasons


def normalize_match_token(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    normalized = re.sub(r"[^A-Z0-9]", "", cleaned.upper())
    return normalized or None


def same_token(left: str | None, right: str | None) -> bool:
    return normalize_match_token(left) is not None and normalize_match_token(left) == normalize_match_token(right)


def weights_are_compatible(row_weight: str | None, certificate_weight: str | None) -> bool:
    left = _parse_weight_number(row_weight)
    right = _parse_weight_number(certificate_weight)
    if left is None or right is None:
        return False
    tolerance = max(0.02, max(abs(left), abs(right)) * 0.02)
    return abs(left - right) <= tolerance


def aww_weights_are_compatible(row_weight: str | None, certificate_weight: str | None) -> bool:
    left = _parse_aww_weight_number(row_weight)
    right = _parse_aww_weight_number(certificate_weight)
    if left is None or right is None:
        return False
    if abs(left - right) <= 1.0:
        return True
    return int(left) == int(right)


def neuman_weights_are_compatible(row_weight: str | None, certificate_weight: str | None) -> bool:
    left = _parse_neuman_weight_number(row_weight)
    right = _parse_neuman_weight_number(certificate_weight)
    if left is None or right is None:
        return False
    if abs(left - right) <= 1.0:
        return True
    return int(left) == int(right)


def _normalize_neuman_weight_result(value: str | None) -> str | None:
    parsed = _parse_neuman_weight_number(value)
    if parsed is None:
        return None
    return str(int(round(parsed)))


def _normalize_aww_weight_result(value: str | None) -> str | None:
    parsed = _parse_aww_weight_number(value)
    if parsed is None:
        return None
    return str(int(parsed))


def _parse_aww_weight_number(value: str | None) -> float | None:
    return _parse_neuman_weight_number(value)


def _parse_neuman_weight_number(value: str | None) -> float | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    token = cleaned.replace(" ", "")
    match = re.search(r"(?<!\d)-?\d{1,3}(?:[.,]\d{3})+(?:[.,]\d+)?(?!\d)|(?<!\d)-?\d+(?:[.,]\d+)?(?!\d)", token)
    if match is None:
        return None
    number_token = match.group(0)

    if re.fullmatch(r"-?\d{1,3}(?:\.\d{3})+,\d+", number_token):
        normalized = number_token.replace(".", "").replace(",", ".")
    elif re.fullmatch(r"-?\d{1,3}(?:,\d{3})+\.\d+", number_token):
        normalized = number_token.replace(",", "")
    elif re.fullmatch(r"-?\d{1,3}(?:[.,]\d{3})+", number_token):
        normalized = re.sub(r"[.,]", "", number_token)
    else:
        normalized = number_token.replace(",", ".")

    try:
        return float(normalized)
    except ValueError:
        return None


def document_contains_token(pages: list[DocumentPage], token: str | None) -> bool:
    cleaned_token = normalize_match_token(token)
    if cleaned_token is None:
        return False
    for page in pages:
        haystack = normalize_match_token(_best_page_text(page))
        if haystack and cleaned_token in haystack:
            return True
    return False


def _parse_weight_number(value: str | None) -> float | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    token = cleaned.replace(" ", "")

    # Prefer full-token parsing first so values like 3498.000 are interpreted
    # as decimals and not as the substring 498.000 matched as a thousands token.
    if re.fullmatch(r"-?\d{1,3}(?:[.,]\d{3})+", token):
        try:
            return float(re.sub(r"[.,]", "", token))
        except ValueError:
            return None
    if re.fullmatch(r"-?\d+(?:[.,]\d+)?", token):
        try:
            return float(token.replace(",", "."))
        except ValueError:
            return None

    thousand_token = re.search(r"(?<!\d)-?\d{1,3}(?:[.,]\d{3})+(?!\d)", token)
    if thousand_token is not None:
        try:
            return float(re.sub(r"[.,]", "", thousand_token.group(0)))
        except ValueError:
            return None
    match = re.search(r"(?<!\d)-?\d+(?:[.,]\d+)?(?!\d)", token)
    if match is None:
        return None
    try:
        return float(match.group(0).replace(",", "."))
    except ValueError:
        return None


def _extract_certificate_number(line: str) -> str | None:
    pattern = re.compile(
        r"(?:cert(?:ificate)?|cdq)[^\w]{0,6}(?:n|no|nr|n°)?[^\w]{0,6}([a-z0-9][a-z0-9/#-]{2,})",
        re.IGNORECASE,
    )
    match = pattern.search(line)
    if match is None:
        return None
    return match.group(1)


def _extract_certificate_number_payload(lines: list[str], page_id: int) -> dict[str, str | int] | None:
    tally_sheet_payload = _extract_tally_sheet_number_payload(lines, page_id)
    if tally_sheet_payload is not None:
        return tally_sheet_payload

    anchored_patterns = (
        r"\bCERT\.?\s*NO\.?\s*([0-9]{4,}(?:[#/-][A-Z0-9]{1,2})?)\b",
        r"\bNO\.?\s*CERT\.?\s*([0-9]{4,}(?:[#/-][A-Z0-9]{1,2})?)\b",
        r"\bNR\.?\s*CERT\.?\s*([0-9]{4,}(?:[#/-][A-Z0-9]{1,2})?)\b",
        r"\bCDQ\b[^\dA-Z]{0,6}([0-9]{4,}(?:[#/-][A-Z0-9]{1,2})?)\b",
    )
    for line in lines:
        normalized_line = _normalize_mojibake_numeric_text(line)
        for pattern in anchored_patterns:
            match = re.search(pattern, normalized_line, re.IGNORECASE)
            if match is not None:
                value = match.group(1)
                if value.upper() not in {"10204", "0000"}:
                    return {"page_id": page_id, "snippet": line, "standardized": value, "final": value}

    direct = _extract_anchor_value_from_lines(
        lines,
        anchors=(
            "cert.no",
            "cert no",
            "n°.cert",
            "n° cert",
            "nr.cert",
            "nr cert",
            "no.cert",
            "no cert",
            "cdq",
        ),
        pattern=r"\b[0-9]{4,}(?:[#/-][A-Z0-9]{1,2})?\b",
        exclude_tokens={"10204", "31", "3", "1"},
        lookahead=12,
        preserve_case=True,
    )
    if direct is not None:
        snippet, value = direct
        return {"page_id": page_id, "snippet": snippet, "standardized": value, "final": value}

    for line in lines:
        cert_number = _extract_certificate_number(line)
        if (
            cert_number is not None
            and cert_number not in {"IFICATE", "CERTIFICATE"}
            and any(char.isdigit() for char in cert_number)
        ):
            return {"page_id": page_id, "snippet": line, "standardized": cert_number, "final": cert_number}
    return None


def _extract_certificate_cast_payload(lines: list[str], page_id: int) -> dict[str, str | int] | None:
    explicit_cast = _extract_explicit_cast_number_payload(lines, page_id)
    if explicit_cast is not None:
        return explicit_cast

    extracted = _extract_anchor_value_from_lines(
        lines,
        anchors=("charge/ cast no", "charge/cast no", "cast no", "cast nr", "cast batch nr", "cast batch no", "heat no", "colata", "batch no", "batch nr", "coulee"),
        pattern=r"\b[A-Z0-9]{4,}[A-Z]?\b",
        exclude_tokens={"CHARGE", "CAST", "BATCH", "HEAT", "NO", "COULEE"},
        lookahead=4,
    )
    if extracted is None:
        return None
    snippet, value = extracted
    if value.upper() in {"COLATA", "CHARGE", "CAST", "BATCH"}:
        return None
    if not any(char.isdigit() for char in value):
        return None
    return {"page_id": page_id, "snippet": snippet, "standardized": value, "final": value}


def _extract_certificate_weight_payload(lines: list[str], page_id: int) -> dict[str, str | int] | None:
    weight_patterns = (
        r"(?:gewicht|weight)\s*[:=]?\s*(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?)\s*kg",
        r"(?:peso netto|net weight)\s*[:=]?\s*(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?)\s*kg",
        r"(?:poids net|netto)\s*[:=]?\s*(\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?)\s*kg",
    )
    for line in lines:
        lowered = line.casefold()
        if (
            "weight" not in lowered
            and "peso netto" not in lowered
            and "net weight" not in lowered
            and "gewicht" not in lowered
            and "poids net" not in lowered
        ):
            continue
        for pattern in weight_patterns:
            weight_match = re.search(pattern, lowered)
            if weight_match is not None:
                value = _normalize_weight(weight_match.group(1))
                return {"page_id": page_id, "snippet": line, "standardized": value, "final": value}
    return None


def _extract_anchor_value_from_lines(
    lines: list[str],
    *,
    anchors: tuple[str, ...],
    pattern: str,
    exclude_tokens: set[str] | None = None,
    lookahead: int = 4,
    preserve_case: bool = False,
) -> tuple[str, str] | None:
    compiled = re.compile(pattern, re.IGNORECASE)
    excluded = {token.upper() for token in (exclude_tokens or set())}

    def _first_candidate(value_line: str) -> str | None:
        for match in compiled.finditer(value_line):
            token = match.group(0).strip()
            if token.upper() in excluded:
                continue
            return token if preserve_case else token.upper()
        return None

    for index, line in enumerate(lines):
        lowered = line.casefold()
        if not any(anchor in lowered for anchor in anchors):
            continue

        same_line = _first_candidate(line)
        if same_line is not None:
            return line, same_line

        for candidate in lines[index + 1 : min(index + 1 + lookahead, len(lines))]:
            extracted = _first_candidate(candidate)
            if extracted is not None:
                return f"{line} | {candidate}", extracted
    return None


def _extract_tally_sheet_number_payload(lines: list[str], page_id: int) -> dict[str, str | int] | None:
    for index, line in enumerate(lines):
        lowered = line.casefold()
        if "tally sheet" not in lowered and "no. avis" not in lowered and "no. ais" not in lowered:
            continue

        same_line_match = re.search(r"\b(0{0,4}\d{5})\b", line)
        if same_line_match is not None:
            value = str(int(same_line_match.group(1)))
            return {"page_id": page_id, "snippet": line, "standardized": value, "final": value}

        for candidate in lines[index + 1 : min(index + 5, len(lines))]:
            candidate_match = re.search(r"\b(0{0,4}\d{5})\b", candidate)
            if candidate_match is not None:
                value = str(int(candidate_match.group(1)))
                return {"page_id": page_id, "snippet": f"{line} | {candidate}", "standardized": value, "final": value}
    return None


def _extract_explicit_cast_number_payload(lines: list[str], page_id: int) -> dict[str, str | int] | None:
    for index, line in enumerate(lines):
        lowered = line.casefold()
        if "cast nr" not in lowered and "cast no" not in lowered and "coulee" not in lowered and "colata" not in lowered:
            continue

        same_line_match = re.search(r"\b(\d{5,}[A-Z]?)\b", line.upper())
        if same_line_match is not None:
            value = same_line_match.group(1)
            return {"page_id": page_id, "snippet": line, "standardized": value, "final": value}

        for candidate in lines[index + 1 : min(index + 5, len(lines))]:
            candidate_match = re.search(r"^\s*(?:\d{4}\s+)?(\d{5,}[A-Z]?)\b", candidate.upper())
            if candidate_match is not None:
                value = candidate_match.group(1)
                return {"page_id": page_id, "snippet": f"{line} | {candidate}", "standardized": value, "final": value}
    return None


def _extract_value_near_anchor(
    lines: list[str],
    anchors: tuple[str, ...],
    *,
    pattern: str | None = None,
) -> str | None:
    compiled = re.compile(pattern) if pattern else None
    for index, line in enumerate(lines):
        lowered = line.casefold()
        if not any(anchor in lowered for anchor in anchors):
            continue

        same_line_candidate = line
        if compiled is not None:
            match = compiled.search(same_line_candidate)
            if match is not None:
                return match.group(0).strip()
        else:
            extracted = _extract_last_code_token(same_line_candidate)
            if extracted is not None:
                return extracted

        for candidate in lines[index + 1 : min(index + 4, len(lines))]:
            if compiled is not None:
                match = compiled.search(candidate)
                if match is not None:
                    return match.group(0).strip()
            else:
                extracted = _extract_last_code_token(candidate)
                if extracted is not None:
                    return extracted
    return None


def _extract_last_code_token(line: str) -> str | None:
    tokens = re.findall(r"[A-Z0-9][A-Z0-9./-]{2,}", _normalize_mojibake_numeric_text(line).upper())
    for token in reversed(tokens):
        if token not in {"COMMESSA", "ORDINE", "CLIENTE", "CUSTOMER", "PART", "NUMBER", "RIF", "VS"}:
            return token
    return None


def _normalize_commessa_root(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    match = re.match(r"(\d+/\d+)", cleaned)
    if match is not None:
        return match.group(1)
    return cleaned.split("/", 1)[0]


def _normalize_order_confirmation_root(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    match = re.search(r"\d{6,}", cleaned)
    if match is None:
        return None
    return match.group(0)


def _extract_aww_match_fields(lines: list[str], *, document_type: str) -> dict[str, str]:
    if document_type == "ddt":
        alloy_temper_raw = _extract_aww_ddt_alloy_temper(lines)
        return {
            "your_part_number": _normalize_aww_customer_material_number(
                _extract_value_near_anchor(lines, ("your part number",))
            ),
            "part_number": _normalize_aww_part_number(
                _extract_value_near_anchor(lines, ("part number",)) or _extract_code_pattern(lines, r"\bP3-\d{5}-\d{4}\b")
            ),
            "order_confirmation_root": _normalize_order_confirmation_root(
                _extract_value_near_anchor(lines, ("batch number (oc)", "batch number oc"))
                or _extract_value_near_anchor(lines, ("order confirmation",))
            ),
            "alloy": _normalize_aww_alloy(alloy_temper_raw),
            "diameter": _extract_aww_diameter(lines, document_type=document_type),
            "weight": _extract_aww_weight(lines, document_type=document_type),
        }

    material_raw = _extract_value_near_anchor(lines, ("werkstoff", "material"))
    temper_raw = _extract_value_near_anchor(lines, ("zustand", "temper"))
    return {
        "kunden_teile_nr": _normalize_aww_customer_material_number(
            _extract_value_near_anchor(lines, ("kunden-teile-nr", "customer part number"))
        ),
        "artikel_nr": _normalize_aww_part_number(
            _extract_value_near_anchor(lines, ("artikel-nr", "article no", "article number", "part no"))
        ),
        "auftragsbestaetigung_root": _normalize_order_confirmation_root(
            _extract_value_near_anchor(lines, ("auftragsbestätigung", "auftragsbestatigung", "order confirmation"))
        ),
        "alloy": _normalize_aww_alloy(" ".join(item for item in (material_raw, temper_raw) if item)),
        "diameter": _extract_aww_diameter(lines, document_type=document_type),
        "weight": _extract_aww_weight(lines, document_type=document_type),
    }


def _normalize_aww_customer_material_number(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    match = re.search(r"\bA[0-9A-Z]{6,}\b", cleaned.upper())
    return match.group(0) if match is not None else None


def _normalize_aww_part_number(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    match = re.search(r"\bP3-\d{5}-\d{4}\b", cleaned.upper())
    return match.group(0) if match is not None else None


def _normalize_aww_alloy(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    normalized = re.sub(r"\s+", " ", cleaned.upper()).strip()
    base: str | None = None
    if "6082A" in normalized or "ALSI1MGMN(A)" in normalized:
        base = "6082A"
    elif "6082" in normalized or "ALSI1MGMN" in normalized:
        base = "6082"
    temper_match = re.search(r"\bT\d+[A-Z0-9/-]*\b", normalized)
    temper = temper_match.group(0) if temper_match is not None else None
    if base and temper:
        return f"{base} {temper}"
    return base


def _extract_aww_diameter(lines: list[str], *, document_type: str) -> str | None:
    patterns = (
        r"\bOUTER\s*[ØO]?\s*[:=]?\s*([0-9]+(?:[.,][0-9]+)?)\s*MM\b",
        r"\bABMESSUNG\b.*?[ØO]\s*([0-9]+(?:[.,][0-9]+)?)\s*MM\b",
        r"[ØO]\s*([0-9]+(?:[.,][0-9]+)?)\s*MM\b",
        r"\b([0-9]+(?:[.,][0-9]+)?)\s*MM\b",
    )
    for line in lines:
        upper_line = line.upper()
        if document_type == "ddt" and not any(
            token in upper_line for token in ("OUTER", "RUNDRSTANGE", "RUNDSTANGE", "YOUR PART NUMBER", "PART NUMBER")
        ):
            continue
        for pattern in patterns:
            match = re.search(pattern, upper_line)
            if match is not None:
                return _normalize_decimal_value(match.group(1))
    return None


def _extract_aww_weight(lines: list[str], *, document_type: str) -> str | None:
    anchor_terms = (
        ("NET WEIGHT", "NET WEIGHT"),
        ("DELIVERY QUANTITY", "DELIVERY QUANTITY"),
        ("NET KG", "NET KG"),
    )
    for line in lines:
        upper_line = line.upper()
        if document_type == "ddt" and "NET WEIGHT" not in upper_line:
            continue
        if document_type == "certificato" and not any(term in upper_line for term in ("NET WEIGHT", "DELIVERY QUANTITY")):
            continue
        matches = re.findall(r"\d{1,3}(?:[.,]\d{3})*(?:[.,]\d+)?", upper_line)
        if matches:
            return _normalize_weight(matches[-1])
    return None


def _extract_aww_certificate_number(lines: list[str]) -> str | None:
    for line in lines:
        match = re.search(
            r"\b(?:ZEUGNIS-NR|CERTIFICATE NO)\.?\s*[:.]?\s*([A-Z0-9-]{5,})\b",
            line,
            re.IGNORECASE,
        )
        if match is not None:
            return match.group(1)
    return None


def _extract_aww_charge_number(lines: list[str]) -> str | None:
    for line in lines:
        match = re.search(r"\bCHARGE\s+NR\.?\s*([0-9]{5,})\b", line.upper())
        if match is not None:
            return match.group(1)
    return None


def _extract_aww_ddt_alloy_temper(lines: list[str]) -> str | None:
    value = _extract_value_near_anchor(lines, ("legierung/zustand", "legierung", "zustand"))
    if value is not None:
        return value
    for line in lines:
        upper_line = line.upper()
        if "EN AW-" in upper_line and "/T" in upper_line:
            return upper_line
    return None


def _extract_code_pattern(lines: list[str], pattern: str) -> str | None:
    compiled = re.compile(pattern)
    for line in lines:
        match = compiled.search(line.upper())
        if match is not None:
            return match.group(0)
    return None


def _extract_aluminium_bozen_profile_code(lines: list[str]) -> str | None:
    def _candidate_from_text(source: str) -> str | None:
        for match in re.finditer(r"\bA[0-9A-Z]{5,}\b", source):
            token = _normalize_aluminium_bozen_profile_code(match.group(0))
            if len(re.findall(r"\d", token)) < 5:
                continue
            if len(token) < 7:
                continue
            return token
        return None

    for index, line in enumerate(lines):
        normalized = _normalize_mojibake_numeric_text(line).upper()
        if (
            "SECTION DESC" not in normalized
            and "DESCRIZIONE PROFILO CLIENTE" not in normalized
            and "PROFIL NR" not in normalized
        ):
            continue
        window = [normalized, *(_normalize_mojibake_numeric_text(candidate).upper() for candidate in lines[index + 1 : min(index + 12, len(lines))])]
        for candidate in window:
            extracted = _candidate_from_text(candidate)
            if extracted is not None:
                return extracted
    return None


def _extract_aluminium_bozen_customer_order(lines: list[str], *, document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]

    if document_type == "ddt":
        for line in normalized_lines:
            if "VS. ODV" not in line and "VS ODV" not in line and "RIF. ORDINE CLIENTE" not in line:
                continue
            normalized = _normalize_customer_order_tokens(line)
            if _is_normalized_customer_order(normalized):
                return normalized
        return None

    anchors = (
        "CUSTOMER",
        "KUNDENAUFTRAGS",
        "COMMANDE CLIENT",
        "ORDINE CLIENTE",
    )
    for index, line in enumerate(normalized_lines):
        if not any(anchor in line for anchor in anchors):
            continue
        if "CUSTOMER" in line and "ORDER" not in line and "COMMANDE CLIENT" not in line and "ORDINE CLIENTE" not in line:
            continue
        for candidate in normalized_lines[index : min(index + 5, len(normalized_lines))]:
            normalized = _normalize_customer_order_tokens(candidate)
            if _is_normalized_customer_order(normalized):
                return normalized
    return None


def _extract_aluminium_bozen_certificate_number(
    lines: list[str],
    normalized_lines: list[str],
) -> tuple[str, str] | None:
    for index, line in enumerate(normalized_lines):
        if "CERT.NO" not in line and "CERT NO" not in line and "CERTNC" not in line:
            continue
        raw_window = lines[index : min(index + 4, len(lines))]
        previous_four_digit_token: str | None = None
        for offset, raw_candidate in enumerate(raw_window):
            source = _normalize_mojibake_numeric_text(raw_candidate)
            for token in re.findall(r"\b\d{5,7}[A-Z]?\b", source, re.IGNORECASE):
                if token.upper() in {"10204"}:
                    continue
                if re.fullmatch(r"20\d{2}", token):
                    continue
                return " | ".join(raw_window[: offset + 1]), token
            for token in re.findall(r"\b\d{4}\b", source):
                if re.fullmatch(r"20\d{2}", token):
                    continue
                if previous_four_digit_token is not None and token.startswith(previous_four_digit_token[1:]):
                    return " | ".join(raw_window[: offset + 1]), f"{previous_four_digit_token[0]}{token}"
                previous_four_digit_token = token
    return None


def _normalize_aluminium_bozen_profile_code(value: str) -> str:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return value
    token = cleaned.upper()
    if not token.startswith("A"):
        return token
    normalized_chars = [token[0]]
    for char in token[1:]:
        if char in {"O", "Q", "D"}:
            normalized_chars.append("0")
        elif char == "I":
            normalized_chars.append("1")
        else:
            normalized_chars.append(char)
    return "".join(normalized_chars)


def _extract_aluminium_bozen_certificate_alloy(
    lines: list[str],
    normalized_lines: list[str],
) -> tuple[str, str] | None:
    for index, line in enumerate(normalized_lines):
        if (
            "ALLOY" not in line
            and "PHYS.STATE" not in line
            and "SECTION DESC" not in line
            and "DESCRIZIONE PROFILO CLIENTE" not in line
            and "LEGIERUNG" not in line
        ):
            continue
        window = [line, *normalized_lines[index + 1 : min(index + 12, len(normalized_lines))]]
        raw_window = [lines[index], *lines[index + 1 : min(index + 12, len(lines))]]
        for offset, candidate in enumerate(window):
            match = re.search(bozen_fields.CERTIFICATE_ALLOY_PATTERN, bozen_fields.normalize_g_state(candidate))
            if match is not None:
                value = f"{match.group(1)} {match.group(2).replace(' / ', ' ').replace('/', ' ')}"
                value = re.sub(r"\s+", " ", value).strip()
                snippet = " | ".join(raw_window[: offset + 1])
                return snippet, value
    return None


def _extract_aluminium_bozen_certificate_diameter(
    lines: list[str],
    normalized_lines: list[str],
) -> tuple[str, str] | None:
    def _normalize_diameter_candidate(raw_value: str) -> str | None:
        normalized = _normalize_decimal_value(raw_value)
        if normalized is None:
            return None
        try:
            numeric_value = float(normalized.replace(",", "."))
        except ValueError:
            return None
        if not 0 < numeric_value <= 400:
            return None
        return normalized

    for index, line in enumerate(normalized_lines):
        if "PROFIL CLIENT" in line or "SECTION DESC" in line:
            same_line_profile_match = re.search(r"\bBARRA\s+TONDA\s+([0-9]{2,3}(?:[.,][0-9]+)?)\b", line)
            if same_line_profile_match is not None:
                normalized = _normalize_diameter_candidate(same_line_profile_match.group(1))
                if normalized is not None:
                    return lines[index], normalized
            same_line = re.search(r"\b([0-9]{2,3}(?:[.,][0-9]+)?)\b", line)
            if same_line is not None:
                normalized = _normalize_diameter_candidate(same_line.group(1))
                if normalized is not None:
                    return lines[index], normalized
            for offset, candidate in enumerate(normalized_lines[index + 1 : min(index + 12, len(normalized_lines))], start=1):
                profile_match = re.search(r"\bBARRA\s+TONDA\s+([0-9]{2,3}(?:[.,][0-9]+)?)\b", candidate)
                if profile_match is not None:
                    normalized = _normalize_diameter_candidate(profile_match.group(1))
                    if normalized is not None:
                        return f"{lines[index]} | {lines[index + offset]}", normalized
                profile_nr_match = re.search(r"\b([0-9]{2,3}(?:[.,][0-9]+)?)\s+LEGIERUNG\b", candidate)
                if profile_nr_match is not None:
                    normalized = _normalize_diameter_candidate(profile_nr_match.group(1))
                    if normalized is not None:
                        return f"{lines[index]} | {lines[index + offset]}", normalized
                isolated_match = re.fullmatch(r"\s*([0-9]{2,3}(?:[.,][0-9]+)?)\s*", candidate)
                if isolated_match is not None:
                    normalized = _normalize_diameter_candidate(isolated_match.group(1))
                    if normalized is not None:
                        return f"{lines[index]} | {lines[index + offset]}", normalized

    for index, line in enumerate(normalized_lines):
        profile_code_match = re.search(r"\bA\d[0-9A-Z]{4,}\b", line)
        if profile_code_match is None:
            continue
        for offset, candidate in enumerate(normalized_lines[index : min(index + 5, len(normalized_lines))]):
            isolated_match = re.fullmatch(r"\s*([0-9]{2,3}(?:[.,][0-9]+)?)\s*", candidate)
            if isolated_match is not None:
                normalized = _normalize_diameter_candidate(isolated_match.group(1))
                if normalized is not None:
                    raw_snippet = lines[index]
                    if offset:
                        raw_snippet = f"{lines[index]} | {lines[index + offset]}"
                    return raw_snippet, normalized

    for index, line in enumerate(normalized_lines):
        profile_match = re.search(r"\bBARRA\s+TONDA\s+([0-9]{2,3}(?:[.,][0-9]+)?)\b", line)
        if profile_match is not None:
            normalized = _normalize_diameter_candidate(profile_match.group(1))
            if normalized is not None:
                return lines[index], normalized
    return None


def _extract_aluminium_bozen_certificate_cast(
    lines: list[str],
    normalized_lines: list[str],
) -> tuple[str, str] | None:
    def _extract_cast_candidate(source: str) -> str | None:
        for pattern in (
            r"\b([A-Z]\d{5,}[A-Z]?)\b",
            r"\b(\d{5,}[A-Z]\d)\b",
            r"\b(\d{5,}[A-Z])\b",
            r"\b(\d{5,})\b",
        ):
            match = re.search(pattern, source.upper())
            if match is not None:
                token = match.group(1).strip().upper()
                return token
        return None

    for index, line in enumerate(normalized_lines):
        if "CAST BATCH" not in line and "CHARGE" not in line and "COLATA" not in line:
            continue
        same_line_raw = _extract_cast_candidate(lines[index])
        if same_line_raw is not None:
            return lines[index], same_line_raw
        same_line = _extract_cast_candidate(line)
        if same_line is not None:
            return lines[index], same_line
        for offset, candidate in enumerate(normalized_lines[index + 1 : min(index + 8, len(normalized_lines))], start=1):
            raw_candidate = lines[index + offset]
            candidate_match = _extract_cast_candidate(raw_candidate) or _extract_cast_candidate(candidate)
            if candidate_match is not None:
                return f"{lines[index]} | {lines[index + offset]}", candidate_match
    return None


def _extract_aluminium_bozen_certificate_weight(
    lines: list[str],
    normalized_lines: list[str],
) -> tuple[str, str] | None:
    for index, line in enumerate(normalized_lines):
        if "NET WEIGHT" not in line and "NETGEWICHT" not in line and "POIDS NET" not in line:
            continue
        same_line = re.search(r"\b([0-9]{1,3}(?:[.,][0-9]{3})|[0-9]+[.,][0-9]{3})\b", line)
        if same_line is not None:
            normalized = _normalize_weight(same_line.group(1))
            if normalized is not None:
                return lines[index], normalized
        for offset, candidate in enumerate(normalized_lines[index + 1 : min(index + 16, len(normalized_lines))], start=1):
            if any(token in candidate for token in ("COMPOSIZIONE CHIMICA", "CHEMICAL COMPOSITION", "CARATTERISTICHE MECCANICHE", "MECHANICAL PROPERTIES")):
                break
            candidate_match = re.search(r"\b([0-9]{1,3}(?:[.,][0-9]{3})|[0-9]+[.,][0-9]{3})\b", candidate)
            if candidate_match is not None:
                normalized = _normalize_weight(candidate_match.group(1))
                if normalized is not None:
                    return f"{lines[index]} | {lines[index + offset]}", normalized
    return None


def _find_line_containing_token(lines: list[str], token: str) -> str | None:
    normalized_token = token.upper()
    for line in lines:
        if normalized_token in _normalize_mojibake_numeric_text(line).upper():
            return line
    return None


def _extract_zalco_match_fields(lines: list[str], *, document_type: str) -> dict[str, str]:
    return {
        "tally_sheet_no": _extract_zalco_tally_sheet_number(lines, document_type=document_type),
        "cast_no": _extract_zalco_cast_number(lines),
        "symbol": _extract_zalco_symbol(lines),
        "code_art": _extract_zalco_code_art(lines),
    }


def _extract_zalco_tally_sheet_number(lines: list[str], *, document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]

    if document_type == "ddt":
        for line in normalized_lines:
            match = re.search(r"\bORDER\b.*?\b\d{8}\b.*?\b(0{0,4}\d{5})\b", line)
            if match is not None:
                return str(int(match.group(1)))

    for index, line in enumerate(normalized_lines):
        if "TALLY SHEET" not in line and "NO. AVIS" not in line and "NO. AIS" not in line:
            continue
        match = re.search(r"\b(0{0,4}\d{5})\b", line)
        if match is not None:
            return str(int(match.group(1)))
        for candidate in normalized_lines[index + 1 : min(index + 4, len(normalized_lines))]:
            candidate_match = re.search(r"\b(0{0,4}\d{5})\b", candidate)
            if candidate_match is not None:
                return str(int(candidate_match.group(1)))
    return None


def _extract_zalco_cast_number(lines: list[str]) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    for index, line in enumerate(normalized_lines):
        if "CAST NR" not in line and "COULEE" not in line:
            continue
        match = re.search(r"\b(\d{5})\b", line)
        if match is not None:
            return match.group(1)
        for candidate in normalized_lines[index + 1 : min(index + 4, len(normalized_lines))]:
            candidate_match = re.search(r"^\s*(?:\d{4}\s+)?(\d{5})\b", candidate)
            if candidate_match is not None:
                return candidate_match.group(1)
    return None


def _extract_zalco_symbol(lines: list[str]) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    for index, line in enumerate(normalized_lines):
        if "SYMBOLE" in line:
            same_line_match = re.search(r"\bSYMBOLE\s+([0-9]{5,})\b", line)
            if same_line_match is not None:
                return same_line_match.group(1)
            for candidate in normalized_lines[index + 1 : min(index + 4, len(normalized_lines))]:
                candidate_match = re.search(r"\b([0-9]{5,})\b", candidate)
                if candidate_match is not None:
                    return candidate_match.group(1)

    for index, line in enumerate(normalized_lines):
        if "CUSTOMER ALLOY CODE" not in line:
            continue
        for candidate in normalized_lines[index + 1 : min(index + 4, len(normalized_lines))]:
            candidate_match = re.search(r"\b([0-9]{5,})\b", candidate)
            if candidate_match is not None:
                return candidate_match.group(1)
    return None


def _extract_zalco_code_art(lines: list[str]) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    for line in normalized_lines:
        match = re.search(r"\bCO(?:DE|PE)(?:\s+ART)?\s*:?\s*([0-9]{4,})\b", line)
        if match is not None:
            return match.group(1)
    return None


def _extract_arconic_hannover_match_fields(lines: list[str], *, document_type: str) -> dict[str, str]:
    cast_job_number = _extract_arconic_cast_job_number(lines)
    cast_number, job_number = _split_arconic_cast_job(cast_job_number)
    description_raw = _extract_arconic_material_description(lines, document_type=document_type)
    fields = {
        "delivery_note_no": _extract_arconic_delivery_note(lines),
        "sales_order_number": _extract_value_near_anchor(lines, ("sales order number",), pattern=r"\b\d{6,}\b"),
        "customer_po": _extract_value_near_anchor(lines, ("customer purchase order", "customer p/o"), pattern=r"\b[0-9][0-9A-Z/-]{1,}\b"),
        "line_no": _extract_arconic_line_no(lines),
        "customer_item_number": _extract_value_near_anchor(lines, ("customer item number", "customer item no", "customer item"), pattern=r"\bA[0-9A-Z]{5,}\b"),
        "arconic_item_number": _extract_value_near_anchor(lines, ("arconic item number", "item no.", "item number"), pattern=r"\bBG[0-9A-Z]+\b"),
        "cast_job_number": cast_job_number,
        "cast_number": cast_number,
        "job_number": job_number,
        "material_description_raw": description_raw,
        "alloy": _normalize_arconic_alloy_from_text(description_raw or "\n".join(lines)),
        "diameter": _normalize_arconic_diameter_from_text(description_raw or "\n".join(lines)),
    }
    return {key: value for key, value in fields.items() if value}


def _extract_arconic_delivery_note(lines: list[str]) -> str | None:
    for line in lines:
        match = re.search(
            r"\bdelivery\s+note(?:\s+no\.?)?\s*:?\s*(\d{6,})\b",
            _normalize_mojibake_numeric_text(line),
            re.IGNORECASE,
        )
        if match is not None:
            return match.group(1)
    return None


def _extract_arconic_cast_job_number(lines: list[str]) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]

    for index, line in enumerate(normalized_lines):
        if "CAST/JOB NUMBER" in line:
            window = [line, *normalized_lines[index + 1 : min(index + 4, len(normalized_lines))]]
            normalized = _normalize_arconic_cast_job_tokens(window)
            if normalized is not None:
                return normalized

    for line in normalized_lines:
        if "CAST NUMBER" in line or "PACKAGE" in line or "LINE TOTAL" in line:
            normalized = _normalize_arconic_cast_job_tokens([line])
            if normalized is not None:
                return normalized

    for line in normalized_lines:
        normalized = _normalize_arconic_cast_job_tokens([line])
        if normalized is not None and "|" in normalized:
            return normalized
    return None


def _normalize_arconic_cast_job_tokens(lines: list[str]) -> str | None:
    cast_token: str | None = None
    job_token: str | None = None
    for line in lines:
        if cast_token is None:
            cast_match = re.search(r"\b(C\d{9,})\b", line)
            if cast_match is not None:
                cast_token = cast_match.group(1)
        if job_token is None:
            job_match = re.search(r"\b(\d{8})\b", line)
            if job_match is not None:
                job_token = job_match.group(1)
    if cast_token and job_token:
        return f"{cast_token}|{job_token}"
    return cast_token or job_token


def _split_arconic_cast_job(value: str | None) -> tuple[str | None, str | None]:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None, None
    cast_match = re.search(r"\b(C\d{9,})\b", cleaned.upper())
    job_match = re.search(r"\b(\d{8})\b", cleaned)
    return (cast_match.group(1) if cast_match else None, job_match.group(1) if job_match else None)


def _extract_arconic_line_no(lines: list[str]) -> str | None:
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line)
        match = re.search(r"\bline\s+no\.?\s*:?\s*(\d+\.\d+)\b", normalized, re.IGNORECASE)
        if match is not None:
            return match.group(1)
    return _extract_value_near_anchor(lines, ("line no",), pattern=r"\b\d+\.\d+\b")


def _extract_arconic_material_description(lines: list[str], *, document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).strip() for line in lines]
    anchors = (
        ("customer item description", "item description", "die / dimension")
        if document_type == "ddt"
        else ("item description", "customer item no", "item no.")
    )
    snippets: list[str] = []
    for index, line in enumerate(normalized_lines):
        if not any(anchor in line.casefold() for anchor in anchors):
            continue
        for candidate in normalized_lines[index : min(index + 6, len(normalized_lines))]:
            if re.search(r"\b(?:RD|DIA|ROUND|BAR|ROD|6082|6111|7075|T\d|/\s*F|_\s*F)\b", candidate, re.IGNORECASE):
                snippets.append(candidate)
        if snippets:
            break
    if not snippets:
        snippets = [
            line
            for line in normalized_lines
            if re.search(r"\b(?:RD|DIA|ROUND|BAR|ROD|6082|6111|7075|T\d|_\s*F)\b", line, re.IGNORECASE)
        ][:4]
    return " ".join(snippets) if snippets else None


def _normalize_arconic_alloy_from_text(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    text = cleaned.upper().replace("_", " ").replace("/", " ")
    match = re.search(r"\b(2014A?|2618A?|5005A?|6005A?|6061A?|6082A?|6111A?|7075A?)\s*(?:[- ]|\s+)?(T\d+[A-Z0-9]*|F|H\d+)?\b", text)
    if match is None:
        return None
    alloy = match.group(1)
    temper = match.group(2)
    return f"{alloy} {temper}".strip() if temper else alloy


def _normalize_arconic_diameter_from_text(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    text = cleaned.upper()
    patterns = (
        r"\bRD\s*0*([0-9]{1,3}(?:[.,][0-9]+)?)\b",
        r"\bDIA(?:METER)?\s*0*([0-9]{1,3}(?:[.,][0-9]+)?)\b",
        r"\bROUND\s+BAR\s+0*([0-9]{1,3}(?:[.,][0-9]+)?)\b",
        r"\b([0-9]{1,3}(?:[.,][0-9]+)?)\s*MM\b",
    )
    for pattern in patterns:
        match = re.search(pattern, text)
        if match is None:
            continue
        normalized = _normalize_decimal_value(match.group(1))
        try:
            numeric_value = float(normalized)
        except ValueError:
            continue
        if 0 < numeric_value <= 400:
            return str(int(numeric_value)) if numeric_value.is_integer() else normalized
    return None


def _extract_neuman_match_fields(lines: list[str], *, document_type: str) -> dict[str, str]:
    return {
        "delivery_note_no": _extract_neuman_delivery_note(lines),
        "lot_number": _extract_neuman_lot_number(lines, document_type=document_type),
        "customer_material_number": _extract_neuman_customer_material_number(lines, document_type=document_type),
        "customer_order_number": _extract_neuman_customer_order_number(lines),
        "alloy": _extract_neuman_alloy(lines),
        "diameter": _extract_neuman_diameter(lines),
        "weight": _extract_neuman_weight(lines, document_type=document_type),
    }


def _extract_neuman_delivery_note(lines: list[str]) -> str | None:
    for line in lines:
        match = re.search(r"\bdelivery\s+note(?:\s*:)?\s*(\d{6,})\b", _normalize_mojibake_numeric_text(line), re.IGNORECASE)
        if match is not None:
            return match.group(1)
    return None


def _extract_neuman_lot_number(lines: list[str], *, document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    if document_type == "certificato":
        for index, line in enumerate(normalized_lines):
            if "LOT NUMBER" not in line:
                continue
            for candidate in normalized_lines[index : min(index + 4, len(normalized_lines))]:
                match = re.search(r"\bLOT\s+NUMBER\s*:?\s*(\d{5})\b", candidate)
                if match is None:
                    match = re.search(r"\b(\d{5})\b", candidate)
                if match is not None:
                    return match.group(1)
        return None
    lot_candidates: list[str] = []
    for index, line in enumerate(normalized_lines):
        if "LOT" not in line:
            continue
        same_line_match = re.search(r"\bLOT\s*:?\s*(\d{5})\b", line)
        if same_line_match is not None:
            lot_candidates.append(same_line_match.group(1))
        for candidate in normalized_lines[index + 1 : min(index + 3, len(normalized_lines))]:
            candidate_match = re.search(r"\bLOT\s*:?\s*(\d{5})\b", candidate)
            if candidate_match is not None:
                lot_candidates.append(candidate_match.group(1))
    unique_candidates = sorted(set(lot_candidates))
    if len(unique_candidates) == 1:
        return unique_candidates[0]
    return None


def _extract_neuman_customer_material_number(lines: list[str], *, document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    anchors = ("CUSTOMER MATERIAL NUMBER",) if document_type == "certificato" else ("ART-NR", "ARTIKELNR")
    for index, line in enumerate(normalized_lines):
        if not any(anchor in line for anchor in anchors):
            continue
        window = normalized_lines[index : min(index + 3, len(normalized_lines))]
        for candidate in window:
            match = re.search(r"\b(A\d[0-9A-Z]{4,})\b", candidate)
            if match is not None:
                return match.group(1)
    return None


def _extract_neuman_customer_order_number(lines: list[str]) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    for index, line in enumerate(normalized_lines):
        if "CUSTOMER ORDER NUMBER" not in line:
            continue
        match = re.search(r"\bCUSTOMER\s+ORDER\s+NUMBER\s*:?\s*([0-9]{1,6})\b", line)
        if match is not None:
            return match.group(1)
        for candidate in normalized_lines[index : min(index + 4, len(normalized_lines))]:
            inline = re.search(r"\b([0-9]{1,6})\s+OF\s+\d{2}\.\d{2}\.\d{4}\b", candidate)
            if inline is not None:
                return inline.group(1)
    return None


def _extract_neuman_alloy(lines: list[str]) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    for line in normalized_lines:
        match = re.search(r"\b(?:WERKSTOFF|MATERIAL)\s*:?\s*EN\s+AW[-\s]*([0-9]{4}[A-Z]{0,3})\b", line)
        if match is not None:
            return match.group(1)
    return None


def _extract_neuman_diameter(lines: list[str]) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    for line in normalized_lines:
        match = re.search(r"[Ø@]\s*([0-9]+(?:[.,][0-9]+)?)\s*MM\b", line)
        if match is not None:
            return _normalize_decimal_value(match.group(1))
    for line in normalized_lines:
        if "RUNDSTANGEN" not in line:
            continue
        match = re.search(r"RUNDSTANGEN.*?\b([0-9]{2,3}(?:[.,][0-9]+)?)\s*MM\b", line)
        if match is not None:
            return _normalize_decimal_value(match.group(1))
    for line in normalized_lines:
        match = re.search(r"\bDIAMETER\s+([0-9]+(?:[.,][0-9]+)?)\b", line)
        if match is not None:
            return _normalize_decimal_value(match.group(1))
    return None


def _extract_neuman_weight(lines: list[str], *, document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    if document_type == "certificato":
        for index, line in enumerate(normalized_lines):
            if "NET WEIGHT" not in line:
                continue
            same_line = re.search(r"\b([0-9]{1,3}(?:[.,][0-9]{3})+|\d+[.,]\d{3})\b", line)
            if same_line is not None:
                return _normalize_neuman_weight_result(same_line.group(1))
            for candidate in normalized_lines[index + 1 : min(index + 6, len(normalized_lines))]:
                if "TOTAL" in candidate:
                    total_matches = re.findall(r"\b([0-9]{1,3}(?:[.,][0-9]{3})+|\d+[.,]\d{3})\b", candidate)
                    if total_matches:
                        return _normalize_neuman_weight_result(total_matches[-1])
                candidate_matches = re.findall(r"\b([0-9]{1,3}(?:[.,][0-9]{3})+|\d+[.,]\d{3})\b", candidate)
                if candidate_matches:
                    return _normalize_neuman_weight_result(candidate_matches[-1])
        return None

    explicit_lot_weights: dict[str, str] = {}
    hu_weights: dict[str, float] = {}
    section_net_weights: list[str] = []
    for line in normalized_lines:
        if "LOT COUNT" in line or "LINE COUNT" in line or "TOTAL COLLI" in line:
            continue
        generic_weight_match = re.search(r"\bNET\s*:?\s*([0-9]+(?:[.,]\d{3})*(?:[.,]\d+)?)\s*KG\b", line)
        if generic_weight_match is not None:
            normalized_generic_weight = _normalize_neuman_weight_result(generic_weight_match.group(1))
            if normalized_generic_weight is not None:
                section_net_weights.append(normalized_generic_weight)
        lot_match = re.search(r"\bLOT\s*:?\s*(\d{5})\b", line)
        weight_match = generic_weight_match
        if lot_match is None or weight_match is None:
            continue
        lot_token = lot_match.group(1)
        normalized_weight = _normalize_neuman_weight_result(weight_match.group(1))
        if normalized_weight is None:
            continue
        if "HU:" in line:
            parsed = _parse_weight_number(normalized_weight)
            if parsed is not None:
                hu_weights[lot_token] = hu_weights.get(lot_token, 0.0) + parsed
            continue
        explicit_lot_weights[lot_token] = normalized_weight
    if len(explicit_lot_weights) == 1:
        return next(iter(explicit_lot_weights.values()))
    if not explicit_lot_weights and len(hu_weights) == 1:
        return str(int(round(next(iter(hu_weights.values())))))
    unique_lot = _extract_neuman_lot_number(lines, document_type="ddt")
    if unique_lot is not None and section_net_weights:
        try:
            return str(max(int(weight) for weight in section_net_weights))
        except ValueError:
            return None
    return None


def _extract_grupa_kety_match_fields(lines: list[str], *, document_type: str) -> dict[str, str]:
    return {
        "delivery_note_no": _extract_grupa_kety_delivery_note(lines, document_type=document_type),
        "lot_number": _extract_grupa_kety_lot_number(lines, document_type=document_type),
        "order_no": _extract_grupa_kety_order_no(lines),
        "heat": _extract_grupa_kety_heat(lines),
        "customer_part_number": _extract_grupa_kety_customer_part_number(lines),
    }


def _extract_impol_match_fields(lines: list[str], *, document_type: str) -> dict[str, str]:
    return {
        "packing_list_no": _extract_impol_packing_list_number(lines, document_type=document_type),
        "customer_order_no": _extract_impol_customer_order_number(lines, document_type=document_type),
        "supplier_order_no": _extract_impol_supplier_order_number(lines, document_type=document_type),
        "product_code": _extract_impol_product_code(lines, document_type=document_type),
        "charge": _extract_impol_charge(lines, document_type=document_type),
        "diameter": _extract_impol_diameter(lines),
        "net_weight": _extract_impol_net_weight(lines, document_type=document_type),
    }


def _extract_impol_packing_list_number(lines: list[str], *, document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]

    if document_type == "ddt":
        for line in normalized_lines:
            match = re.search(r"\bPACKING\s+LIST(?:[\s_]+)?(\d{1,6})\s*[-/]\s*(\d{1,2})\b", line)
            if match is not None:
                return str(int(match.group(1)))

    for line in normalized_lines:
        match = re.search(r"\bPACKING\s+LIST\s+NO\.?\s*:?\s*(\d{1,6})\b", line)
        if match is not None:
            return str(int(match.group(1)))
    return None


def _extract_impol_customer_order_number(lines: list[str], *, document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]

    if document_type == "certificato":
        return _extract_value_near_anchor(lines, ("customer order no.", "customer order no", "customer order"), pattern=r"\b\d{1,6}\b")

    candidates: set[str] = set()
    for line in normalized_lines:
        if "YOUR ORDER NO" in line:
            for token in re.findall(r"\b\d{1,6}\b", line):
                candidates.add(token)
    if len(candidates) == 1:
        return next(iter(candidates))
    return None


def _extract_impol_supplier_order_number(lines: list[str], *, document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]

    if document_type == "certificato":
        return _extract_value_near_anchor(
            lines,
            ("supplier order no.", "supplier order no", "supplier order"),
            pattern=r"\b\d{3,6}/\d{1,2}\b",
        )

    candidates: set[str] = set()
    for line in normalized_lines:
        if "PRODUCT CODE" in line or "PRODUCT DESCRIPTION" in line or "YOUR ORDER NO" in line:
            continue
        for token in re.findall(r"\b\d{3,6}/\d{1,2}\b", line):
            candidates.add(token)
    if len(candidates) == 1:
        return next(iter(candidates))
    return None


def _extract_impol_product_code(lines: list[str], *, document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]

    if document_type == "certificato":
        return _extract_value_near_anchor(
            lines,
            ("impol product code",),
            pattern=r"\b\d{6}\b",
        )

    candidates: set[str] = set()
    for line in normalized_lines:
        if "PRODUCT CODE" in line:
            continue
        for match in re.findall(r"\b(\d{6})/\d\b", line):
            candidates.add(match)
    if len(candidates) == 1:
        return next(iter(candidates))
    return None


def _extract_impol_charge(lines: list[str], *, document_type: str) -> str | None:
    candidates = _collect_impol_charge_candidates(lines, document_type=document_type)
    if len(candidates) == 1:
        return next(iter(candidates))
    return None


def _collect_impol_charge_candidates(lines: list[str], *, document_type: str) -> set[str]:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    candidates: set[str] = set()

    for line in normalized_lines:
        if "CHEMICAL COMPOSITION" in line or "MECHANICAL PROPERTIES" in line:
            continue

        if document_type == "ddt":
            for match in re.findall(r"\b(\d{6})\s*\(\d+/\d+\)", line):
                candidates.add(match)
            weight_row_match = re.match(
                r"\s*\d+\s+[0-9]{1,3}(?:[.,][0-9]{3})*(?:[.,][0-9]+)?\s+[0-9]{1,3}(?:[.,][0-9]{3})*(?:[.,][0-9]+)?\s+(\d{6})\b",
                line,
            )
            if weight_row_match is not None:
                candidates.add(weight_row_match.group(1))
        else:
            match = re.match(r"\s*(\d{6})(?:\(\d+/\d+\))?\b", line)
            if match is not None:
                candidates.add(match.group(1))

    return candidates


def _extract_impol_diameter(lines: list[str]) -> str | None:
    candidates = _collect_impol_diameter_candidates(lines)
    if len(candidates) == 1:
        return next(iter(candidates))
    return None


def _collect_impol_diameter_candidates(lines: list[str]) -> set[str]:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    candidates: set[str] = set()
    for line in normalized_lines:
        for match in re.findall(r"\bDIA\s*([0-9]+(?:[.,][0-9]+)?)\s*[X×]\s*\d+\s*MM\b", line):
            normalized = _normalize_decimal_value(match)
            if normalized is not None:
                candidates.add(normalized)
    return candidates


def _extract_impol_net_weight(lines: list[str], *, document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]

    if document_type == "certificato":
        for line in normalized_lines:
            match = re.search(r"\bNETTO\s*:?\s*([0-9]+(?:[.,][0-9]+)?)\s*KG\b", line)
            if match is not None:
                return _normalize_weight(match.group(1))
        return None

    diameter_candidates = _collect_impol_diameter_candidates(lines)
    charge_candidates = _collect_impol_charge_candidates(lines, document_type=document_type)
    if len(diameter_candidates) > 1 or len(charge_candidates) > 1:
        return None

    candidates: set[str] = set()
    for line in normalized_lines:
        if "POS. TOTAL" not in line:
            continue
        numbers = re.findall(r"([0-9]{1,3}(?:[.,][0-9]{3})*(?:[.,][0-9]+)?)", line)
        if not numbers:
            continue
        normalized = _normalize_weight(numbers[-1])
        if normalized is not None:
            candidates.add(normalized)
    if len(candidates) == 1:
        return next(iter(candidates))
    return None


def _extract_grupa_kety_delivery_note(lines: list[str], *, document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]

    if document_type == "ddt":
        for line in normalized_lines:
            match = re.search(r"\bDELIVERY\s+NOTE\s*:?\s*(\d{4,})\b", line)
            if match is not None:
                return match.group(1)

    for index, line in enumerate(normalized_lines):
        if "PACKING SLIP" not in line and "LOT" not in line and "DOWOD WYSYLKOWY" not in line:
            continue
        window = [line, *normalized_lines[index + 1 : min(index + 4, len(normalized_lines))]]
        pair = _extract_grupa_kety_packing_slip_lot_pair(window)
        if pair is not None:
            return pair[0]
    return None


def _extract_grupa_kety_lot_number(lines: list[str], document_type: str) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    candidates: set[str] = set()

    if document_type == "ddt":
        for line in normalized_lines:
            for token in re.findall(r"\b100\d{5}(?:/\d{2})?\b", line):
                candidates.add(token.split("/", 1)[0])
    else:
        for index, line in enumerate(normalized_lines):
            if "PACKING SLIP" not in line and "LOT" not in line and "DOWOD WYSYLKOWY" not in line:
                continue
            window = [line, *normalized_lines[index + 1 : min(index + 4, len(normalized_lines))]]
            pair = _extract_grupa_kety_packing_slip_lot_pair(window)
            if pair is not None:
                candidates.add(pair[1])
            for candidate in window:
                for token in re.findall(r"\b100\d{5}(?:/\d{2})?\b", candidate):
                    candidates.add(token.split("/", 1)[0])

    if len(candidates) == 1:
        return next(iter(candidates))
    return None


def _extract_grupa_kety_order_no(lines: list[str]) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    for line in normalized_lines:
        if "PO NUMBER" in line:
            match = re.search(r"\bPO\s+NUMBER\s+([0-9]{1,6})\b", line)
            if match is not None:
                return match.group(1)
        if "ORDER NO" in line and "SALES ORDER" not in line:
            match = re.search(r"\bORDER\s+NO\s+([0-9]{1,6})\b", line)
            if match is not None:
                return match.group(1)
    for index, line in enumerate(normalized_lines):
        if "ORDER NO" not in line and "NR ZAMOWIENIA KLIENTA" not in line:
            continue
        for candidate in normalized_lines[index + 1 : min(index + 3, len(normalized_lines))]:
            match = re.match(r"\s*([0-9]{1,6})\b", candidate)
            if match is not None:
                return match.group(1)
    return None


def _extract_grupa_kety_heat(lines: list[str]) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    candidates: set[str] = set()
    for line in normalized_lines:
        for token in re.findall(r"\b\d{2}[A-Z]-\d{4}\b", line):
            candidates.add(token)
    if len(candidates) == 1:
        return next(iter(candidates))
    return None


def _extract_grupa_kety_customer_part_number(lines: list[str]) -> str | None:
    normalized_lines = [_normalize_mojibake_numeric_text(line).upper() for line in lines]
    for line in normalized_lines:
        if "CUSTOMER PART" in line:
            match = re.search(r"\b(PP[0-9A-Z ./:-]+?)\s+PO\s+NUMBER\b", line)
            if match is not None:
                return re.sub(r"\s+", " ", match.group(1).strip())
        if "NR ZAMOWIENIA KLIENTA" in line or "ORDER NO" in line:
            match = re.search(r"\b(PP[0-9A-Z ./:-]+?)\s+E\d{6,}", line)
            if match is not None:
                return re.sub(r"\s+", " ", match.group(1).strip())
    return None


def _extract_grupa_kety_packing_slip_lot_pair(lines: list[str]) -> tuple[str, str] | None:
    for line in lines:
        match = re.search(r"\b(\d{4,6})\s*/\s*(100\d{5})\b", line)
        if match is not None:
            return match.group(1), match.group(2)
    return None


def _normalize_customer_order_tokens(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None

    normalized_text = cleaned.upper()
    normalized_text = normalized_text.replace("/", "-")
    normalized_text = re.sub(r"(?<=\d)\.(?=\d)", "-", normalized_text)
    normalized_text = re.sub(r"\s+", " ", normalized_text).strip()

    leading_date_match = re.search(r"(20\d{2}-\d{2}-\d{2})\D{0,4}(\d{1,4})\b", normalized_text)
    if leading_date_match is not None:
        return f"{int(leading_date_match.group(2))}-{leading_date_match.group(1)}"

    trailing_date_match = re.search(r"\b(\d{1,4})\D{0,4}(20\d{2}-\d{2}-\d{2})", normalized_text)
    if trailing_date_match is not None:
        return f"{int(trailing_date_match.group(1))}-{trailing_date_match.group(2)}"

    tokens = re.findall(r"[A-Z0-9]+", normalized_text)
    if not tokens:
        return None
    if re.search(r"20\d{2}-\d{2}-\d{2}", normalized_text):
        date_match = re.search(r"20\d{2}-\d{2}-\d{2}", normalized_text)
        date_value = date_match.group(0) if date_match else None
        other_tokens = [
            token
            for token in tokens
            if token not in {"VS", "ODV", "RIF", "ORDINE", "CLIENTE", "CUSTOMER", "ORDER", "NO", "N"}
            and token not in set(re.findall(r"\d+", date_value or ""))
        ]
        if date_value:
            prefix = next((token for token in other_tokens if re.fullmatch(r"\d{1,4}", token)), "".join(other_tokens))
            if prefix:
                return f"{int(prefix)}-{date_value}"
            return None
    if len(tokens) >= 4 and re.fullmatch(r"20\d{2}", tokens[1]):
        date_value = f"{tokens[1]}-{tokens[2]}-{tokens[3]}"
        prefix = next((token for token in tokens if re.fullmatch(r"\d{1,4}", token)), tokens[0])
        return f"{int(prefix)}-{date_value}"
    return "".join(tokens)


def _is_normalized_customer_order(value: str | None) -> bool:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return False
    return re.fullmatch(r"\d{1,4}-20\d{2}-\d{2}-\d{2}", cleaned) is not None


def _extract_metalba_ddt_reference_values(lines: list[str]) -> tuple[str | None, str | None]:
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line.upper())
        if "DDT" not in normalized:
            continue
        tokens = re.findall(r"\d{2}/\d{2,5}", normalized)
        if len(tokens) >= 2:
            return tokens[0], tokens[1]
    return None, None


def _extract_metalba_certificate_reference_values(lines: list[str]) -> tuple[str | None, str | None]:
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line.upper())
        if "BARRA TONDA" not in normalized and "ESTRUSO" not in normalized:
            continue
        matches = re.findall(r"\d{2}/\d{4}(?:/\d+)?|\d{2}/\d{2}", normalized)
        if len(matches) >= 2:
            commessa = next((value for value in matches if value.count("/") >= 2 or re.fullmatch(r"\d{2}/\d{4}", value)), None)
            ordine_cliente = next((value for value in matches if re.fullmatch(r"\d{2}/\d{2}", value)), None)
            if ordine_cliente or commessa:
                return ordine_cliente, commessa
    return None, None


def _extract_metalba_match_fields(lines: list[str], document_type: str) -> dict[str, str]:
    if document_type == "ddt":
        values = _extract_metalba_ddt_reference_values(lines)
        payload = {
            "vs_rif": values[0] or "",
            "rif_ord_root": _normalize_commessa_root(values[1]) or "",
        }
        return {key: value for key, value in payload.items() if value}

    ordine_cliente, commessa = _extract_metalba_certificate_reference_values(lines)
    product_description_raw = _extract_metalba_certificate_product_description(lines)
    diameter = _extract_metalba_certificate_diameter(lines)
    net_weight = _extract_metalba_certificate_net_weight(lines)
    alloy = _normalize_metalba_certificate_alloy(product_description_raw)
    payload = {
        "ordine_cliente": ordine_cliente or "",
        "commessa_root": _normalize_commessa_root(commessa) or "",
        "product_description_raw": product_description_raw or "",
        "diameter": diameter or "",
        "net_weight": net_weight or "",
        "alloy": alloy or "",
    }
    return {key: value for key, value in payload.items() if value}


def _extract_metalba_certificate_product_description(lines: list[str]) -> str | None:
    alloy_pattern = re.compile(r"\b[1-9][0-9]{3}[A-Z]?\s+(?:F|T\d+[A-Z0-9/-]*)\b", re.IGNORECASE)
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line).upper()
        if "BARRA TONDA" in normalized and alloy_pattern.search(normalized):
            return line.strip()
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line).upper()
        if "ESTRUSO" in normalized and alloy_pattern.search(normalized):
            return line.strip()
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line).upper()
        if alloy_pattern.search(normalized):
            return line.strip()
    return None


def _normalize_metalba_certificate_alloy(value: str | None) -> str | None:
    cleaned = _string_or_none(value)
    if cleaned is None:
        return None
    normalized = re.sub(r"\s+", " ", cleaned.upper())
    match = re.search(r"\b([1-9][0-9]{3}[A-Z]?)\s+(F|T\d+[A-Z0-9/-]*)\b", normalized)
    if match is None:
        return None
    return f"{match.group(1)} {match.group(2)}"


def _extract_metalba_certificate_diameter(lines: list[str]) -> str | None:
    patterns = (
        r"\bBARRA\s+TONDA\s+DIAM\s*([0-9]+(?:[.,][0-9]+)?)(?:\s*MM)?\b",
        r"\bDIAM\s*([0-9]+(?:[.,][0-9]+)?)(?:\s*MM)?\b",
    )
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line).upper()
        for pattern in patterns:
            match = re.search(pattern, normalized)
            if match is not None:
                return _normalize_decimal_value(match.group(1))
    return None


def _extract_metalba_certificate_net_weight(lines: list[str]) -> str | None:
    weight_pattern = re.compile(r"([0-9]{1,3}(?:[.,][0-9]{3})*(?:[.,][0-9]+)?)")
    for line in lines:
        normalized = _normalize_mojibake_numeric_text(line).upper()
        if "NETTO" not in normalized and "PESO" not in normalized and "WEIGHT" not in normalized and "KG" not in normalized:
            continue
        matches = weight_pattern.findall(normalized)
        if matches:
            return _normalize_weight(matches[-1])
    return None


def _normalize_mojibake_numeric_text(value: str) -> str:
    translation = str.maketrans(
        {
            "ð": "0",
            "ï": "1",
            "î": "2",
            "í": "3",
            "ì": "4",
            "ë": "5",
            "ê": "6",
            "é": "7",
            "è": "8",
            "ç": "9",
            "ò": ".",
            "ô": ",",
            "ó": "-",
        }
    )
    return value.translate(translation)
