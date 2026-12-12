import os
from getpass import getpass
from pymongo import MongoClient

uri = os.environ.get("MONGO_URI") or getpass("Cadena de conexión de Atlas: ")
db = MongoClient(uri)["mercabox"]

# 1. CREATE: Crear un cliente nuevo de prueba
nuevo_cliente = {
    "_id": "cli_999",
    "nombre": "Andrea Valdés",
    "email": "andrea.valdes@correo-ejemplo.com",
    "region": "Metropolitana",
    "fecha_registro": "2025-06-30T10:00:00"
}
db.clientes.insert_one(nuevo_cliente)
print("1. CREATE - Cliente insertado:", nuevo_cliente["_id"])

# 2. READ: Leer el cliente recién creado
cliente_leido = db.clientes.find_one({"_id": "cli_999"})
print("2. READ - Cliente encontrado:", cliente_leido)

# 3. UPDATE: Actualizar el precio de un producto (prod_1)
prod_antes = db.productos.find_one({"_id": "prod_1"})
print("3. UPDATE - Producto antes:", prod_antes)
db.productos.update_one({"_id": "prod_1"}, {"$set": {"precio": 45000}})
prod_despues = db.productos.find_one({"_id": "prod_1"})
print("   UPDATE - Producto después:", prod_despues)

# 4. DELETE: Eliminar el cliente de prueba
resultado_del = db.clientes.delete_one({"_id": "cli_999"})
print("4. DELETE - Documentos eliminados:", resultado_del.deleted_count)