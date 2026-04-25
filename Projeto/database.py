# database.py
"""
Módulo de conexão com bancos de dados.

Gerencia conexões com:
- PostgreSQL: Dados estruturados (coletas, rotas, usuários, etc)
- InfluxDB: Série temporal (telemetria de GPS e peso)
"""
import os
import psycopg2
from dotenv import load_dotenv
from influxdb_client import InfluxDBClient
from influxdb_client.client.write_api import SYNCHRONOUS

load_dotenv()

def get_pg_connection():
    """
    Retorna uma conexão ativa com o PostgreSQL.
    
    Lê credenciais de variáveis de ambiente.
    
    Returns:
        psycopg2.connection: Conexão com PostgreSQL
    """
    return psycopg2.connect(
        host=os.environ.get("PG_HOST", "localhost"),
        port=int(os.environ.get("PG_PORT", "5432")),
        dbname=os.environ.get("PG_NAME", "fiscalizacao_rsu"),
        user=os.environ.get("PG_USER", "postgres"),
        password=os.environ.get("PG_PASSWORD", ""),
    )

def get_influx_client():
    """
    Retorna o cliente InfluxDB e a API de escrita.
    
    Lê credenciais de variáveis de ambiente.
    
    Returns:
        tuple: (InfluxDBClient, WriteApi)
    """
    client = InfluxDBClient(
        url=os.environ.get("INFLUX_URL"),
        token=os.environ.get("INFLUX_TOKEN"),
        org=os.environ.get("INFLUX_ORG"),
    )
    write_api = client.write_api(write_options=SYNCHRONOUS)
    return client, write_api