from pydantic import BaseModel, Field
from typing import Optional


class ClienteBase(BaseModel):
    codigo: str = Field(..., pattern=r"^[A-Z]{3}-\d{2}$", example="CLI-01")
    nombre: str = Field(..., min_length=3, max_length=80, example="María González")
    email: str = Field(
        ...,
        pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$",
        example="maria.gonzalez@correo.com",
    )
    limite_credito: float = Field(ge=0, le=500000, example=25000)
    saldo_actual: float = Field(ge=0, example=1200)
    activo: bool = True


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(BaseModel):
    codigo: Optional[str] = Field(None, pattern=r"^[A-Z]{3}-\d{2}$")
    nombre: Optional[str] = Field(None, min_length=3, max_length=80)
    email: Optional[str] = Field(None, pattern=r"^[^\s@]+@[^\s@]+\.[^\s@]+$")
    limite_credito: Optional[float] = Field(None, ge=0, le=500000)
    saldo_actual: Optional[float] = Field(None, ge=0)
    activo: Optional[bool] = None


class ClienteRead(ClienteBase):
    id: int


class ClienteEstadoResponse(BaseModel):
    id: int
    codigo: str
    activo: bool


class ClienteDeudaResponse(BaseModel):
    id: int
    codigo: str
    saldo_actual: float
    limite_credito: float
    porcentaje_utilizado: float
    con_deuda: bool


class ClienteResumenResponse(BaseModel):
    total: int
    activos: int
    inactivos: int
    con_deuda: int
