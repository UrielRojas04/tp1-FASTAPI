from fastapi import APIRouter, HTTPException, Path, Query, status
from typing import List
from . import schemas, services

router = APIRouter(prefix="/sucursales", tags=["Sucursales"])


@router.post(
    "/", response_model=schemas.SucursalRead, status_code=status.HTTP_201_CREATED
)
def alta_sucursal(sucursal: schemas.SucursalCreate):
    try:
        return services.crear(sucursal)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/", response_model=List[schemas.SucursalRead], status_code=status.HTTP_200_OK
)
def listar_sucursales(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    codigo: str | None = Query(None, min_length=3, max_length=6),
    nombre: str | None = Query(None, min_length=1, max_length=80),
    ciudad: str | None = Query(None, min_length=1, max_length=60),
    activo: bool | None = Query(None),
    capacidad_min: int | None = Query(None, ge=1),
    capacidad_max: int | None = Query(None, ge=1),
    id_min: int | None = Query(None, ge=1),
    id_max: int | None = Query(None, ge=1),
):
    if id_min is not None and id_max is not None and id_min > id_max:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="id_min no puede ser mayor que id_max",
        )

    if (
        capacidad_min is not None
        and capacidad_max is not None
        and capacidad_min > capacidad_max
    ):
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="capacidad_min no puede ser mayor que capacidad_max",
        )

    return services.obtener_todas_filtradas(
        skip=skip,
        limit=limit,
        codigo=codigo,
        nombre=nombre,
        ciudad=ciudad,
        activo=activo,
        capacidad_min=capacidad_min,
        capacidad_max=capacidad_max,
        id_min=id_min,
        id_max=id_max,
    )


@router.get(
    "/resumen",
    response_model=schemas.SucursalResumenResponse,
    status_code=status.HTTP_200_OK,
)
def resumen_sucursales():
    return services.obtener_resumen()


@router.get(
    "/codigo/{codigo}",
    response_model=schemas.SucursalRead,
    status_code=status.HTTP_200_OK,
)
def detalle_sucursal_por_codigo(codigo: str = Path(..., min_length=3, max_length=6)):
    sucursal = services.obtener_por_codigo(codigo)
    if not sucursal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sucursal no encontrada",
        )
    return sucursal


@router.get(
    "/{id}", response_model=schemas.SucursalRead, status_code=status.HTTP_200_OK
)
def detalle_sucursal(id: int = Path(..., gt=0)):
    sucursal = services.obtener_por_id(id)
    if not sucursal:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sucursal no encontrada",
        )
    return sucursal


@router.put(
    "/{id}", response_model=schemas.SucursalRead, status_code=status.HTTP_200_OK
)
def actualizar_sucursal(sucursal: schemas.SucursalCreate, id: int = Path(..., gt=0)):
    try:
        actualizada = services.actualizar_total(id, sucursal)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not actualizada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sucursal no encontrada",
        )
    return actualizada


@router.put(
    "/{id}/desactivar",
    response_model=schemas.SucursalEstadoResponse,
    status_code=status.HTTP_200_OK,
)
def desactivar_sucursal(id: int = Path(..., gt=0)):
    try:
        desactivada = services.desactivar(id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not desactivada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sucursal no encontrada",
        )

    return {
        "id": desactivada.id,
        "codigo": desactivada.codigo,
        "activo": desactivada.activo,
    }


@router.put(
    "/{id}/activar",
    response_model=schemas.SucursalEstadoResponse,
    status_code=status.HTTP_200_OK,
)
def activar_sucursal(id: int = Path(..., gt=0)):
    try:
        activada = services.activar(id)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not activada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Sucursal no encontrada",
        )

    return {
        "id": activada.id,
        "codigo": activada.codigo,
        "activo": activada.activo,
    }
