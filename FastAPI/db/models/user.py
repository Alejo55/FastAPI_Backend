from pydantic import BaseModel
from typing import Optional


#Entidad Usuario
class User(BaseModel):
    # Antes tenia id: str | None, pero NO significa que el campo sea opcional, sino que es obligatorio, pero puede valer None
    # Puede ser opcional ya que MongoDB lo genera automáticamente, y ademas es un string
    id: Optional[str] = None
    username: str
    email: str
