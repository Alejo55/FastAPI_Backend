# No hay problema en llamarlo igual que el de models, ya que están en carpetas diferentes


# Permite transformar lo que viene de DB a lo que está esperando que tiene nuestro objeto de modelo (User).
def user_schema(user) -> dict:
    return {
        "id": str(
            user["_id"]
        ),  # Convertimos el ObjectId a string (eso es porque devuelve un objeto)
        "username": user["username"],
        "email": user["email"]
    }


# Parecido anterior pero para listas de usuarios
def users_schema(users) -> list:
    return [user_schema(user) for user in users]
