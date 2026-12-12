import os
from getpass import getpass
import pandas as pd
from pymongo import MongoClient

uri = os.environ.get("MONGO_URI") or getpass("Cadena de conexión de Atlas: ")
client = MongoClient(uri)
db_origen = client["mercabox"]
db_destino = client["mercabox_analitica"]

# 1. EXTRACCIÓN desde MongoDB
df_clientes = pd.DataFrame(list(db_origen.clientes.find()))
df_productos = pd.DataFrame(list(db_origen.productos.find()))
df_pedidos = pd.DataFrame(list(db_origen.pedidos.find()))

print("=== RESUMEN ANTES DE LA LIMPIEZA ===")
print(f"Pedidos totales originales: {len(df_pedidos)}")
print(f"Regiones distintas en clientes (antes): {df_clientes['region'].nunique()}")

# 2. TRANSFORMACIÓN (Reglas T1 a T6)
# T1: Eliminar pedidos duplicados (mismo cliente_id y misma fecha)
df_pedidos = df_pedidos.drop_duplicates(subset=["cliente_id", "fecha"], keep="first").copy()

# T2: Normalizar la región (quitar espacios y poner formato Título -> 7 regiones)
df_clientes["region"] = df_clientes["region"].str.strip().str.title()

# T4: Convertir fecha de texto a datetime y extraer mes AAAA-MM
df_pedidos["fecha"] = pd.to_datetime(df_pedidos["fecha"])
df_pedidos["mes"] = df_pedidos["fecha"].dt.strftime("%Y-%m")
df_clientes["fecha_registro"] = pd.to_datetime(df_clientes["fecha_registro"])

# Limpiar campaña (poner "Sin campaña" donde venga vacío)
df_pedidos["campana"] = df_pedidos["campana"].fillna("Sin campaña")

# Renombrar _id en cada tabla antes de cruzarlas para evitar conflictos
df_pedidos = df_pedidos.rename(columns={"_id": "pedido_id"})
df_clientes = df_clientes.rename(columns={"_id": "cli_id", "nombre": "cliente_nombre"})
df_productos = df_productos.rename(columns={"_id": "prod_id", "nombre": "producto"})

# T5 (parte 1): Desanidar la lista de items de cada pedido
df_items = df_pedidos[["pedido_id", "cliente_id", "fecha", "mes", "estado", "campana", "items"]].explode("items").reset_index(drop=True)
items_norm = pd.json_normalize(df_items["items"])
df_detalle = pd.concat([df_items.drop(columns=["items"]), items_norm], axis=1)

# T3: Convertir precio_unitario a número y calcular monto por ítem
df_detalle["precio_unitario"] = pd.to_numeric(df_detalle["precio_unitario"], errors="coerce")
df_detalle["cantidad"] = pd.to_numeric(df_detalle["cantidad"], errors="coerce")
df_detalle["monto"] = df_detalle["cantidad"] * df_detalle["precio_unitario"]

# T5 (parte 2): Cruzar con clientes y productos
df_detalle = df_detalle.merge(
    df_clientes[["cli_id", "cliente_nombre", "region", "fecha_registro"]],
    left_on="cliente_id", right_on="cli_id", how="left"
)
df_detalle = df_detalle.merge(
    df_productos[["prod_id", "producto", "categoria"]],
    left_on="producto_id", right_on="prod_id", how="left"
)

# T6: Calcular métricas a nivel de pedido
totales_pedido = df_detalle.groupby("pedido_id")["monto"].sum().reset_index().rename(columns={"monto": "total"})

df_pedidos_limpios = df_pedidos.merge(totales_pedido, on="pedido_id", how="left")
df_pedidos_limpios = df_pedidos_limpios.merge(
    df_clientes[["cli_id", "cliente_nombre", "region", "fecha_registro"]],
    left_on="cliente_id", right_on="cli_id", how="left"
)

df_pedidos_limpios["completado"] = (df_pedidos_limpios["estado"] == "Completado").astype(int)
df_pedidos_limpios["cliente_nuevo"] = (df_pedidos_limpios["fecha_registro"].dt.year == 2025).astype(int)

# Armar colección 1: pedidos_limpios
coleccion_pedidos_limpios = df_pedidos_limpios[[
    "pedido_id", "cliente_id", "cliente_nombre", "region", "fecha", "mes",
    "estado", "campana", "total", "completado", "cliente_nuevo"
]]

# Armar colección 2: detalle_ventas (solo pedidos Completados)
df_detalle_completados = df_detalle[df_detalle["estado"] == "Completado"].copy()
coleccion_detalle_ventas = df_detalle_completados[[
    "pedido_id", "mes", "region", "campana", "producto",
    "categoria", "cantidad", "precio_unitario", "monto"
]]

print("\n=== RESUMEN DESPUÉS DE LA LIMPIEZA ===")
print(f"T1 - Pedidos sin duplicados (pedidos_limpios): {len(coleccion_pedidos_limpios)}")
print(f"T2 - Regiones únicas (después): {df_clientes['region'].nunique()} -> {sorted(df_clientes['region'].unique())}")
print(f"T5 - Ítems vendidos en pedidos completados (detalle_ventas): {len(coleccion_detalle_ventas)}")

# 3. CARGA a MongoDB Atlas (reemplaza colecciones si se vuelve a ejecutar)
db_destino.pedidos_limpios.drop()
db_destino.pedidos_limpios.insert_many(coleccion_pedidos_limpios.to_dict("records"))

db_destino.detalle_ventas.drop()
db_destino.detalle_ventas.insert_many(coleccion_detalle_ventas.to_dict("records"))
print("\n¡Datos limpios guardados con éxito en 'mercabox_analitica'!")