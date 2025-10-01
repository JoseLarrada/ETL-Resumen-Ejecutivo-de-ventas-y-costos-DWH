import pandas as pd

df = pd.read_csv("Tabla_Hechos/tblaHechos21.csv")
print("Cantidad de registros en el CSV procesado:", len(df))

df2 = pd.read_csv("Tabla_Hechos/tblaHechos.csv")
print("Cantidad de registros en el CSV original:", len(df2))