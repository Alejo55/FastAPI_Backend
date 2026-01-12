import os
from fastapi import APIRouter, HTTPException, Depends, status
from pydantic import BaseModel
from fastapi.security import OAuth2PasswordBearer, OAuth2PasswordRequestForm

# jose: Sirve para manejar TOKENS (JWT). Crear (firmar) tokens JWT, verificar tokens JWT. Usado en OAuth2.
# passlib: Sirve para manejar CONTRASEÑAS. Hashear contraseñas, verificar contraseñas hasheadas, etc.
# passlib se usa para validar credenciales en el login.
# python-jose para generar y validar tokens JWT que permiten autenticar las siguientes peticiones sin reenviar la contraseña.
from jose import jwt, JWTError
from passlib.context import CryptContext

from datetime import datetime, timedelta, timezone

# Algoritmo de encriptacion
ALGORITHM = "HS256"

# Semilla para generar los tokens
# python -c "import secrets; print(secrets.token_hex(32))" (en terminal)
SECRET = os.getenv("JWT_SECRET")
if not SECRET:
    raise RuntimeError("JWT_SECRET no está definida")

# Los tokens tienen una duracion (en minutos)
ACCESS_TOKEN_DURATION = os.getenv("ACCESS_TOKEN_DURATION")
if not ACCESS_TOKEN_DURATION:
    raise RuntimeError("ACCESS_TOKEN_DURATION no está definida")

ACCESS_TOKEN_DURATION = int(ACCESS_TOKEN_DURATION)


router = APIRouter(
    prefix="/jwtauth",
    tags=["jwtauth"],
    responses={status.HTTP_404_NOT_FOUND: {"message": "No encontrado"}},
)

oauth2 = OAuth2PasswordBearer(tokenUrl="login")

# Definicion del contexto de encriptacion
# schemes: define algoritmo de encriptacion
# NUEVO: argon2 es un algoritmo más seguro que bcrypt
# python -m pip install "passlib[argon2]"
# Igualmente tener en cuenta que la documentacion oficial sugiere nuevas cosas
crypt = CryptContext(schemes=["argon2"])


class User(BaseModel):
    username: str
    full_name: str
    email: str
    disabled: bool


class UserDB(User):
    password: str


users_db = {
    "mouredev": {
        "username": "mouredev",
        "full_name": "Brais Moure",
        "email": "braismoure@mouredev.com",
        "disabled": False,
        "password": "$argon2i$v=19$m=16,t=2,p=1$ZzlXbVFHQ1pTRnZ4MktXMg$V1qk0xAjPSQqfPnxrwP8mg",
    },
    "mouredev2": {
        "username": "mouredev2",
        "full_name": "Brais Moure 2",
        "email": "braismoure2@mouredev.com",
        "disabled": True,
        "password": "$argon2i$v=19$m=16,t=2,p=1$ZzlXbVFHQ1pTRnZ4MktXMg$MqZvB6YmM11VhTkkM+fhGA",
    },
}


def search_user_db(username: str):
    if username in users_db:
        return UserDB(**users_db[username])


def search_user(username: str):
    if username in users_db:
        return User(**users_db[username])


async def auth_user(token: str = Depends(oauth2)):
    exception = HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Credenciales de autenticación inválidas",
        headers={"WWW-Authenticate": "Bearer"},
    )

    try:
        username = jwt.decode(token, SECRET, algorithms=[ALGORITHM]).get("sub")
        if username is None:
            raise exception
    except JWTError:
        raise exception

    return search_user(username)


async def current_user(user: User = Depends(auth_user)):
    if user.disabled:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="Usuario inactivo"
        )

    return user


@router.post("/login")
async def login(form: OAuth2PasswordRequestForm = Depends()):
    user_db = users_db.get(form.username)
    if not user_db:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST, detail="El usuario no es correcto"
        )

    user = search_user_db(form.username)
    if not crypt.verify(form.password, user.password):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="La contraseña no es correcta",
        )

    # El token expira X minutos luego de ser creado
    expire = datetime.now(timezone.utc) + timedelta(minutes=ACCESS_TOKEN_DURATION)

    access_token = {"sub": user.username, "exp": expire}

    return {
        "access_token": jwt.encode(access_token, SECRET, algorithm=ALGORITHM),
        "token_type": "bearer",
    }


@router.get("/users/me")
async def me(user: User = Depends(current_user)):
    return user
