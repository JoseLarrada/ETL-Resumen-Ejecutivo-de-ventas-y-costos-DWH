import oracledb
import pandas as pd
from sqlalchemy import create_engine

#Conexion
connection = oracledb.connect(
    user="DEMO_DWH",
    password="12345678",
    dsn="localhost:1521/XEPDB1"
)

#Extraccion
query = "SELECT TIP_CODI, TIP_DESC FROM TIP_VENT"
df = pd.read_sql(query, con=connection)

#Renombramiento de columnas
df.columns = [col.strip().lower() for col in df.columns]
df = df.rename(columns={
    "tip_codi": "codigo_tipo",
    "tip_desc": "descripcion"
})

#Exportacion a CSV
df.to_csv("Dimension_Tipo_Ventas/dimension_tipo_ventas.csv", index=False, encoding="utf-8-sig")

#Exportacion a la base de datos
engine = create_engine("postgresql+psycopg2://postgres:123456789@localhost:5432/DWH")
#Enviar a la tabla
df.to_sql("dim_tipo_ventas", engine, if_exists="append", index=False)

print("Datos cargados a PostgreSQL correctamente.")

print(df)