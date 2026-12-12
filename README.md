# Evaluación Final Transversal (BDY0101) — Caso MercaBox

Solución de datos no relacionales desarrollada con MongoDB Atlas, Python (PyMongo, Pandas, Flask) y Atlas Charts para analizar las ventas del primer semestre de 2025 de MercaBox.

## Archivos del repositorio
- consultas.py: Consultas de negocio sobre mercabox (filtro y proyección, $unwind, $group y $lookup).
- crud.py: Operaciones CRUD completas (crear, leer, actualizar y eliminar).
- etl.py: Extracción, limpieza, normalización y carga hacia mercabox_analitica (pedidos_limpios y detalle_ventas).
- api.py: API REST en Flask con los endpoints GET /kpis y GET /top-productos.
- capturas/: Evidencias de ejecución de scripts, API y dashboard en Atlas Charts.

## Requisitos previos
- Python 3.10 o superior.
- Instalar librerías: pip install pymongo pandas flask dnspython

## Pasos de ejecución
1. Configurar la variable de entorno MONGO_URI con la cadena de conexión de MongoDB Atlas.
2. Ejecutar consultas y CRUD: python consultas.py y python crud.py
3. Ejecutar el proceso ETL: python etl.py
4. Iniciar la API: python api.py y abrir http://127.0.0.1:5000/kpis y http://127.0.0.1:5000/top-productos
