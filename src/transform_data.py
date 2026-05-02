import pandas as pd
from pathlib import Path
import json
import logging

logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Ruta al archivo JSON con los datos del clima
path_name = Path(__file__).parent.parent / "data/weather_data.json"

# Lista de columnas a eliminar del DataFrame que no aportar valor al análisis
columns_names_to_drop = ['weather', 'weather_icon', 'sys.type']

# Diccionario para renombrar columnas del DataFrame para mayor claridad (snake_case)
columns_names_to_rename = {
  "base": "base",
  "visibility": "visibility",
  "dt": "datetime",
  "timezone": "timezone",
  "id": "city_id",
  "name": "city_name",
  "cod": "code",
  "coord.lon": "longitude",
  "coord.lat": "latitude",
  "main.temp": "temperature",
  "main.feels_like": "feels_like",
  "main.temp_min": "temp_min",
  "main.temp_max": "temp_max",
  "main.pressure": "pressure",
  "main.humidity": "humidity",
  "main.sea_level": "sea_level",
  "main.grnd_level": "grnd_level",
  "wind.speed": "wind_speed",
  "wind.deg": "wind_degree",
  "wind.gust": "wind_gust",
  "clouds.all": "cloudiness",
  "sys.type": "sys_type",
  "sys.id": "sys_id",
  "sys.country": "country",
  "sys.sunrise": "sunrise",
  "sys.sunset": "sunset",
  # weather_id, weather_main, weather_description
}

# Lista de columnas de tipo datetime a normalizar en el DataFrame
columns_to_normalize_datetime = ['datetime', 'sunrise', 'sunset']

# Funcion para crear un DataFrame a partir del archivo JSON
def create_dataframe(path_name: str) -> pd.DataFrame:
  path = Path(path_name)
  
  if not path.exists():
    raise FileNotFoundError(f"File {path} not found")
  
  logging.info(f"Loading data from {path}")
  
  with open(path) as f:
    data = json.load(f)
    
  df = pd.json_normalize(data)
  
  logging.info("Data loaded into DataFrame")
  return df

# Funcion para normalizar las columnas del DataFrame
def normalize_weather_columns(df: pd.DataFrame) -> pd.DataFrame:
  df_weather = pd.json_normalize(df['weather'].apply(lambda x: x[0]))
  
  # Renombrar columnas para mayor claridad
  df_weather = df_weather.rename(columns={
    'id': 'weather_id',
    'main': 'weather_main',
    'description': 'weather_description',
    'icon': 'weather_icon'
  })
  
  df = pd.concat([df, df_weather], axis=1)
  logging.info("Weather columns normalized")
  return df
  
# Funcion para eliminar columnas innecesarias del DataFrame
def drop_columns(df: pd.DataFrame, columns_names: list[str]) -> pd.DataFrame:
  logging.info(f"Dropping columns: {columns_names}")
  df = df.drop(columns=columns_names)
  logging.info(f"Columns dropped - {len(df.columns)} columns remaining")
  return df

# Funcion para renombrar columnas del DataFrame
def rename_columns(df: pd.DataFrame, columns_names: dict[str, str]) -> pd.DataFrame:
  logging.info(f"Renaming columns: {columns_names}")
  df = df.rename(columns=columns_names)
  logging.info("Columns renamed")
  return df

# Funcion para normalizar las columnas de tipo datetime del DataFrame
def normalize_datatime_columns(df: pd.DataFrame, columns_names: list[str]) -> pd.DataFrame:
  logging.info(f"Normalizing datetime columns: {columns_names}")
  for name in columns_names:
    df[name] = pd.to_datetime(df[name], unit='s', utc=True).dt.tz_convert('America/Santiago')
  logging.info("Datetime columns normalized")
  return df

# Funcion principal para ejecutar el proceso de transformación de datos
# Ejecuta el flujo de trabajo en el orden exacto
def data_transformation():
  print("Starting data transformation process...")
  df = create_dataframe(path_name)
  df = normalize_weather_columns(df)
  df = drop_columns(df, columns_names_to_drop)
  df = rename_columns(df, columns_names_to_rename)
  df = normalize_datatime_columns(df, columns_to_normalize_datetime)
  logging.info("Data transformation process completed")
  return df