from __future__ import annotations

from contextlib import contextmanager
from typing import Any, Iterator

import mysql.connector
import oracledb

from prm_etl.core.models import SourceCredentials


class DBConnectorFactory:
    def __init__(self, oracle: SourceCredentials | None, mysql: SourceCredentials | None):
        self.oracle = oracle
        self.mysql = mysql

    @contextmanager
    def connect(self, source: str) -> Iterator[Any]:
        if source == "oracle":
            if self.oracle is None:
                raise ValueError("Oracle source config is missing")
            conn = oracledb.connect(
                user=self.oracle.username,
                password=self.oracle.password,
                host=self.oracle.host,
                port=self.oracle.port,
                service_name=self.oracle.service,
            )
        elif source == "mysql":
            if self.mysql is None:
                raise ValueError("MySQL source config is missing")
            conn = mysql.connector.connect(
                host=self.mysql.host,
                port=self.mysql.port,
                user=self.mysql.username,
                password=self.mysql.password,
                database=self.mysql.database,
            )
        else:
            raise ValueError(f"Unsupported source: {source}")

        try:
            yield conn
        finally:
            conn.close()
