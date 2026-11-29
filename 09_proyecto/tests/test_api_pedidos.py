"""Tests HTTP del flujo de pedidos: líneas, descuento, stock y estados."""

from fastapi.testclient import TestClient


def _crear_pedido(cliente: TestClient, email: str = "ana@correo.com") -> dict[str, object]:
    respuesta = cliente.post("/pedidos", json={"cliente": email})
    assert respuesta.status_code == 201, respuesta.text
    return respuesta.json()


def _agregar(cliente: TestClient, pedido_id: int, producto_id: int, cantidad: int) -> dict:
    respuesta = cliente.post(
        f"/pedidos/{pedido_id}/lineas",
        json={"producto_id": producto_id, "cantidad": cantidad},
    )
    assert respuesta.status_code == 200, respuesta.text
    return respuesta.json()


class TestCreacion:
    def test_pedido_nuevo(self, cliente: TestClient) -> None:
        datos = _crear_pedido(cliente)
        assert datos["id"] == 1
        assert datos["estado"] == "borrador"
        assert datos["lineas"] == []
        assert datos["subtotal"] == "0.00"
        assert datos["total"] == "0.00"
        assert datos["moneda"] == "EUR"

    def test_cliente_invalido(self, cliente: TestClient) -> None:
        assert cliente.post("/pedidos", json={"cliente": ""}).status_code == 422

    def test_cliente_en_blanco(self, cliente: TestClient) -> None:
        respuesta = cliente.post("/pedidos", json={"cliente": "   "})
        assert respuesta.status_code == 400
        assert respuesta.json()["tipo"] == "DatosInvalidos"

    def test_pedido_inexistente(self, cliente: TestClient) -> None:
        respuesta = cliente.get("/pedidos/99")
        assert respuesta.status_code == 404
        assert respuesta.json()["tipo"] == "PedidoNoEncontrado"


class TestLineasYTotal:
    def test_agregar_linea(self, cliente: TestClient, producto_teclado: dict[str, object]) -> None:
        _crear_pedido(cliente)
        datos = _agregar(cliente, 1, 1, 2)

        assert datos["lineas"] == [
            {
                "producto_id": 1,
                "cantidad": 2,
                "precio_unitario": "49.90",
                "subtotal": "99.80",
            }
        ]
        assert datos["subtotal"] == "99.80"
        assert datos["total"] == "99.80"

    def test_descuento_por_volumen(
        self, cliente: TestClient, producto_teclado: dict[str, object]
    ) -> None:
        _crear_pedido(cliente)
        datos = _agregar(cliente, 1, 1, 3)
        assert datos["subtotal"] == "149.70"
        assert datos["total"] == "134.73"

        total = cliente.get("/pedidos/1/total")
        assert total.status_code == 200
        assert total.json() == {"cantidad": "134.73", "moneda": "EUR"}

    def test_agregar_mismo_producto_acumula(
        self, cliente: TestClient, producto_teclado: dict[str, object]
    ) -> None:
        _crear_pedido(cliente)
        _agregar(cliente, 1, 1, 1)
        datos = _agregar(cliente, 1, 1, 2)
        assert len(datos["lineas"]) == 1
        assert datos["lineas"][0]["cantidad"] == 3

    def test_quitar_linea(self, cliente: TestClient, producto_teclado: dict[str, object]) -> None:
        _crear_pedido(cliente)
        _agregar(cliente, 1, 1, 1)
        respuesta = cliente.delete("/pedidos/1/lineas/1")
        assert respuesta.status_code == 200
        assert respuesta.json()["lineas"] == []
        assert respuesta.json()["total"] == "0.00"

    def test_quitar_linea_inexistente(self, cliente: TestClient) -> None:
        _crear_pedido(cliente)
        respuesta = cliente.delete("/pedidos/1/lineas/99")
        assert respuesta.status_code == 404
        assert respuesta.json()["tipo"] == "LineaNoEncontrada"

    def test_cantidad_invalida(
        self, cliente: TestClient, producto_teclado: dict[str, object]
    ) -> None:
        _crear_pedido(cliente)
        respuesta = cliente.post("/pedidos/1/lineas", json={"producto_id": 1, "cantidad": 0})
        assert respuesta.status_code == 422

    def test_producto_inexistente(self, cliente: TestClient) -> None:
        _crear_pedido(cliente)
        respuesta = cliente.post("/pedidos/1/lineas", json={"producto_id": 99, "cantidad": 1})
        assert respuesta.status_code == 404
        assert respuesta.json()["tipo"] == "ProductoNoEncontrado"


