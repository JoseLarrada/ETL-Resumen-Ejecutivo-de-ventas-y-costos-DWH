import locale
import oracledb
import pandas as pd
import requests

locale.setlocale(locale.LC_TIME, 'Spanish_Spain.1252')

# 1. CONEXIÓN A ORACLE
connection = oracledb.connect(
    user="DEMO_DWH",
    password="12345678",
    dsn="localhost:1521/XEPDB1"
)

# 2. EXTRACCIÓN
query = "SELECT FEC_OPER FROM enc_vent"
df = pd.read_sql(query, con=connection)

# 3. RENOMBRAMIENTO
df = df.rename(columns={'FEC_OPER': 'FECHA'})

# 4. TRANSFORMACIONES BÁSICAS
df['FECHA'] = pd.to_datetime(df['FECHA'])
df['D_TIEMPO'] = range(1, len(df) + 1)
df['AÑO'] = df['FECHA'].dt.year
df['MES'] = df['FECHA'].dt.month
df['DIA'] = df['FECHA'].dt.day
df['MES_EN_TEXTO'] = df['FECHA'].dt.strftime('%B').str.capitalize()
df['DIA_TEXTO'] = df['FECHA'].dt.strftime('%A').str.capitalize()
df['QUINCENA'] = df['DIA'] <= 15

# 5. CONSULTAR FERIADOS DE CADA AÑO DESDE LA API
def obtener_feriados_colombia(año):
    url = f"https://date.nager.at/api/v3/PublicHolidays/{año}/CO"
    response = requests.get(url)
    if response.status_code == 200:
        feriados = response.json()
        return [f['date'] for f in feriados]  # Formato: "YYYY-MM-DD"
    else:
        print(f"Error al obtener feriados del año {año}")
        return []

# Obtener todos los feriados únicos de los años presentes en los datos
años_unicos = df['AÑO'].unique()
feriados_totales = []
for año in años_unicos:
    feriados_totales += obtener_feriados_colombia(año)

# Convertimos a tipo datetime
feriados_totales = pd.to_datetime(feriados_totales)

# 6. Marcar FERIADO en el DataFrame
df['FERIADO'] = df['FECHA'].isin(feriados_totales)

# Eliminar duplicados por la columna 'fecha'
df = df.drop_duplicates(subset=["FECHA"])

# 7. EXPORTAR A CSV
df.to_csv("dimension_tiempo.csv", index=False, encoding="utf-8-sig")

print("✅ Proceso ETL y marcado de feriados completado con éxito.")