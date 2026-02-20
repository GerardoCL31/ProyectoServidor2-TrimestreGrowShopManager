from decimal import Decimal

from django.contrib.auth.models import Group, User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from catalogo.models import Producto, Proveedor
from .forms import LineaPedidoForm, PedidoForm
from .models import LineaPedido, Pedido


class PedidosBaseTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.group = Group.objects.create(name="EMPLEADO")
        cls.empleado = User.objects.create_user(username="empleado_p", password="pass12345")
        cls.empleado.groups.add(cls.group)

        cls.cliente = User.objects.create_user(username="cliente_p", password="pass12345")
        cls.otro_cliente = User.objects.create_user(username="cliente_otro", password="pass12345")

        cls.proveedor = Proveedor.objects.create(
            nombre="Proveedor Pedidos",
            email="provped@test.com",
            telefono="+34111111111",
            cif="K12345678",
            direccion="Calle Pedidos 123",
        )

        cls.producto = Producto.objects.create(
            nombre="Producto Pedido",
            categoria=Producto.Categoria.RIEGO,
            precio=Decimal("12.50"),
            stock=20,
            sku="BCD123456",
            proveedor=cls.proveedor,
            activo=True,
        )

        cls.pedido = Pedido.objects.create(
            cliente=cls.cliente,
            direccion_envio="Avenida de envio 123",
            estado=Pedido.Estado.CREADO,
            total=Decimal("0.00"),
        )


class PedidoModelTests(PedidosBaseTestCase):
    def test_pedido_valido(self):
        self.pedido.full_clean()

    def test_direccion_corta_invalida(self):
        pedido = Pedido(cliente=self.cliente, direccion_envio="Corta", total=Decimal("0.00"))
        with self.assertRaises(ValidationError):
            pedido.full_clean()

    def test_total_negativo_invalido(self):
        pedido = Pedido(cliente=self.cliente, direccion_envio="Direccion valida 123", total=Decimal("-1.00"))
        with self.assertRaises(ValidationError):
            pedido.full_clean()

    def test_no_se_puede_reactivar_cancelado(self):
        pedido = Pedido.objects.create(
            cliente=self.cliente,
            direccion_envio="Direccion valida 456",
            estado=Pedido.Estado.CANCELADO,
            total=Decimal("0.00"),
        )
        pedido.estado = Pedido.Estado.CREADO
        with self.assertRaises(ValidationError):
            pedido.full_clean()

    def test_no_se_puede_cancelar_enviado(self):
        pedido = Pedido.objects.create(
            cliente=self.cliente,
            direccion_envio="Direccion valida 789",
            estado=Pedido.Estado.ENVIADO,
            total=Decimal("0.00"),
        )
        pedido.estado = Pedido.Estado.CANCELADO
        with self.assertRaises(ValidationError):
            pedido.full_clean()


class LineaPedidoModelTests(PedidosBaseTestCase):
    def test_linea_valida(self):
        linea = LineaPedido(
            pedido=self.pedido,
            producto=self.producto,
            cantidad=2,
            precio_unitario=Decimal("12.50"),
            subtotal=Decimal("25.00"),
        )
        linea.full_clean()

    def test_cantidad_minima(self):
        linea = LineaPedido(
            pedido=self.pedido,
            producto=self.producto,
            cantidad=0,
            precio_unitario=Decimal("12.50"),
            subtotal=Decimal("0.00"),
        )
        with self.assertRaises(ValidationError):
            linea.full_clean()

    def test_precio_unitario_minimo(self):
        linea = LineaPedido(
            pedido=self.pedido,
            producto=self.producto,
            cantidad=1,
            precio_unitario=Decimal("0.00"),
            subtotal=Decimal("0.00"),
        )
        with self.assertRaises(ValidationError):
            linea.full_clean()

    def test_subtotal_debe_coincidir(self):
        linea = LineaPedido(
            pedido=self.pedido,
            producto=self.producto,
            cantidad=2,
            precio_unitario=Decimal("12.50"),
            subtotal=Decimal("20.00"),
        )
        with self.assertRaises(ValidationError):
            linea.full_clean()

    def test_stock_insuficiente(self):
        linea = LineaPedido(
            pedido=self.pedido,
            producto=self.producto,
            cantidad=999,
            precio_unitario=Decimal("12.50"),
            subtotal=Decimal("12487.50"),
        )
        with self.assertRaises(ValidationError):
            linea.full_clean()


