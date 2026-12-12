import os
from getpass import getpass
from flask import Flask, jsonify
from pymongo import MongoClient

app = Flask(__name__)
uri = os.environ.get("MONGO_URI") or getpass("Cadena de conexión de Atlas: ")
db = MongoClient(uri)["mercabox_analitica"]

@app.route("/kpis", methods=["GET"])
def get_kpis():
    pedidos = list(db.pedidos_limpios.find({}, {"_id": 0}))
    total_pedidos = len(pedidos)
    completados = [p for p in pedidos if p["estado"] == "Completado"]

    ventas_totales = sum(p["total"] for p in completados)
    ticket_promedio = ventas_totales / len(completados) if completados else 0
    tasa_conversion = (sum(p["completado"] for p in pedidos) / total_pedidos * 100) if total_pedidos else 0
    pedidos_clientes_nuevos = (sum(p["cliente_nuevo"] for p in pedidos) / total_pedidos * 100) if total_pedidos else 0

    return jsonify({
        "ventas_totales": round(ventas_totales, 2),
        "ticket_promedio": round(ticket_promedio, 2),
        "tasa_conversion_pct": round(tasa_conversion, 2),
        "pedidos_clientes_nuevos_pct": round(pedidos_clientes_nuevos, 2)
    })

@app.route("/top-productos", methods=["GET"])
def get_top_productos():
    pipeline = [
        {"$group": {
            "_id": "$producto",
            "categoria": {"$first": "$categoria"},
            "monto_vendido": {"$sum": "$monto"},
            "unidades_vendidas": {"$sum": "$cantidad"}
        }},
        {"$sort": {"monto_vendido": -1}},
        {"$limit": 5},
        {"$project": {
            "_id": 0,
            "producto": "$_id",
            "categoria": 1,
            "monto_vendido": 1,
            "unidades_vendidas": 1
        }}
    ]
    resultados = list(db.detalle_ventas.aggregate(pipeline))
    return jsonify(resultados)

if __name__ == "__main__":
    app.run(debug=True, port=5000)