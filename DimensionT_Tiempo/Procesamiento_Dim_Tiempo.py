from sqlalchemy import create_engine
import pandas as pd

# Tu DataFrame ya procesado
df = pd.read_csv("DimensionT_Tiempo\dimension_tiempo.csv")

# Conexión a PostgreSQL
engine = create_engine("postgresql+psycopg2://postgres:123456789@localhost:5432/DWH")

df.columns = [col.strip().lower() for col in df.columns]  # limpia espacios y pone en minúscula

df = df.rename(columns={
    "d_tiempo": "id_tiempo",
    "mes_en_texto": "mes_texto",
    "quincena": "quincena",
    "fecha": "fecha",
    "feriado": "feriado",
    "año": "año",
    "mes": "mes",
    "dia": "dia",
    "dia_texto": "dia_texto"
})

# Eliminar duplicados por la columna 'fecha'
df = df.drop_duplicates(subset=["fecha"])
# Cargar a PostgreSQL — reemplaza si ya existe
df.to_sql("dim_tiempo", engine, if_exists="append", index=False)

print("Datos cargados a PostgreSQL correctamente.")
