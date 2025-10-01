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
query = "SELECT ma.ART_CODI, ma.ART_DESC,ma.tip_arti ,mg.gru_desc FROM mae_arti ma JOIN mae_grup mg ON ma.gru_codi = mg.gru_codi"
df = pd.read_sql(query, con=connection)

#Renombramiento de columnas
df.columns = [col.strip().lower() for col in df.columns]
df = df.rename(columns={
    "art_codi": "codigo",
    "art_desc": "descripcion",
    "tip_arti": "tipo_articulo",
    "gru_desc": "categoria"
})

#Transformaciones
def transformarTipoArticulo(tipo):
    if(tipo == None):
        return "No Aplica"
    elif(tipo == "L"):
        return "Linea"
    elif(tipo == "M"):
        return "Moda"
    elif(tipo == "C"):
        return "Concesion"
    else:
        return "desconocido"

df["tipo_articulo"] = df["tipo_articulo"].apply(transformarTipoArticulo)

#Exportacion a CSV
df.to_csv("Dimension_Articulo/dimension_tiempo.csv", index=False, encoding="utf-8-sig")

#Exportacion a la base de datos
engine = create_engine("postgresql+psycopg2://postgres:123456789@localhost:5432/DWH")
#Enviar a la tabla
df.to_sql("dim_articulos", engine, if_exists="append", index=False)

print("Datos cargados a PostgreSQL correctamente.")