from fastapi import FastAPI
from routers import products, users, basic_auth_users, jwt_auth_users, users_db  # Importamos los routers que hemos creado
from fastapi.staticfiles import StaticFiles  # Para servir archivos estáticos

# Contexto de la aplicacion FastAPI
app = FastAPI()

# Routers
# Un router en FastAPI es una forma de agrupar endpoints relacionados
# Los endpoints son las URLs específicas donde tu API puede recibir solicitudes
# Dentro de nuestra API principal, podemos tener varios routers
# Evitamos correr un servidor por cada router, y los unimos todos en la app principal
app.include_router(products.router)
app.include_router(users.router)
app.include_router(basic_auth_users.router)
app.include_router(jwt_auth_users.router)
app.include_router(users_db.router)

# Archivos estáticos (imagenes, pdfs, etc.)
# GRAL: Todo lo que esté dentro de la carpeta static/ en el proyecto puede ser accedido desde el navegador.
# ARG1: ruta pública desde la cual se accederá a los archivos.
# ARG2: StaticFiles lee archivos del sistema de archivos (en este caso, de la carpeta "static" del proyecto)
#       y los devuelve por HTTP. No lo maneja FastAPI con endpoints.
# ARG3: nombre interno del mount (usado en url_for y templates).
app.mount("/static", StaticFiles(directory="static"), name="static")


# Protocolo estándar de comunicación es HTTP
# Get forma parte de las operaciones HTTP: obtener lo que indicamos en la ruta (soportador por todos los exploradores web)
# En este caso es la raiz "/" de la IP donde estamos levantando nuestra API
# Siempre que llamamos a un servidor, la operacion que se ejecuta debe ser asincrona
# Para que funcione y haga lo que tenga que hacer cuando pueda, sin bloquear el servidor
@app.get("/")
async def root():
    return "Hola FastAPI!"


# JSON es el estándar absoluto para el intercambio de datos en APIs
# Por defecto FastAPI devuelve todo en JSON
@app.get("/url")
async def url():
    return {"url": "https://mouredev.com/python"}


# En la terminal: uvicorn main:app --reload
# uvicorn es el servidor, main es el nombre del fichero raiz (main.py), app es la instancia de fastapi
# --reload para recargar el contexto del servidor cada vez que cambiemos algo en el fichero
# Uvicorn running on http://127.0.0.1:8000 (localhost)

# Documentación automática de la API en /docs (proveida por Swagger UI) o /redoc (proveida por ReDoc)
