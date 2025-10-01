import pandas as pd
import oracledb

#Especificar la conexion a la base de datos
connection = oracledb.connect(
    user="DEMO_DWH",
    password="12345678",
    dsn="localhost:1521/XEPDB1"
)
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
df.to_csv("TablaHechosChucho.csv", index=False, encoding="utf-8-sig")
print(df)