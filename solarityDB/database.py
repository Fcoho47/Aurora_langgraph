#!/usr/bin/env python
# -*- coding: utf-8 -*-
from __future__ import annotations

import warnings
warnings.filterwarnings('ignore', message='pandas only supports SQLAlchemy')


import pymysql, os
from datetime import datetime

DB_NAME = os.environ.get('DATABASE_DATABASE')
DB_USER = os.environ.get('DATABASE_USER')
DB_PASS = os.environ.get('DATABASE_PASSWORD')
DB_HOST = os.environ.get('DATABASE_HOST')
DB_PORT = os.environ.get('DATABASE_PORT', "3306")


class SolarityDB:
    def __init__(self, db_name=DB_NAME):
        self.db_name = db_name
        self.connection = None

    def connect(self):
        # Verificar las variables para conexión a base de datos
        if not all([DB_NAME, DB_USER, DB_HOST, DB_PORT]):
            raise ValueError("Faltan variables de entorno para la conexión a la base de datos: DATABASE_DATABASE, DATABASE_USER, DATABASE_PASSWORD, DATABASE_HOST y DATABASE_PORT")

        try:
            self.connection = pymysql.connect(host=DB_HOST, user=DB_USER, passwd=DB_PASS, db=self.db_name, port=int(DB_PORT), connect_timeout=5)
        except pymysql.MySQLError as e:
            print(f"Error conectando a la base de datos: {e}")
            raise

    def reconnect(self):
        self.close_connection()
        self.connect()

    def close_connection(self):
        if self.connection:
            self.connection.close()
            self.connection = None


    def query_raw(self, sql_query: str):
        if not self.connection:
            self.connect()
        self.connection.ping(reconnect=True)

        try:
            with self.connection.cursor() as cursor:
                cursor.execute(sql_query)
                self.connection.commit()
                return cursor
            
        except pymysql.MySQLError as e:
            print(f"Error ejecutando query: {e}")
            self.connection.rollback()
            raise

    
    def query_to_text(self, sql_query: str, fmt: str = "csv") -> str:
        """
        Ejecuta SELECT y devuelve el resultado como texto.
        fmt: "csv" | "json" | "table" (por defecto "csv")
        """
        if not self.connection:
            self.connect()
        self.connection.ping(reconnect=True)
        try:
            with self.connection.cursor() as cursor:
                cursor.execute(sql_query)
                rows = cursor.fetchall()
                cols = [d[0] for d in cursor.description] if cursor.description else []

            if fmt == "json":
                import json
                return json.dumps([dict(zip(cols, r)) for r in rows], default=str, ensure_ascii=False)

            if fmt == "table":
                lines = ["\t".join(cols)]
                for r in rows:
                    lines.append("\t".join("" if v is None else str(v) for v in r))
                return "\n".join(lines)

            # default csv
            import io, csv
            out = io.StringIO()
            writer = csv.writer(out)
            if cols:
                writer.writerow(cols)
            for r in rows:
                writer.writerow([("" if v is None else v) for v in r])
            return out.getvalue()

        except pymysql.MySQLError as e:
            self.connection.rollback()
            raise

if __name__ == '__main__':
    db_conn = SolarityDB()
    # dummy_query_df = db_conn.query_to_df("SELECT * FROM planta LIMIT 10;")
    # print(dummy_query_df)
    text_result = db_conn.query_to_text("SELECT * FROM planta LIMIT 10;")
    print(text_result)
    db_conn.close_connection()