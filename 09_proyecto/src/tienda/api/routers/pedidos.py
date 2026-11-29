"""Endpoints de pedidos y sus transiciones."""

from fastapi import APIRouter, status

from tienda.api.dependencias import ServicioPedidosDep
from tienda.api.schemas import (
    AgregarLineaIn,
    PedidoIn,
    PedidoOut,
    TotalOut,
    a_pedido_out,
)
from tienda.application.servicio_pedidos import ServicioPedidos
from tienda.domain.pedido import Pedido

router = APIRouter(prefix="/pedidos", tags=["pedidos"])


def _a_out(servicio: ServicioPedidos, pedido: Pedido) -> PedidoOut:
    """Serializa incluyendo el total final (con descuento) que calcula el servicio."""
    if pedido.id is None:
        raise ValueError("Pedido sin id: no debería llegar a la API sin persistir")
    return a_pedido_out(pedido, servicio.total(pedido.id))


@router.get("", response_model=list[PedidoOut])
def listar_pedidos(servicio: ServicioPedidosDep) -> list[PedidoOut]:
    return [_a_out(servicio, pedido) for pedido in servicio.listar()]


@router.post("", response_model=PedidoOut, status_code=status.HTTP_201_CREATED)
def crear_pedido(datos: PedidoIn, servicio: ServicioPedidosDep) -> PedidoOut:
    return _a_out(servicio, servicio.crear(datos.cliente))


@router.get("/{pedido_id}", response_model=PedidoOut)
def obtener_pedido(pedido_id: int, servicio: ServicioPedidosDep) -> PedidoOut:
    return _a_out(servicio, servicio.obtener(pedido_id))


@router.post("/{pedido_id}/lineas", response_model=PedidoOut)
def agregar_linea(pedido_id: int, datos: AgregarLineaIn, servicio: ServicioPedidosDep) -> PedidoOut:
    return _a_out(servicio, servicio.agregar_producto(pedido_id, datos.producto_id, datos.cantidad))


@router.delete("/{pedido_id}/lineas/{producto_id}", response_model=PedidoOut)
def quitar_linea(pedido_id: int, producto_id: int, servicio: ServicioPedidosDep) -> PedidoOut:
    return _a_out(servicio, servicio.quitar_producto(pedido_id, producto_id))


@router.get("/{pedido_id}/total", response_model=TotalOut)
def total_pedido(pedido_id: int, servicio: ServicioPedidosDep) -> TotalOut:
    total = servicio.total(pedido_id)
    return TotalOut(cantidad=total.cantidad, moneda=total.moneda)


@router.post("/{pedido_id}/confirmar", response_model=PedidoOut)
def confirmar_pedido(pedido_id: int, servicio: ServicioPedidosDep) -> PedidoOut:
    return _a_out(servicio, servicio.confirmar(pedido_id))


@router.post("/{pedido_id}/enviar", response_model=PedidoOut)
def enviar_pedido(pedido_id: int, servicio: ServicioPedidosDep) -> PedidoOut:
    return _a_out(servicio, servicio.enviar(pedido_id))


@router.post("/{pedido_id}/entregar", response_model=PedidoOut)
def entregar_pedido(pedido_id: int, servicio: ServicioPedidosDep) -> PedidoOut:
    return _a_out(servicio, servicio.entregar(pedido_id))


@router.post("/{pedido_id}/cancelar", response_model=PedidoOut)
def cancelar_pedido(pedido_id: int, servicio: ServicioPedidosDep) -> PedidoOut:
    return _a_out(servicio, servicio.cancelar(pedido_id))
