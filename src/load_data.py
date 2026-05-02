from sqlalchemy import create_engine, text
from urllib.parse import quote_plus
import os
from pathlib import Path
import pandas as pd
from dotenv import load_dotenv

import logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Cargar variables de entorno desde el archivo .env
env_path = Path(__file__).parent.parent / "config" / ".env"
load_dotenv(dotenv_path=env_path)

# Configuración de la conexión a la base de datos PostgreSQL utilizando variables de entorno
user = os.getenv('USER')
password = os.getenv('PASSWORD')
database = os.getenv('DATABASE')
host = 'host.docker.internal'

# Función para crear una conexión a la base de datos PostgreSQL utilizando SQLAlchemy
def get_engine():
  return create_engine(
    f"postgresql+psycopg2://{user}:{quote_plus(password)}@{host}:5432/{database}"
  )
  
engine = get_engine()

# Función para cargar un DataFrame en una tabla de la base de datos PostgreSQL
def load_weather_data(df: pd.DataFrame, table_name: str):
  df.to_sql(
    name=table_name,
    con=engine,
    if_exists='append',
    index=False
  )
  
  logging.info(f"Data loaded into table {table_name} successfully")
  
  # Verificar que los datos se hayan cargado correctamente consultando la tabla
  df_check = pd.read_sql(f"SELECT * FROM {table_name}", con=engine)
  logging.info(f"Total records in {table_name}: {len(df_check)}")