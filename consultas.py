import os
from getpass import getpass
from pymongo import MongoClient

uri = os.environ.get("MONGO_URI") or getpass("Cadena de conexión de Atlas: ")
db = MongoClient(uri)["mercabox"]

print("=== Q1: Pedidos Completados de cli_152 (solo fecha y estado) ===")
for doc in db.pedidos.find(
    {"cliente_id": "cli_152", "estado": "Completado"},
    {"_id": 0, "fecha": 1, "estado": 1}
):
    print(doc)

print("\n=== Q2: Top 5 productos con más unidades vendidas ===")
for doc in db.pedidos.aggregate([
    {"$unwind": "$items"},
    {"$group": {
        "_id": "$items.producto_id",
        "total_unidades": {"$sum": "$items.cantidad"}
    }},
    {"$sort": {"total_unidades": -1}},
    {"$limit": 5}
]):
    print(doc)

print("\n=== Q3: Total vendido por mes ===")
for doc in db.pedidos.aggregate([
    {"$unwind": "$items"},
    {"$project": {
        "mes": {"$substr": ["$fecha", 0, 7]},
        "subtotal": {
            "$multiply": [
                "$items.cantidad",
                {"$toDouble": "$items.precio_unitario"}
            ]
        }
    }},
    {"$group": {
        "_id": "$mes",
        "total_vendido": {"$sum": "$subtotal"}
    }},
    {"$sort": {"_id": 1}}
]):
    print(doc)

print("\n=== Q4: Cantidad de pedidos por región ($lookup) ===")
for doc in db.pedidos.aggregate([
    {"$lookup": {
        "from": "clientes",
        "localField": "cliente_id",
        "foreignField": "_id",
        "as": "cliente_info"
    }},
    {"$unwind": "$cliente_info"},
    {"$group": {
        "_id": "$cliente_info.region",
        "cantidad_pedidos": {"$sum": 1}
    }},
    {"$sort": {"cantidad_pedidos": -1}}
]):
    print(doc)