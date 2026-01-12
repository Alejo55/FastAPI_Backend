from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel

# OAuth2PasswordBearer: se encarga de autenticacion (usuario y contraseña)
# OAuth2PasswordRequestForm: forma en la que se envía a nuestro backend (API) estos criterios de autenticacion para su validacion
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

router = APIRouter(
    prefix="/basicauth",
    tags=["basicauth"],
    responses={status.HTTP_404_NOT_FOUND: {
        "message": "No encontrado"
    }})

# Instancia de nuestro criterio de autenticacion
# tokenUrl: url que se va a encargar de la autenticacion
oauth2 = OAuth2PasswordBearer(tokenUrl="login")


# Este usuario es el que irá a través de la red, por eso excluimos la contraseña
class User(BaseModel):
    username: str
    full_name: str
    email: str
    disabled: bool


# Este usuario es el que tenemos en la base de datos, hereda de User y además incluye la contraseña
class UserDB(User):
    password: str


# Simulamos una base de datos (no relacional)
# Con usuarioDB como clave y un diccionario con los datos del usuario como valor
users_db = {
    "mouredev": {
        "username": "mouredev",
        "full_name": "Brais Moure",
        "email": "braismoure@mouredev.com",
        "disabled": False,
        "password": "123456"
    },
    "mouredev2": {
        "username": "mouredev2",
        "full_name": "Brais Moure 2",
        "email": "braismoure2@mouredev.com",
        "disabled": True,
        "password": "654321"
    }
}


def search_user_db(username: str):
    if username in users_db:
        # **kwargs permite pasar argumentos de longitud variable asociados con un nombre o key a una función.
        return UserDB(**users_db[username])


def search_user(username: str):
    if username in users_db:
        return User(**users_db[username])


# No estará expuesta en el API, va a ser un criterio de dependencia, por eso no tiene decorador @router.
# Pero sí será asincrona porque debe ser compatible con las operaciones que la llamen.
# Esta operación a su vez depende de oauth2 (sistema de autenticacion, donde tendremos el token)
async def current_user(token: str = Depends(oauth2)):
    user = search_user(token)
    if not user:
        # Los headers HTTP son metadatos que acompañan a una request o una response.
        # Son información extra que le dice al cliente o al servidor cómo interpretar lo que se está enviando.
        # WWW-Authenticate es un header estándar HTTP que significa:
        # “Para acceder a este recurso necesitás autenticarte de esta manera”
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED,
                            detail="Credenciales de autenticación inválidas",
                            headers={"WWW-Authenticate": "Bearer"})

    if user.disabled:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="Usuario inactivo")
    return user


# Post para enviar usuario y contraseña
@router.post("/login")
# Depends() nos dice que esta operacion (OAuth2PasswordRequestForm) va a recibir datos pero no va a depender de nadie
async def login(form: OAuth2PasswordRequestForm = Depends()):
    user_db = users_db.get(form.username)
    if not user_db:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="El usuario no es correcto")

    user = search_user_db(form.username)
    if not form.password == user.password:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST,
                            detail="La contraseña no es correcta")

    # Se devuelve un token, siguiendo ciertos estandares (relativo a BEARER en este caso)
    # Asi se evita tener que pasar usuario y contraseña en cada peticion
    # En este caso devolvemos el username como token (no es seguro, solo para pruebas, se suele pasar algo encriptado)
    return {"access_token": user.username, "token_type": "bearer"}


@router.get("/users/me")
# Esta operación sí depende de current_user
async def me(user: User = Depends(current_user)):
    return user
