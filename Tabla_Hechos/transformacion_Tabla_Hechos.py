import oracledb
from sqlalchemy import create_engine
import pandas as pd
import psycopg2

# --- 1. Conexión a Oracle ---
connection = oracledb.connect(
    user="DEMO_DWH",
    password="12345678",
    dsn="localhost:1521/XEPDB1"
)

# --- 2. Extracción de datos desde Oracle ---
query = """
SELECT 
    EV.FEC_OPER,
    MA.ART_CODI,
    DV.BOD_CODI,
    DV.CAJ_CODI,
    EV.TIP_VENT,
    DV.VAL_UNIT,
    DV.VAL_VENT,
    EV.COD_CLTE
FROM 
    DET_VENT DV
JOIN ENC_VENT EV 
    ON DV.TKT_NMRO = EV.TKT_NMRO
JOIN MAE_ARTI MA 
    ON DV.COD_BARR = MA.ART_CODI
"""
df = pd.read_sql(query, con=connection)

# --- 3. Agrupación ---
df_grouped = df.groupby(
    ['FEC_OPER', 'ART_CODI', 'BOD_CODI', 'TIP_VENT', 'VAL_UNIT', 'ART_COST'],
    as_index=False
).agg({
    'CAN_ARTI': 'sum',
    'VAL_VENT': 'sum'
})

# --- 4. Conexión a PostgreSQL ---
conn_str = "postgresql+psycopg2://postgres:123456789@localhost:5432/DWH"
engine = create_engine(conn_str)
pg_conn = psycopg2.connect("dbname=DWH user=postgres password=123456789 host=localhost port=5432")

# --- 5. Obtener dimensiones necesarias ---
df_tiempo = pd.read_sql("SELECT id_tiempo, fecha FROM dim_tiempo", engine)
df_articulos = pd.read_sql("SELECT id_articulo, codigo FROM dim_articulos", engine)

# --- 6. Conversión de fechas a datetime ---
df_grouped['FEC_OPER'] = pd.to_datetime(df_grouped['FEC_OPER'])
df_tiempo['fecha'] = pd.to_datetime(df_tiempo['fecha'])

# --- 7. Enlaces con dimensiones ---
df_grouped = df_grouped.merge(df_tiempo, left_on='FEC_OPER', right_on='fecha', how='left')
df_grouped = df_grouped.merge(df_articulos, left_on='ART_CODI', right_on='codigo', how='left')

# --- 8. Cálculos de utilidad y costo ---
df_grouped['total_costo'] = df_grouped['CAN_ARTI'] * df_grouped['ART_COST']
df_grouped['total_utilidad'] = df_grouped['VAL_VENT'] - df_grouped['total_costo']

# --- 9. Preparar datos finales para inserción ---
df_final = df_grouped[[ 
    'id_tiempo',
    'id_articulo',
    'BOD_CODI',
    'CAN_ARTI',
    'VAL_VENT',
    'total_utilidad',
    'total_costo',
    'TIP_VENT'
]].rename(columns={
    'BOD_CODI': 'id_bodega',
    'CAN_ARTI': 'cantidad_vendida',
    'VAL_VENT': 'total_vendido',
    'TIP_VENT': 'id_tipo_venta'
})

# --- 10. Inserción en la tabla th_ventas ---
cursor = pg_conn.cursor()

insert_query = """
INSERT INTO th_ventas (
    id_tiempo,
    id_articulo,
    id_bodega,
    cantidad_vendida,
    total_vendido,
    total_utilidad,
    total_costo,
    id_tipo_venta
) VALUES (%s, %s, %s, %s, %s, %s, %s, %s)
"""

cursor.executemany(insert_query, df_final.values.tolist())
pg_conn.commit()

print("✅ Datos insertados correctamente.")
print(df_final.head())
