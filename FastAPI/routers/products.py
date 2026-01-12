from fastapi import APIRouter

# Definimos un prefijo para todas las rutas de este router
# No es necesario repetirlo en cada endpoint
# Tambien definimos etiquetas (tags) para agrupar en la documentación automática
# Y respuestas personalizadas (responses) para ciertos códigos HTTP
router = APIRouter(prefix="/products",
                   tags=["products"],
                   responses={404: {
                       "message": "Not found"
                   }})

products_list = [
    "Product 1", "Product 2", "Product 3", "Product 4", "Product 5"
]


@router.get("/")  # Endpoint: /products/
async def products():
    return products_list


@router.get("/{id}")  # Endpoint: /products/{id}
async def product(id: int):
    return products_list[id - 1]  # Restamos 1 porque los índices empiezan en 0
