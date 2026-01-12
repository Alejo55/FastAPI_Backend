# Cliente que nos va a permitir conectarnos a la DB

import os
from pymongo import MongoClient

# Crear la instancia del cliente de la DB
# Descomentar el db_client local o remoto correspondiente

# Por defecto (sin parametros) se conecta a localhost
# Y le puedo especificar la base de datos a usar
# ('local' en este caso, ya que ingresamos mongodb://localhost cuando iniciamos la conexión con MongoDB)
# db_client = MongoClient().local

# Base de datos remota
# Nombrar la base de datos como me parezca
required_vars = [
    "MONGO_USER",
    "MONGO_PASSWORD",
    "MONGO_HOST",
    "MONGO_APP_NAME",
    "MONGO_DB_NAME",
]

for var in required_vars:
    if not os.getenv(var):
        raise RuntimeError(f"Variable de entorno faltante: {var}")

MONGO_URI = (
    f"mongodb+srv://{os.getenv('MONGO_USER')}:"
    f"{os.getenv('MONGO_PASSWORD')}@"
    f"{os.getenv('MONGO_HOST')}/"
    f"?appName={os.getenv('MONGO_APP_NAME')}"
)

client = MongoClient(MONGO_URI)
db_client = client[os.getenv("MONGO_DB_NAME")]
