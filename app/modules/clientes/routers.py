from fastapi import APIRouter, HTTPException, Path, Query, status
from typing import List
from . import schemas, services

router = APIRouter(prefix="/clientes", tags=["Clientes"])


@router.post(
    "/", response_model=schemas.ClienteRead, status_code=status.HTTP_201_CREATED
)
def alta_cliente(cliente: schemas.ClienteCreate):
    try:
        return services.crear(cliente)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/", response_model=List[schemas.ClienteRead], status_code=status.HTTP_200_OK
)
def listar_clientes(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    codigo: str | None = Query(None, min_length=3, max_length=6),
    nombre: str | None = Query(None, min_length=1, max_length=80),
    email: str | None = Query(None, min_length=3, max_length=120),
    activo: bool | None = Query(None),
    limite_min: float | None = Query(None, ge=0),
    limite_max: float | None = Query(None, ge=0),
    saldo_min: float | None = Query(None, ge=0),
    saldo_max: float | None = Query(None, ge=0),
    con_deuda: bool | None = Query(None),
    id_min: int | None = Query(None, ge=1),
    id_max: int | None = Query(None, ge=1),
):
    if id_min is not None and id_max is not None and id_min > id_max:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="id_min no puede ser mayor que id_max",
        )

    if limite_min is not None and limite_max is not None and limite_min > limite_max:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="limite_min no puede ser mayor que limite_max",
        )

    if saldo_min is not None and saldo_max is not None and saldo_min > saldo_max:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="saldo_min no puede ser mayor que saldo_max",
        )

    return services.obtener_todas_filtradas(
        skip=skip,
        limit=limit,
        codigo=codigo,
        nombre=nombre,
        email=email,
        activo=activo,
        limite_min=limite_min,
        limite_max=limite_max,
        saldo_min=saldo_min,
        saldo_max=saldo_max,
        con_deuda=con_deuda,
        id_min=id_min,
        id_max=id_max,
    )


@router.get(
    "/resumen",
    response_model=schemas.ClienteResumenResponse,
    status_code=status.HTTP_200_OK,
)
def resumen_clientes():
    return services.obtener_resumen()


@router.get(
    "/codigo/{codigo}",
    response_model=schemas.ClienteRead,
    status_code=status.HTTP_200_OK,
)
def detalle_cliente_por_codigo(codigo: str = Path(..., min_length=3, max_length=6)):
    cliente = services.obtener_por_codigo(codigo)
    if not cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente no encontrado",
        )
    return cliente


@router.get(
    "/{id}", response_model=schemas.ClienteRead, status_code=status.HTTP_200_OK
)
def detalle_cliente(id: int = Path(..., gt=0)):
    cliente = services.obtener_por_id(id)
    if not cliente:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado"
        )
    return cliente


@router.put(
    "/{id}", response_model=schemas.ClienteRead, status_code=status.HTTP_200_OK
)
def actualizar_cliente(cliente: schemas.ClienteCreate, id: int = Path(..., gt=0)):
    try:
        actualizada = services.actualizar_total(id, cliente)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not actualizada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado"
        )
    return actualizada


@router.put(
    "/{id}/desactivar",
    response_model=schemas.ClienteEstadoResponse,
    status_code=status.HTTP_200_OK,
)
def desactivar_cliente(id: int = Path(..., gt=0)):
    try:
        desactivada = services.desactivar(id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not desactivada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Cliente no encontrado"
        )
    return {
        "id": desactivada.id,
        "codigo": desactivada.codigo,
        "activo": desactivada.activo,
    }


@router.put(
    "/{id}/activar",
    response_model=schemas.ClienteEstadoResponse,
    status_code=status.HTTP_200_OK,
)
def activar_cliente(id: int = Path(..., gt=0)):
    activada = services.activar(id)
    if not activada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente no encontrado",
        )
    return {
        "id": activada.id,
        "codigo": activada.codigo,
        "activo": activada.activo,
    }


@router.get(
    "/{id}/deuda",
    response_model=schemas.ClienteDeudaResponse,
    status_code=status.HTTP_200_OK,
)
def estado_deuda_cliente(id: int = Path(..., gt=0)):
    resultado = services.obtener_estado_deuda(id)
    if not resultado:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Cliente no encontrado",
        )
    return resultado
