#loading datasets on postgres

import psycopg2
from psycopg2 import sql
from dotenv import load_dotenv
import os

load_dotenv()

def get_connection():

    try:
        conn = psycopg2.connect(
            host=os.getenv("POSTGRESHOST"),
            port=os.getenv("POSTGRESPORT"),
            database=os.getenv("POSTGRESDATABASE"),
            user=os.getenv("POSTGRESUSER"),
            password=os.getenv("POSTGRESPASS")
            )
        cur = conn.cursor()
        cur.execute("SELECT version();")
        version = cur.fetchone()
        print(f"Conexão ok")
        print(f"Versão : {version}")
        cur.close
        return conn
    
    except psycopg2.Error as e:
        print(f"Erro: {e}")
        return None
    
if __name__ == "__main__":
    get_connection()
