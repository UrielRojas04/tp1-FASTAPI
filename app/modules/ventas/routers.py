from fastapi import APIRouter, HTTPException, Path, Query, status
from typing import List
from . import schemas, services

router = APIRouter(prefix="/ventas", tags=["Ventas"])


@router.post(
    "/", response_model=schemas.VentaRead, status_code=status.HTTP_201_CREATED
)
def alta_venta(venta: schemas.VentaCreate):
    try:
        return services.crear(venta)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))


@router.get(
    "/", response_model=List[schemas.VentaRead], status_code=status.HTTP_200_OK
)
def listar_ventas(
    skip: int = Query(0, ge=0),
    limit: int = Query(10, ge=1, le=50),
    codigo: str | None = Query(None, min_length=3, max_length=6),
    descripcion: str | None = Query(None, min_length=1, max_length=100),
    activo: bool | None = Query(None),
    id_min: int | None = Query(None, ge=1),
    id_max: int | None = Query(None, ge=1),
):
    if id_min is not None and id_max is not None and id_min > id_max:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="id_min no puede ser mayor que id_max",
        )

    return services.obtener_todas_filtradas(
        skip=skip,
        limit=limit,
        codigo=codigo,
        descripcion=descripcion,
        activo=activo,
        id_min=id_min,
        id_max=id_max,
    )


@router.get(
    "/resumen", response_model=schemas.VentaResumenResponse, status_code=status.HTTP_200_OK
)
def resumen_ventas():
    return services.obtener_resumen()


@router.get(
    "/codigo/{codigo}",
    response_model=schemas.VentaRead,
    status_code=status.HTTP_200_OK,
)
def detalle_venta_por_codigo(codigo: str = Path(..., min_length=3, max_length=6)):
    venta = services.obtener_por_codigo(codigo)
    if not venta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venta no encontrada",
        )
    return venta


@router.get(
    "/{id}", response_model=schemas.VentaRead, status_code=status.HTTP_200_OK
)
def detalle_venta(id: int = Path(..., gt=0)):
    venta = services.obtener_por_id(id)
    if not venta:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Venta no encontrada"
        )
    return venta


@router.put(
    "/{id}", response_model=schemas.VentaRead, status_code=status.HTTP_200_OK
)
def actualizar_venta(venta: schemas.VentaCreate, id: int = Path(..., gt=0)):
    try:
        actualizada = services.actualizar_total(id, venta)
    except ValueError as e:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(e))

    if not actualizada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Venta no encontrada"
        )
    return actualizada


@router.put(
    "/{id}/desactivar",
    response_model=schemas.VentaRead,
    status_code=status.HTTP_200_OK,
)
def borrado_logico(id: int = Path(..., gt=0)):
    desactivada = services.desactivar(id)
    if not desactivada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Venta no encontrada"
        )
    return desactivada


@router.put(
    "/{id}/activar",
    response_model=schemas.VentaEstadoResponse,
    status_code=status.HTTP_200_OK,
)
def activar_venta(id: int = Path(..., gt=0)):
    activada = services.activar(id)
    if not activada:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Venta no encontrada",
        )
    return {
        "id": activada.id,
        "codigo": activada.codigo,
        "activo": activada.activo,
    }