class TestConfirmacion:
    def test_confirmar_descuenta_stock(
        self, cliente: TestClient, producto_teclado: dict[str, object]
    ) -> None:
        _crear_pedido(cliente)
        _agregar(cliente, 1, 1, 2)
        respuesta = cliente.post("/pedidos/1/confirmar")
        assert respuesta.status_code == 200
        assert respuesta.json()["estado"] == "confirmado"
        assert cliente.get("/productos/1").json()["stock"] == 3

    def test_confirmar_vacio(self, cliente: TestClient) -> None:
        _crear_pedido(cliente)
        respuesta = cliente.post("/pedidos/1/confirmar")
        assert respuesta.status_code == 400
        assert respuesta.json()["tipo"] == "PedidoVacio"

    def test_confirmar_sin_stock(self, cliente: TestClient) -> None:
        cliente.post("/productos", json={"nombre": "Único", "precio": "10", "stock": 1})
        _crear_pedido(cliente)
        _agregar(cliente, 1, 1, 2)

        respuesta = cliente.post("/pedidos/1/confirmar")

        assert respuesta.status_code == 409
        assert respuesta.json()["tipo"] == "StockInsuficiente"
        assert cliente.get("/productos/1").json()["stock"] == 1
        assert cliente.get("/pedidos/1").json()["estado"] == "borrador"

    def test_confirmar_dos_veces_no_descuenta_dos_veces(
        self, cliente: TestClient, producto_teclado: dict[str, object]
    ) -> None:
        _crear_pedido(cliente)
        _agregar(cliente, 1, 1, 2)
        assert cliente.post("/pedidos/1/confirmar").status_code == 200
        assert cliente.get("/productos/1").json()["stock"] == 3

        respuesta = cliente.post("/pedidos/1/confirmar")

        assert respuesta.status_code == 409
        assert respuesta.json()["tipo"] == "TransicionInvalida"
        assert cliente.get("/productos/1").json()["stock"] == 3

    def test_flujo_completo(self, cliente: TestClient, producto_teclado: dict[str, object]) -> None:
        _crear_pedido(cliente)
        _agregar(cliente, 1, 1, 1)
        assert cliente.post("/pedidos/1/confirmar").json()["estado"] == "confirmado"
        assert cliente.post("/pedidos/1/enviar").json()["estado"] == "enviado"
        assert cliente.post("/pedidos/1/entregar").json()["estado"] == "entregado"

    def test_transicion_invalida(
        self, cliente: TestClient, producto_teclado: dict[str, object]
    ) -> None:
        _crear_pedido(cliente)
        _agregar(cliente, 1, 1, 1)
        respuesta = cliente.post("/pedidos/1/enviar")
        assert respuesta.status_code == 409
        assert respuesta.json()["tipo"] == "TransicionInvalida"

    def test_no_se_modifica_un_pedido_confirmado(
        self, cliente: TestClient, producto_teclado: dict[str, object]
    ) -> None:
        _crear_pedido(cliente)
        _agregar(cliente, 1, 1, 1)
        cliente.post("/pedidos/1/confirmar")
        respuesta = cliente.post("/pedidos/1/lineas", json={"producto_id": 1, "cantidad": 1})
        assert respuesta.status_code == 409
        assert respuesta.json()["tipo"] == "TransicionInvalida"


class TestCancelacion:
    def test_cancelar_confirmado_devuelve_stock(
        self, cliente: TestClient, producto_teclado: dict[str, object]
    ) -> None:
        _crear_pedido(cliente)
        _agregar(cliente, 1, 1, 2)
        cliente.post("/pedidos/1/confirmar")
        assert cliente.get("/productos/1").json()["stock"] == 3

        respuesta = cliente.post("/pedidos/1/cancelar")

        assert respuesta.status_code == 200
        assert respuesta.json()["estado"] == "cancelado"
        assert cliente.get("/productos/1").json()["stock"] == 5

    def test_cancelar_dos_veces(self, cliente: TestClient) -> None:
        _crear_pedido(cliente)
        assert cliente.post("/pedidos/1/cancelar").status_code == 200
        respuesta = cliente.post("/pedidos/1/cancelar")
        assert respuesta.status_code == 409
        assert respuesta.json()["tipo"] == "TransicionInvalida"
