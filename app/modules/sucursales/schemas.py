from pydantic import BaseModel, Field
from typing import Optional


class SucursalBase(BaseModel):
    codigo: str = Field(..., pattern=r"^SUC-\d{2}$", example="SUC-01")
    nombre: str = Field(..., min_length=3, max_length=80, example="Sucursal Centro")
    ciudad: str = Field(..., min_length=2, max_length=60, example="Córdoba")
    capacidad_empleados: int = Field(..., ge=1, le=500, example=25)
    activo: bool = True


class SucursalCreate(SucursalBase):
    pass


class SucursalUpdate(BaseModel):
    codigo: Optional[str] = Field(None, pattern=r"^SUC-\d{2}$")
    nombre: Optional[str] = Field(None, min_length=3, max_length=80)
    ciudad: Optional[str] = Field(None, min_length=2, max_length=60)
    capacidad_empleados: Optional[int] = Field(None, ge=1, le=500)
    activo: Optional[bool] = None


class SucursalRead(SucursalBase):
    id: int


class SucursalEstadoResponse(BaseModel):
    id: int
    codigo: str
    activo: bool


class SucursalResumenResponse(BaseModel):
    total: int
    activas: int
    inactivas: int
    capacidad_total: int
    capacidad_promedio: float
