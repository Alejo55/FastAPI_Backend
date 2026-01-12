from fastapi import APIRouter, HTTPException, status

# Importamos la entidad User
from db.models.user import User

# Importamos el esquema para transformar los datos de la DB
from db.schemas.user import user_schema, users_schema

# Para trabajar con db, debemos importar el cliente
from db.client import db_client

# Importamos ObjectId para buscar por id
from bson import ObjectId

router = APIRouter(
    prefix="/usersdb",
    tags=["usersdb"],
    responses={status.HTTP_404_NOT_FOUND: {
        "message": "Not found"
    }})


@router.get("/", response_model=list[User])
async def users():
    return users_schema(db_client.users.find())


# Path
@router.get("/{id}")
async def user(id: str):
    return search_user("_id", ObjectId(id))


# Query
@router.get("/")
async def user(id: str):
    return search_user("_id", ObjectId(id))


@router.post("/", response_model=User, status_code=status.HTTP_201_CREATED)
async def user(user: User):
    if type(search_user("email", user.email)) == User:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND,
                            detail="User already exists")

    # user_dict convierte el Pydantic Model a un diccionario para poder insertarlo en MongoDB (que trabaja con JSON)
    user_dict = dict(user)

    # Para evitar que inserte el campo 'id' con valor None, lo eliminamos del diccionario
    del user_dict["id"]

    # 'users' es mi esquema dentro de 'local' (se crea automáticamente al insertar el primer documento)
    # Una vez insertado, recuperamos el id generado por MongoDB para verificar que esté en DB y devolver el usuario completo
    id = db_client.users.insert_one(user_dict).inserted_id

    # Nombre de campo de clave unica que crea MongoDB es '_id'
    # Aplicamos el esquema para transformar el resultado de la DB al formato esperado por nuestro modelo User
    new_user = user_schema(db_client.users.find_one({"_id": ObjectId(id)}))

    # Le pasamos a User todos los campos del diccionario new_user como si fueran argumentos nombrados
    return User(**new_user)


@router.put("/", response_model=User)
async def user(user: User):
    user_dict = dict(user)
    # Eliminamos el id del diccionario para no intentar actualizarlo en la DB, no debe cambiar
    del user_dict["id"]

    try:
        # replace actualiza completo, update solo los campos que le pasemos
        db_client.users.find_one_and_replace({"_id": ObjectId(user.id)},
                                             user_dict)
    except:
        return {"error": "User not updated"}

    return search_user("_id", ObjectId(user.id))


@router.delete("/{id}", status_code=status.HTTP_204_NO_CONTENT)
async def user(id: str):
    found = db_client.users.find_one_and_delete({"_id": ObjectId(id)})

    if not found:
        return {"error": "User not deleted"}


# argumento key no especificamos su tipo porque puede ser str u ObjectId
def search_user(field: str, key):
    try:
        user = db_client.users.find_one({field: key})
        return User(**user_schema(user))
    except:
        return {"error": "User not found"}
