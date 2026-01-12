from fastapi import APIRouter, HTTPException
from pydantic import BaseModel  # BaseModel otorga la capacidad de crear una entidad

router = APIRouter(prefix="/users",
                   tags=["users"],
                   responses={404: {
                       "message": "Not found"
                   }})


# User hereda de BaseModel para crear una entidad con las propiedades indicadas
class User(BaseModel):
    id: int
    name: str
    surname: str
    url: str
    age: int


users_list = [
    User(id=1,
         name="Brais",
         surname="Moure",
         url="https://mouredev.com",
         age=35),
    User(id=2,
         name="Ana",
         surname="García",
         url="https://anagarcia.com",
         age=28),
    User(id=3,
         name="Luis",
         surname="Pérez",
         url="https://luisperez.com",
         age=42)
]


@router.get("/")  # Endpoint: /users/
async def users():
    return users_list
    # Esto se transformará automáticamente a JSON ya que FastAPI lo hace por nosotros al ver que es BaseModel


# PATH PARAMETER
# Por lo gral, para parametros fijos
# Ejemplo: http://127.0.0.1:8000/users/2
@router.get("/{id}")
async def user(id: int):
    return search_user(id)


# QUERY PARAMETER
# Por lo gral, para parametros opcionales
# Ejemplo: http://127.0.0.1:8000/users/?id=2
# No funcionara ya que no podés tener dos endpoints con la misma ruta y método HTTP (es igual al que retorna todos los usuarios)
@router.get("/")
async def user(id: int):
    return search_user(id)


# Código de respuesta por defecto en la cabecera
# También se puede agregar lo que debe retornar con response_model, favoreciendo la documentación automática
# Todo lo desarrollado en post debería replicarse en el resto, pero dejamos este como ejemplo
@router.post("/", response_model=User, status_code=201)
async def user(user: User):
    if type(search_user(user.id)) == User:
        # Código de error personalizado, se propaga la excepción con raise (no retorn la excepción)
        raise HTTPException(status_code=404, detail="User already exists")

    users_list.append(user)
    return user


@router.put("/")
async def user(user: User):
    found = False
    # enumerate para obtener el índice y el usuario guardado
    for index, saved_user in enumerate(users_list):
        if saved_user.id == user.id:
            users_list[index] = user
            found = True

    if not found:
        return {"error": "User not updated"}

    return user


@router.delete("/{id}")
async def user(id: int):
    found = False
    for index, saved_user in enumerate(users_list):
        if saved_user.id == id:
            del users_list[index]
            found = True
            return {"message": "User deleted"}

    if not found:
        return {"error": "User not deleted"}


def search_user(id: int):
    users = filter(lambda user: user.id == id, users_list)
    try:
        return list(users)[0]
    except:
        return {"error": "User not found"}
