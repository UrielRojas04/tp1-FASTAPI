from typing import List, Optional
from .schemas import VentaCreate, VentaRead

# Simulamos algunos registros iniciales
db_ventas: List[VentaRead] = [
    VentaRead(id=1, codigo="MUE-01", descripcion="Venta mostrador", activo=True),
    VentaRead(id=2, codigo="ELE-02", descripcion="Venta online", activo=True),
]
id_counter = 3


def _normalizar_texto(texto: str) -> str:
    return texto.strip()


def _validar_reglas_negocio(data: VentaCreate, id_actual: Optional[int] = None) -> dict:
    codigo = data.codigo.strip().upper()
    descripcion = _normalizar_texto(data.descripcion)

    if not descripcion:
        raise ValueError("La descripción no puede estar vacía")

    for venta in db_ventas:
        if venta.codigo == codigo and venta.id != id_actual:
            raise ValueError("Ya existe una venta con ese código")

    return {
        "codigo": codigo,
        "descripcion": descripcion,
        "activo": data.activo,
    }


def crear(data: VentaCreate) -> VentaRead:
    global id_counter
    payload = _validar_reglas_negocio(data)
    nueva = VentaRead(id=id_counter, **payload)
    db_ventas.append(nueva)
    id_counter += 1
    return nueva


def obtener_todas(skip: int = 0, limit: int = 10) -> List[VentaRead]:
    return db_ventas[skip : skip + limit]


def obtener_todas_filtradas(
    skip: int = 0,
    limit: int = 10,
    codigo: Optional[str] = None,
    descripcion: Optional[str] = None,
    activo: Optional[bool] = None,
    id_min: Optional[int] = None,
    id_max: Optional[int] = None,
) -> List[VentaRead]:
    resultados = db_ventas

    if codigo:
        codigo_normalizado = codigo.strip().upper()
        resultados = [v for v in resultados if v.codigo == codigo_normalizado]

    if descripcion:
        descripcion_normalizada = descripcion.strip().lower()
        resultados = [
            v for v in resultados if descripcion_normalizada in v.descripcion.lower()
        ]

    if activo is not None:
        resultados = [v for v in resultados if v.activo == activo]

    if id_min is not None:
        resultados = [v for v in resultados if v.id >= id_min]

    if id_max is not None:
        resultados = [v for v in resultados if v.id <= id_max]

    return resultados[skip : skip + limit]


def obtener_por_id(id: int) -> Optional[VentaRead]:
    for venta in db_ventas:
        if venta.id == id:
            return venta
    return None


def obtener_por_codigo(codigo: str) -> Optional[VentaRead]:
    codigo_normalizado = codigo.strip().upper()
    for venta in db_ventas:
        if venta.codigo == codigo_normalizado:
            return venta
    return None


def actualizar_total(id: int, data: VentaCreate) -> Optional[VentaRead]:
    for index, venta in enumerate(db_ventas):
        if venta.id == id:
            payload = _validar_reglas_negocio(data, id_actual=id)
            actualizada = VentaRead(id=id, **payload)
            db_ventas[index] = actualizada
            return actualizada
    return None


def desactivar(id: int) -> Optional[VentaRead]:
    for index, venta in enumerate(db_ventas):
        if venta.id == id:
            venta_dict = venta.model_dump()
            venta_dict["activo"] = False
            actualizada = VentaRead(**venta_dict)
            db_ventas[index] = actualizada
            return actualizada
    return None


def activar(id: int) -> Optional[VentaRead]:
    for index, venta in enumerate(db_ventas):
        if venta.id == id:
            venta_dict = venta.model_dump()
            venta_dict["activo"] = True
            actualizada = VentaRead(**venta_dict)
            db_ventas[index] = actualizada
            return actualizada
    return None


def obtener_resumen() -> dict:
    total = len(db_ventas)
    activas = sum(1 for venta in db_ventas if venta.activo)
    inactivas = total - activas
    return {"total": total, "activas": activas, "inactivas": inactivas}
