import unittest
from io import BytesIO
from types import SimpleNamespace
from xml.etree import ElementTree
from zipfile import ZipFile

from app.modules.supplier_kpi.service import (
    MAX_EXCEL_COLUMN_WIDTH,
    _format_export_measure,
    _sheet_xml,
    _supplier_detail_rows,
    _write_xlsx,
)


SPREADSHEET_NAMESPACE = {"x": "http://schemas.openxmlformats.org/spreadsheetml/2006/main"}


class SupplierKpiXlsxFormatTest(unittest.TestCase):
    def test_measure_format_keeps_precision_and_preserves_unrecognized_text(self):
        examples = (
            (None, "-"),
            ("   ", "-"),
            ("-", "-"),
            (0, "0"),
            ("0.000", "0,000"),
            ("0,00270", "0,00270"),
            ("<= 0.0010", "<= 0,0010"),
            ("≥ -.005", "≥ -0,005"),
            ("1.25E-3", "1,25E-3"),
            ("0.08 %", "0,08 %"),
            ("1.250,50", "1.250,50"),
            ("1,250.50", "1,250.50"),
            ("0.1.2", "0.1.2"),
            ("N/D (rif. 1.2)", "N/D (rif. 1.2)"),
        )
        for value, expected in examples:
            with self.subTest(value=value):
                result = _format_export_measure(value)
                self.assertEqual(result, expected)
                self.assertEqual(_format_export_measure(result), expected)

    def test_export_preserves_legacy_weight_grouping_but_not_chemistry_decimals(self):
        self.assertEqual(_format_export_measure("6.958", weight=True), "6.958")
        self.assertEqual(_format_export_measure("6.958"), "6,958")
        self.assertEqual(_format_export_measure("0.125", weight=True), "0.125")
        self.assertEqual(_format_export_measure("0.25", weight=True), "0,25")
        self.assertEqual(_format_export_measure("1250.20", weight=True), "1250,20")
        self.assertEqual(_format_export_measure("1.234.567", weight=True), "1.234.567")

    def test_mechanical_properties_have_requested_order_and_values(self):
        supplier = SimpleNamespace(id=1, ragione_sociale="Fornitore Test")
        row = SimpleNamespace(
            id=10,
            fornitore_id=supplier.id,
            supplier=supplier,
            fornitore_raw=None,
            qualita_data_ricezione=None,
            qualita_data_accettazione=None,
            qualita_data_richiesta=None,
            qualita_tipo_controllo=None,
            qualita_valutazione=None,
            qualita_note=None,
            qualita_numero_colli=None,
            lega_base=None,
            lega_designazione=None,
            diametro=None,
            cdq=None,
            colata=None,
            ddt=None,
            peso=None,
            ordine=None,
            values=[
                SimpleNamespace(blocco="proprieta", campo="HB", valore_finale="101", valore_standardizzato=None, valore_grezzo=None),
                SimpleNamespace(blocco="proprieta", campo="Rp0.2", valore_finale="202", valore_standardizzato=None, valore_grezzo=None),
                SimpleNamespace(blocco="proprieta", campo="Rm", valore_finale="303", valore_standardizzato=None, valore_grezzo=None),
                SimpleNamespace(blocco="proprieta", campo="A%", valore_finale="14", valore_standardizzato=None, valore_grezzo=None),
                SimpleNamespace(blocco="proprieta", campo="Rp0.2/Rm", valore_finale="0,67", valore_standardizzato=None, valore_grezzo=None),
                SimpleNamespace(blocco="proprieta", campo="IACS%", valore_finale="45", valore_standardizzato=None, valore_grezzo=None),
            ],
        )

        table = _supplier_detail_rows(
            [row],
            period_label="2026",
            supplier_label=supplier.ragione_sociale,
        )

        self.assertEqual(table[4][-6:], ["HB", "Rp0,2", "Rm", "A", "Rp0,2/Rm", "IACS%"])
        self.assertEqual(table[5][-6:], ["101", "202", "303", "14", "0,67", "45"])

    def test_sheet_xml_sets_custom_widths_for_every_populated_column(self):
        root = ElementTree.fromstring(
            _sheet_xml(
                [
                    ["Codice", "Descrizione"],
                    ["1", "Fornitore con una descrizione abbastanza lunga"],
                ]
            )
        )

        columns = root.findall("x:cols/x:col", SPREADSHEET_NAMESPACE)

        self.assertEqual(len(columns), 2)
        self.assertTrue(all(column.attrib["customWidth"] == "1" for column in columns))
        self.assertGreater(float(columns[1].attrib["width"]), float(columns[0].attrib["width"]))

    def test_long_cells_are_capped_wrapped_and_given_more_row_height(self):
        root = ElementTree.fromstring(
            _sheet_xml(
                [
                    ["Note"],
                    ["Testo molto lungo " * 30],
                ]
            )
        )

        column = root.find("x:cols/x:col", SPREADSHEET_NAMESPACE)
        long_cell = root.find("x:sheetData/x:row[@r='2']/x:c", SPREADSHEET_NAMESPACE)
        long_row = root.find("x:sheetData/x:row[@r='2']", SPREADSHEET_NAMESPACE)

        self.assertIsNotNone(column)
        self.assertEqual(float(column.attrib["width"]), MAX_EXCEL_COLUMN_WIDTH)
        self.assertIsNotNone(long_cell)
        self.assertEqual(long_cell.attrib["s"], "1")
        self.assertIsNotNone(long_row)
        self.assertEqual(long_row.attrib["customHeight"], "1")
        self.assertGreater(float(long_row.attrib["ht"]), 15)

    def test_filter_padding_preserves_cell_values_and_types(self):
        rows = [
            ["Fornitore", "Test"], ["Periodo", "2026"], ["Righe", 2], [],
            ["Tempo controllo giorni", "N° colli", "Fe", "Note", "CDQ", "Data ricezione"],
            ["0", 0, "0,0900", "Una nota molto lunga " * 20, "001.25", "05/09/2026"],
            ["", "", "<0,001", "-", "001.26", "06/09/2026"],
        ]
        original = ElementTree.fromstring(_sheet_xml(rows))
        with ZipFile(BytesIO(_write_xlsx([("Test", rows)], filter_header_rows={"Test": 5}))) as archive:
            filtered = ElementTree.fromstring(archive.read("xl/worksheets/sheet1.xml"))

        def widths(root):
            return [float(c.attrib["width"]) for c in root.findall("x:cols/x:col", SPREADSHEET_NAMESPACE)]

        self.assertGreater(widths(filtered)[0], widths(original)[0])
        self.assertEqual(widths(filtered)[2:5], widths(original)[2:5])
        self.assertEqual(widths(filtered)[3], MAX_EXCEL_COLUMN_WIDTH)
        self.assertEqual(
            ElementTree.tostring(filtered.find("x:sheetData", SPREADSHEET_NAMESPACE)).strip(),
            ElementTree.tostring(original.find("x:sheetData", SPREADSHEET_NAMESPACE)).strip(),
        )


if __name__ == "__main__":
    unittest.main()
