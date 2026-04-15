from typing import List, Optional
from .schemas import ProveedorCreate, ProveedorRead

# Simulamos algunos registros iniciales
db_proveedores: List[ProveedorRead] = [
    ProveedorRead(id=1, codigo="MUE-01", descripcion="Muebles de Oficina", activo=True),
    ProveedorRead(id=2, codigo="ELE-02", descripcion="Electrónica", activo=True),
]
id_counter = 3


def crear(data: ProveedorCreate) -> ProveedorRead:
    global id_counter
    nueva = ProveedorRead(id=id_counter, **data.model_dump())
    db_proveedores.append(nueva)
    id_counter += 1
    return nueva


def obtener_todas(skip: int = 0, limit: int = 10) -> List[ProveedorRead]:
    return db_proveedores[skip : skip + limit]


def obtener_todas_filtradas(
    skip: int = 0,
    limit: int = 10,
    codigo: Optional[str] = None,
    descripcion: Optional[str] = None,
    activo: Optional[bool] = None,
    id_min: Optional[int] = None,
    id_max: Optional[int] = None,
) -> List[ProveedorRead]:
    resultados = db_proveedores

    if codigo:
        codigo_normalizado = codigo.strip().upper()
        resultados = [p for p in resultados if p.codigo == codigo_normalizado]

    if descripcion:
        descripcion_normalizada = descripcion.strip().lower()
        resultados = [
            p for p in resultados if descripcion_normalizada in p.descripcion.lower()
        ]

    if activo is not None:
        resultados = [p for p in resultados if p.activo == activo]

    if id_min is not None:
        resultados = [p for p in resultados if p.id >= id_min]

    if id_max is not None:
        resultados = [p for p in resultados if p.id <= id_max]

    return resultados[skip : skip + limit]


def obtener_por_id(id: int) -> Optional[ProveedorRead]:
    for p in db_proveedores:
        if p.id == id:
            return p        
    return None


def actualizar_total(id: int, data: ProveedorCreate) -> Optional[ProveedorRead]:
    for index, p in enumerate(db_proveedores):
        if p.id == id:
            actualizada = ProveedorRead(id=id, **data.model_dump())
            db_proveedores[index] = actualizada
            return actualizada
    return None


def desactivar(id: int) -> Optional[ProveedorRead]:
    for index, p in enumerate(db_proveedores):
        if p.id == id:
            p_dict = p.model_dump()
            p_dict["activo"] = False
            actualizada = ProveedorRead(**p_dict)
            db_proveedores[index] = actualizada
            return actualizada
    return None
