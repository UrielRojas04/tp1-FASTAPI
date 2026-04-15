from typing import List, Optional
from .schemas import SucursalCreate, SucursalRead


db_sucursales: List[SucursalRead] = [
    SucursalRead(
        id=1,
        codigo="SUC-01",
        nombre="Sucursal Centro",
        ciudad="Córdoba",
        capacidad_empleados=25,
        activo=True,
    ),
    SucursalRead(
        id=2,
        codigo="SUC-02",
        nombre="Sucursal Norte",
        ciudad="Rosario",
        capacidad_empleados=18,
        activo=True,
    ),
]
id_counter = 3


def _normalizar_texto(texto: str) -> str:
    return texto.strip()


def _validar_reglas_negocio(data: SucursalCreate, id_actual: Optional[int] = None) -> dict:
    codigo = data.codigo.strip().upper()
    nombre = _normalizar_texto(data.nombre)
    ciudad = _normalizar_texto(data.ciudad)

    if not nombre:
        raise ValueError("El nombre de la sucursal no puede estar vacío")

    if not ciudad:
        raise ValueError("La ciudad no puede estar vacía")

    if data.capacidad_empleados < 5:
        raise ValueError("La capacidad mínima operativa es de 5 empleados")

    if data.capacidad_empleados > 300:
        raise ValueError("La capacidad máxima operativa es de 300 empleados")

    for sucursal in db_sucursales:
        if sucursal.codigo == codigo and sucursal.id != id_actual:
            raise ValueError("Ya existe una sucursal con ese código")

        if (
            sucursal.nombre.lower() == nombre.lower()
            and sucursal.ciudad.lower() == ciudad.lower()
            and sucursal.id != id_actual
            and sucursal.activo
        ):
            raise ValueError(
                "Ya existe una sucursal activa con el mismo nombre en esa ciudad"
            )

    return {
        "codigo": codigo,
        "nombre": nombre,
        "ciudad": ciudad,
        "capacidad_empleados": data.capacidad_empleados,
        "activo": data.activo,
    }


def crear(data: SucursalCreate) -> SucursalRead:
    global id_counter
    payload = _validar_reglas_negocio(data)
    nueva = SucursalRead(id=id_counter, **payload)
    db_sucursales.append(nueva)
    id_counter += 1
    return nueva


def obtener_todas(skip: int = 0, limit: int = 10) -> List[SucursalRead]:
    return db_sucursales[skip : skip + limit]


def obtener_todas_filtradas(
    skip: int = 0,
    limit: int = 10,
    codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    ciudad: Optional[str] = None,
    activo: Optional[bool] = None,
    capacidad_min: Optional[int] = None,
    capacidad_max: Optional[int] = None,
    id_min: Optional[int] = None,
    id_max: Optional[int] = None,
) -> List[SucursalRead]:
    resultados = db_sucursales

    if codigo:
        codigo_normalizado = codigo.strip().upper()
        resultados = [s for s in resultados if s.codigo == codigo_normalizado]

    if nombre:
        nombre_normalizado = nombre.strip().lower()
        resultados = [s for s in resultados if nombre_normalizado in s.nombre.lower()]

    if ciudad:
        ciudad_normalizada = ciudad.strip().lower()
        resultados = [s for s in resultados if ciudad_normalizada in s.ciudad.lower()]

    if activo is not None:
        resultados = [s for s in resultados if s.activo == activo]

    if capacidad_min is not None:
        resultados = [s for s in resultados if s.capacidad_empleados >= capacidad_min]

    if capacidad_max is not None:
        resultados = [s for s in resultados if s.capacidad_empleados <= capacidad_max]

    if id_min is not None:
        resultados = [s for s in resultados if s.id >= id_min]

    if id_max is not None:
        resultados = [s for s in resultados if s.id <= id_max]

    return resultados[skip : skip + limit]


def obtener_por_id(id: int) -> Optional[SucursalRead]:
    for sucursal in db_sucursales:
        if sucursal.id == id:
            return sucursal
    return None


def obtener_por_codigo(codigo: str) -> Optional[SucursalRead]:
    codigo_normalizado = codigo.strip().upper()
    for sucursal in db_sucursales:
        if sucursal.codigo == codigo_normalizado:
            return sucursal
    return None


def actualizar_total(id: int, data: SucursalCreate) -> Optional[SucursalRead]:
    for index, sucursal in enumerate(db_sucursales):
        if sucursal.id == id:
            payload = _validar_reglas_negocio(data, id_actual=id)
            actualizada = SucursalRead(id=id, **payload)
            db_sucursales[index] = actualizada
            return actualizada
    return None


def desactivar(id: int) -> Optional[SucursalRead]:
    for index, sucursal in enumerate(db_sucursales):
        if sucursal.id == id:
            if not sucursal.activo:
                raise ValueError("La sucursal ya se encuentra desactivada")

            sucursal_dict = sucursal.model_dump()
            sucursal_dict["activo"] = False
            actualizada = SucursalRead(**sucursal_dict)
            db_sucursales[index] = actualizada
            return actualizada
    return None


def activar(id: int) -> Optional[SucursalRead]:
    for index, sucursal in enumerate(db_sucursales):
        if sucursal.id == id:
            if sucursal.activo:
                raise ValueError("La sucursal ya se encuentra activa")

            sucursal_dict = sucursal.model_dump()
            sucursal_dict["activo"] = True
            actualizada = SucursalRead(**sucursal_dict)
            db_sucursales[index] = actualizada
            return actualizada
    return None


def obtener_resumen() -> dict:
    total = len(db_sucursales)
    activas = sum(1 for sucursal in db_sucursales if sucursal.activo)
    inactivas = total - activas
    capacidad_total = sum(sucursal.capacidad_empleados for sucursal in db_sucursales)
    capacidad_promedio = capacidad_total / total if total > 0 else 0

    return {
        "total": total,
        "activas": activas,
        "inactivas": inactivas,
        "capacidad_total": capacidad_total,
        "capacidad_promedio": round(capacidad_promedio, 2),
    }
