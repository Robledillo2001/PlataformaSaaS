# Importamos las herramientas necesarias
import os
from pathlib import Path

import psycopg
from dotenv import load_dotenv

# Cargamos las variables del archivo .env
RUTA_ENV = Path(__file__).resolve().parent / ".env"
load_dotenv(RUTA_ENV)

# Funcion para conectar a PostgreSQL
def obtener_conexion():

    conexion= psycopg.connect(
        host=os.getenv("DB_HOST"),
        port=os.getenv("DB_PORT"),
        dbname=os.getenv("DB_NAME"),
        user=os.getenv("DB_USER"),
        password=os.getenv("DB_PASSWORD")
    )
    return conexion