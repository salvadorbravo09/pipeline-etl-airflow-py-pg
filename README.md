# Weather Pipeline ETL

Pipeline ETL que extrae datos meteorológicos de OpenWeatherMap, los transforma y los guarda en PostgreSQL.

## Herramientas

- **Apache Airflow** - Orquestación de pipeline
- **PostgreSQL** - Base de datos
- **Python** - pandas, requests, SQLAlchemy
- **Docker Compose** - Contenedores

## Diagrama de Arquitectura

```
┌─────────────────┐     ┌─────────────┐     ┌────────────┐     ┌───────────┐
│ OpenWeatherMap  │ ──► │  EXTRACT    │ ──► │  TRANSFORM │ ──► │   LOAD    │
│      API        │     │   (JSON)    │     │  (Parquet)  │     │(PostgreSQL)│
└─────────────────┘     └─────────────┘     └────────────┘     └───────────┘
                                ▲                                       │
                                │                                       │
                    ┌───────────┴───────────┐                          │
                    │  Apache Airflow DAG    │                          │
                    │  (schedule: cada hora) │                         │
                    └───────────────────────┘                         
```

## Flujo de Uso

1. **Acceder a Airflow Web UI:** `http://localhost:8080` (airflow/airflow)

2. **Ejecutar el pipeline:**
   - **Manual:** Click en "Trigger DAG"
   - **Automático:** El DAG se ejecuta cada hora automáticamente

3. **Monitorear:** Ver estado en "Grid View" del DAG

4. **Consultar datos:** Conectarse a PostgreSQL (puerto 5432) y ejecutar:
   ```sql
   SELECT * FROM sp_weather;
   ```

## Pasos de Instalación

1. Iniciar los contenedores:
   ```bash
   docker-compose up -d
   ```

2. Acceder a Airflow Web UI:
   - URL: `http://localhost:8080`
   - Usuario: `airflow`
   - Contraseña: `airflow`

3. Configurar variables de entorno en `config/.env`:
   - `WEATHER_API_KEY` - Clave de OpenWeatherMap
   - `USER` - Usuario de PostgreSQL
   - `PASSWORD` - Contraseña de PostgreSQL
   - `DATABASE` - Nombre de la base de datos

4. El DAG `youtube_weather_pipeline` aparecerá automáticamente en Airflow