class PedidoFormTests(PedidosBaseTestCase):
    def test_error_required_direccion(self):
        form = PedidoForm(data={})
        self.assertFalse(form.is_valid())
        self.assertIn("obligatoria", form.errors["direccion_envio"][0].lower())

    def test_error_max_length_direccion(self):
        form = PedidoForm(data={"direccion_envio": "x" * 201})
        self.assertFalse(form.is_valid())
        self.assertIn("demasiado larga", form.errors["direccion_envio"][0].lower())

    def test_error_direccion_corta(self):
        form = PedidoForm(data={"direccion_envio": "Corta"})
        self.assertFalse(form.is_valid())
        self.assertIn("al menos 10", form.errors["direccion_envio"][0].lower())

    def test_strip_direccion(self):
        form = PedidoForm(data={"direccion_envio": "   Calle Central 123   "})
        self.assertTrue(form.is_valid())
        self.assertEqual(form.cleaned_data["direccion_envio"], "Calle Central 123")

    def test_formulario_valido(self):
        form = PedidoForm(data={"direccion_envio": "Calle Central 123"})
        self.assertTrue(form.is_valid())


class LineaPedidoFormTests(PedidosBaseTestCase):
    def test_error_required_producto(self):
        form = LineaPedidoForm(data={"cantidad": 1})
        self.assertFalse(form.is_valid())
        self.assertIn("seleccionar", form.errors["producto"][0].lower())

    def test_error_required_cantidad(self):
        form = LineaPedidoForm(data={"producto": self.producto.pk})
        self.assertFalse(form.is_valid())
        self.assertIn("obligatoria", form.errors["cantidad"][0].lower())

    def test_error_cantidad_minima(self):
        form = LineaPedidoForm(data={"producto": self.producto.pk, "cantidad": 0})
        self.assertFalse(form.is_valid())
        self.assertIn("minima", form.errors["cantidad"][0].lower())

    def test_error_stock_insuficiente(self):
        form = LineaPedidoForm(data={"producto": self.producto.pk, "cantidad": 999})
        self.assertFalse(form.is_valid())
        self.assertIn("stock suficiente", form.errors["cantidad"][0].lower())

    def test_formulario_valido(self):
        form = LineaPedidoForm(data={"producto": self.producto.pk, "cantidad": 2})
        self.assertTrue(form.is_valid())


class PedidosViewsTests(PedidosBaseTestCase):
    def test_pedido_list_anonimo(self):
        response = self.client.get(reverse("pedido_list"))
        self.assertEqual(response.status_code, 302)

    def test_pedido_list_logueado(self):
        self.client.login(username="cliente_p", password="pass12345")
        response = self.client.get(reverse("pedido_list"))
        self.assertEqual(response.status_code, 200)

    def test_pedido_create_anonimo(self):
        response = self.client.get(reverse("pedido_create"))
        self.assertEqual(response.status_code, 302)

    def test_pedido_create_logueado(self):
        self.client.login(username="cliente_p", password="pass12345")
        response = self.client.post(reverse("pedido_create"), {"direccion_envio": "Calle Alta 123"})
        self.assertEqual(response.status_code, 302)
        self.assertTrue(Pedido.objects.filter(cliente=self.cliente, direccion_envio="Calle Alta 123").exists())

    def test_pedido_detail_anonimo(self):
        response = self.client.get(reverse("pedido_detail", kwargs={"pk": self.pedido.pk}))
        self.assertEqual(response.status_code, 302)

    def test_pedido_detail_logueado_propietario(self):
        self.client.login(username="cliente_p", password="pass12345")
        response = self.client.get(reverse("pedido_detail", kwargs={"pk": self.pedido.pk}))
        self.assertEqual(response.status_code, 200)

    def test_linea_add_anonimo(self):
        response = self.client.post(
            reverse("linea_add", kwargs={"pk": self.pedido.pk}),
            {
                "producto": self.producto.pk,
                "cantidad": 1,
            },
        )
        self.assertEqual(response.status_code, 302)

    def test_linea_add_logueado_propietario(self):
        self.client.login(username="cliente_p", password="pass12345")
        response = self.client.post(
            reverse("linea_add", kwargs={"pk": self.pedido.pk}),
            {
                "producto": self.producto.pk,
                "cantidad": 2,
            },
        )
        self.assertEqual(response.status_code, 302)
        self.assertTrue(LineaPedido.objects.filter(pedido=self.pedido, producto=self.producto, cantidad=2).exists())

    def test_pedido_cambiar_estado_anonimo(self):
        response = self.client.get(
            reverse("pedido_cambiar_estado", kwargs={"pk": self.pedido.pk, "estado": Pedido.Estado.PAGADO})
        )
        self.assertEqual(response.status_code, 302)

    def test_pedido_cambiar_estado_logueado_con_rol(self):
        self.client.login(username="empleado_p", password="pass12345")
        response = self.client.get(
            reverse("pedido_cambiar_estado", kwargs={"pk": self.pedido.pk, "estado": Pedido.Estado.PAGADO})
        )
        self.assertEqual(response.status_code, 302)
        self.pedido.refresh_from_db()
        self.assertEqual(self.pedido.estado, Pedido.Estado.PAGADO)
