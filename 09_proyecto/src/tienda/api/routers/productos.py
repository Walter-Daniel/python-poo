"""Endpoints de productos. Solo traducen HTTP ↔ aplicación."""

from fastapi import APIRouter, status

from tienda.api.dependencias import ServicioProductosDep
from tienda.api.schemas import (
    ProductoIn,
    ProductoOut,
    ReponerIn,
    a_producto_out,
)
from tienda.domain.dinero import Dinero

router = APIRouter(prefix="/productos", tags=["productos"])


@router.get("", response_model=list[ProductoOut])
def listar_productos(servicio: ServicioProductosDep) -> list[ProductoOut]:
    return [a_producto_out(producto) for producto in servicio.listar()]


@router.post("", response_model=ProductoOut, status_code=status.HTTP_201_CREATED)
def crear_producto(datos: ProductoIn, servicio: ServicioProductosDep) -> ProductoOut:
    producto = servicio.crear(
        nombre=datos.nombre,
        precio=Dinero(datos.precio, datos.moneda),
        stock=datos.stock,
    )
    return a_producto_out(producto)


@router.get("/{producto_id}", response_model=ProductoOut)
def obtener_producto(producto_id: int, servicio: ServicioProductosDep) -> ProductoOut:
    return a_producto_out(servicio.obtener(producto_id))


@router.post("/{producto_id}/reponer", response_model=ProductoOut)
def reponer_stock(
    producto_id: int, datos: ReponerIn, servicio: ServicioProductosDep
) -> ProductoOut:
    return a_producto_out(servicio.reponer(producto_id, datos.cantidad))
