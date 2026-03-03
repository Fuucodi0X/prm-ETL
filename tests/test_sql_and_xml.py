from pathlib import Path

from prm_etl.core.models import (
    ExtractConfig,
    JobConfig,
    OutputConfig,
    QueryConfig,
    RetryConfig,
    ScheduleConfig,
    WatermarkConfig,
    XmlConfig,
)
from prm_etl.db.query import build_job_sql
from prm_etl.services.xml_service import build_xml, validate_xml


def test_build_job_sql_includes_watermark(tmp_path: Path):
    sql_file = tmp_path / "query.sql"
    sql_file.write_text("SELECT * FROM t WHERE {watermark_column} > '{watermark_value}'", encoding="utf-8")

    job = JobConfig(
        id="job1",
        source="mysql",
        schedule=ScheduleConfig(cron="0 1 * * *"),
        extract=ExtractConfig(watermark=WatermarkConfig(column="updated_at", initial_value="1970-01-01")),
        query=QueryConfig(sql_file=str(sql_file), params={}),
        xml=XmlConfig(root_element="Root", xsd_path="xsd"),
        output=OutputConfig(directory="/tmp"),
        retry=RetryConfig(),
    )

    sql = build_job_sql(job, "2026-03-01")
    assert "updated_at" in sql
    assert "2026-03-01" in sql


def test_xml_build_and_validate(tmp_path: Path):
    xsd = tmp_path / "feed.xsd"
    xsd.write_text(
        """<?xml version=\"1.0\" encoding=\"UTF-8\"?>
<xs:schema xmlns:xs=\"http://www.w3.org/2001/XMLSchema\" elementFormDefault=\"qualified\"> 
  <xs:element name=\"Root\"> 
    <xs:complexType>
      <xs:sequence>
        <xs:element name=\"Record\" minOccurs=\"0\" maxOccurs=\"unbounded\"> 
          <xs:complexType>
            <xs:sequence>
              <xs:any minOccurs=\"0\" maxOccurs=\"unbounded\" processContents=\"lax\"/>
            </xs:sequence>
          </xs:complexType>
        </xs:element>
      </xs:sequence>
    </xs:complexType>
  </xs:element>
</xs:schema>""",
        encoding="utf-8",
    )

    payload = build_xml("Root", "Record", [{"id": 1, "name": "A"}])
    validate_xml(payload, str(xsd))
