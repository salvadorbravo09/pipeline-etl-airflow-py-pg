from datetime import date, timedelta, datetime
from airflow.decorators import dag, task
from pathlib import Path
import sys
import os

sys.path.insert(0, '/opt/airflow/src')

from extract_data import extract_weather_data
from load_data import load_weather_data
from transform_data import data_transformation
from dotenv import load_dotenv

# Cargar variables de entorno desde el archivo .env
env_path = Path(__file__).parent.parent / 'config' / '.env'
load_dotenv(env_path)

API_KEY = os.getenv('WEATHER_API_KEY')
url = f"http://api.openweathermap.org/data/2.5/weather?q=Santiago&units=metric&appid={API_KEY}"

@dag(
  dag_id='youtube_weather_pipeline',
  default_args={
    'owner': 'airflow',
    'depends_on_past': False,
    'retries': 2, # Número de reintentos en caso de fallo
    'retry_delay': timedelta(minutes=5) # Tiempo de espera entre reintentos
  },
  description='A simple DAG to extract, transform and load weather data',
  schedule='0 */1 * * *', # Ejecutar cada hora
  start_date=datetime(2026, 5, 2),
  catchup=False, # Evita que Airflow ejecute todas las ejecuciones pasadas al iniciar el DAG, solo ejecutará a partir de la fecha de inicio
  tags=['weather', 'etl', 'airflow']
)

# Definición de la función principal del DAG que contiene las tareas de extracción, transformación y carga
def weather_pipeline():
  @task()
  # Llama a la funcion de extraccion de datos para obtener los datos del clima desde la API
  def extract():
     extract_weather_data(url)
    
  @task()
  def transform():
    # Llama a la funcion de transformacion de datos la cual devuelve un DataFrame de pandas
    df = data_transformation()
    
    # Guarda temporalmente el DataFrame transformado en un archivo Parquet para que pueda ser leído por la tarea de carga
    df.to_parquet('/opt/airflow/data/temp_data.parquet', index=False)
    
  @task()
  # Lee el archivo Parquet creado en el paso anterior
  def load():
    import pandas as pd
    df = pd.read_parquet('/opt/airflow/data/temp_data.parquet')
    load_weather_data(df, 'sp_weather')
   
  # Define el orden de ejecucion de las tareas: 
  # transform() no se ejecuta hasta que extract() haya terminado y load() no iniciara hasta que transform() haya terminado
  extract() >> transform() >> load()
  
# Ejecuta el DAG
weather_pipeline()