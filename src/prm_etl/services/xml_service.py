from __future__ import annotations

from pathlib import Path
from typing import Any

from lxml import etree


class XmlValidationError(RuntimeError):
    pass


def build_xml(root_element: str, row_element: str, rows: list[dict[str, Any]]) -> bytes:
    root = etree.Element(root_element)

    for row in rows:
        record = etree.SubElement(root, row_element)
        for key, value in row.items():
            child = etree.SubElement(record, str(key))
            child.text = "" if value is None else str(value)

    return etree.tostring(root, pretty_print=True, xml_declaration=True, encoding="UTF-8")


def validate_xml(xml_payload: bytes, xsd_path: str) -> None:
    xml_doc = etree.fromstring(xml_payload)
    schema_doc = etree.parse(str(Path(xsd_path)))
    schema = etree.XMLSchema(schema_doc)

    if not schema.validate(xml_doc):
        errors = "; ".join([e.message for e in schema.error_log])
        raise XmlValidationError(f"XML validation failed: {errors}")
