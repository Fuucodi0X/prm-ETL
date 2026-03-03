from pathlib import Path
import re


def test_each_demo_sql_has_at_least_three_joins():
    sql_files = [
        Path("sql/oracle_demographic_a.sql"),
        Path("sql/oracle_demographic_b.sql"),
        Path("sql/mysql_demographic_c.sql"),
    ]

    for sql_file in sql_files:
        content = sql_file.read_text(encoding="utf-8").upper()
        join_count = len(re.findall(r"\bJOIN\b", content))
        assert join_count >= 3, f"{sql_file} has only {join_count} joins"
