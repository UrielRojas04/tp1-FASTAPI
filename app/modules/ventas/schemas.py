from pydantic import BaseModel, Field
from typing import Optional


class VentaBase(BaseModel):
    codigo: str = Field(..., pattern=r"^[A-Z]{3}-\d{2}$", example="MUE-01")
    descripcion: str = Field(..., min_length=3, max_length=100, example="Venta mostrador")
    activo: bool = True


class VentaCreate(VentaBase):
    pass


class VentaUpdate(BaseModel):
    codigo: Optional[str] = Field(None, pattern=r"^[A-Z]{3}-\d{2}$")
    descripcion: Optional[str] = Field(None, min_length=3, max_length=100)
    activo: Optional[bool] = None


class VentaRead(VentaBase):
    id: int


class VentaEstadoResponse(BaseModel):
    id: int
    codigo: str
    activo: bool


class VentaResumenResponse(BaseModel):
    total: int
    activas: int
    inactivas: int
