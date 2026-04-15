from typing import List, Optional
from .schemas import ClienteCreate, ClienteRead

# Simulamos algunos registros iniciales
db_clientes: List[ClienteRead] = [
    ClienteRead(
        id=1,
        codigo="CLI-01",
        nombre="María González",
        email="maria.gonzalez@correo.com",
        limite_credito=25000,
        saldo_actual=1200,
        activo=True,
    ),
    ClienteRead(
        id=2,
        codigo="CLI-02",
        nombre="Pedro Sosa",
        email="pedro.sosa@correo.com",
        limite_credito=10000,
        saldo_actual=0,
        activo=True,
    ),
]
id_counter = 3


def _normalizar_texto(texto: str) -> str:
    return texto.strip()


def _validar_reglas_negocio(data: ClienteCreate, id_actual: Optional[int] = None) -> dict:
    codigo = data.codigo.strip().upper()
    nombre = _normalizar_texto(data.nombre)
    email = data.email.strip().lower()

    if not nombre:
        raise ValueError("El nombre no puede estar vacío")

    if data.saldo_actual > data.limite_credito:
        raise ValueError("El saldo actual no puede superar el límite de crédito")

    for cliente in db_clientes:
        if cliente.codigo == codigo and cliente.id != id_actual:
            raise ValueError("Ya existe un cliente con ese código")

        if cliente.email.lower() == email and cliente.id != id_actual:
            raise ValueError("Ya existe un cliente con ese email")

    return {
        "codigo": codigo,
        "nombre": nombre,
        "email": email,
        "limite_credito": data.limite_credito,
        "saldo_actual": data.saldo_actual,
        "activo": data.activo,
    }


def crear(data: ClienteCreate) -> ClienteRead:
    global id_counter
    payload = _validar_reglas_negocio(data)
    nueva = ClienteRead(id=id_counter, **payload)
    db_clientes.append(nueva)
    id_counter += 1
    return nueva


def obtener_todas(skip: int = 0, limit: int = 10) -> List[ClienteRead]:
    return db_clientes[skip : skip + limit]


def obtener_todas_filtradas(
    skip: int = 0,
    limit: int = 10,
    codigo: Optional[str] = None,
    nombre: Optional[str] = None,
    email: Optional[str] = None,
    activo: Optional[bool] = None,
    limite_min: Optional[float] = None,
    limite_max: Optional[float] = None,
    saldo_min: Optional[float] = None,
    saldo_max: Optional[float] = None,
    con_deuda: Optional[bool] = None,
    id_min: Optional[int] = None,
    id_max: Optional[int] = None,
) -> List[ClienteRead]:
    resultados = db_clientes

    if codigo:
        codigo_normalizado = codigo.strip().upper()
        resultados = [c for c in resultados if c.codigo == codigo_normalizado]

    if nombre:
        nombre_normalizado = nombre.strip().lower()
        resultados = [c for c in resultados if nombre_normalizado in c.nombre.lower()]

    if email:
        email_normalizado = email.strip().lower()
        resultados = [c for c in resultados if email_normalizado in c.email.lower()]

    if activo is not None:
        resultados = [c for c in resultados if c.activo == activo]

    if limite_min is not None:
        resultados = [c for c in resultados if c.limite_credito >= limite_min]

    if limite_max is not None:
        resultados = [c for c in resultados if c.limite_credito <= limite_max]

    if saldo_min is not None:
        resultados = [c for c in resultados if c.saldo_actual >= saldo_min]

    if saldo_max is not None:
        resultados = [c for c in resultados if c.saldo_actual <= saldo_max]

    if con_deuda is not None:
        resultados = [c for c in resultados if (c.saldo_actual > 0) == con_deuda]

    if id_min is not None:
        resultados = [c for c in resultados if c.id >= id_min]

    if id_max is not None:
        resultados = [c for c in resultados if c.id <= id_max]

    return resultados[skip : skip + limit]


def obtener_por_id(id: int) -> Optional[ClienteRead]:
    for c in db_clientes:
        if c.id == id:
            return c
    return None


def obtener_por_codigo(codigo: str) -> Optional[ClienteRead]:
    codigo_normalizado = codigo.strip().upper()
    for cliente in db_clientes:
        if cliente.codigo == codigo_normalizado:
            return cliente
    return None


def actualizar_total(id: int, data: ClienteCreate) -> Optional[ClienteRead]:
    for index, c in enumerate(db_clientes):
        if c.id == id:
            payload = _validar_reglas_negocio(data, id_actual=id)
            actualizada = ClienteRead(id=id, **payload)
            db_clientes[index] = actualizada
            return actualizada
    return None


def desactivar(id: int) -> Optional[ClienteRead]:
    for index, c in enumerate(db_clientes):
        if c.id == id:
            if c.saldo_actual > 0:
                raise ValueError("No se puede desactivar un cliente con deuda pendiente")
            c_dict = c.model_dump()
            c_dict["activo"] = False
            actualizada = ClienteRead(**c_dict)
            db_clientes[index] = actualizada
            return actualizada
    return None


def activar(id: int) -> Optional[ClienteRead]:
    for index, c in enumerate(db_clientes):
        if c.id == id:
            c_dict = c.model_dump()
            c_dict["activo"] = True
            actualizada = ClienteRead(**c_dict)
            db_clientes[index] = actualizada
            return actualizada
    return None


def obtener_estado_deuda(id: int) -> Optional[dict]:
    cliente = obtener_por_id(id)
    if not cliente:
        return None

    porcentaje = 0.0
    if cliente.limite_credito > 0:
        porcentaje = round((cliente.saldo_actual / cliente.limite_credito) * 100, 2)

    return {
        "id": cliente.id,
        "codigo": cliente.codigo,
        "saldo_actual": cliente.saldo_actual,
        "limite_credito": cliente.limite_credito,
        "porcentaje_utilizado": porcentaje,
        "con_deuda": cliente.saldo_actual > 0,
    }


def obtener_resumen() -> dict:
    total = len(db_clientes)
    activos = sum(1 for cliente in db_clientes if cliente.activo)
    inactivos = total - activos
    con_deuda = sum(1 for cliente in db_clientes if cliente.saldo_actual > 0)
    return {
        "total": total,
        "activos": activos,
        "inactivos": inactivos,
        "con_deuda": con_deuda,
    }
