from decimal import Decimal

from django.contrib.auth.models import Group, User
from django.test import TestCase
from django.urls import reverse

from catalogo.models import Producto, Proveedor
from pedidos.models import Pedido


class EstadisticasViewTests(TestCase):
    @classmethod
    def setUpTestData(cls):
        group = Group.objects.create(name="EMPLEADO")
        cls.empleado = User.objects.create_user(username="emp_stats", password="pass12345")
        cls.empleado.groups.add(group)

        cls.cliente = User.objects.create_user(username="cli_stats", password="pass12345")

        proveedor = Proveedor.objects.create(
            nombre="Proveedor Stats",
            email="stats@test.com",
            telefono="+34999999999",
            cif="L12345678",
            direccion="Avenida Estadistica 123",
        )
        Producto.objects.create(
            nombre="Producto Stats",
            categoria=Producto.Categoria.SUSTRATO,
            precio=Decimal("20.00"),
            stock=5,
            sku="EFG123456",
            proveedor=proveedor,
            activo=True,
        )
        Pedido.objects.create(
            cliente=cls.cliente,
            direccion_envio="Direccion estadistica 123",
            estado=Pedido.Estado.PAGADO,
            total=Decimal("100.00"),
        )

    def test_estadisticas_anonimo(self):
        response = self.client.get(reverse("estadisticas"))
        self.assertEqual(response.status_code, 302)

    def test_estadisticas_logueado_con_rol(self):
        self.client.login(username="emp_stats", password="pass12345")
        response = self.client.get(reverse("estadisticas"))
        self.assertEqual(response.status_code, 200)
        self.assertContains(response, "Total de productos")
