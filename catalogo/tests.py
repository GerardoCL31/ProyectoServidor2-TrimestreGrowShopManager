from decimal import Decimal

from django.contrib.auth.models import Group, User
from django.core.exceptions import ValidationError
from django.test import TestCase
from django.urls import reverse

from .forms import ProductoForm, ProveedorForm
from .models import Producto, Proveedor


class CatalogoBaseTestCase(TestCase):
    @classmethod
    def setUpTestData(cls):
        cls.group = Group.objects.create(name="EMPLEADO")
        cls.staff_user = User.objects.create_user(username="empleado", password="pass12345")
        cls.staff_user.groups.add(cls.group)
        cls.normal_user = User.objects.create_user(username="cliente", password="pass12345")

        cls.proveedor = Proveedor.objects.create(
            nombre="Proveedor Uno",
            email="prov1@test.com",
            telefono="+34123456789",
            cif="B12345678",
            direccion="Calle Mayor 123",
        )

        cls.producto = Producto.objects.create(
            nombre="Sustrato Pro",
            categoria=Producto.Categoria.SUSTRATO,
            precio=Decimal("10.00"),
            stock=10,
            sku="ABC123456",
            proveedor=cls.proveedor,
            activo=True,
        )


class ProveedorModelTests(CatalogoBaseTestCase):
    def test_proveedor_valido(self):
        self.proveedor.full_clean()

    def test_cif_invalido_lanza_error(self):
        proveedor = Proveedor(
            nombre="Proveedor Dos",
            email="prov2@test.com",
            telefono="+34123456780",
            cif="123",
            direccion="Calle Larga 123",
        )
        with self.assertRaises(ValidationError):
            proveedor.full_clean()

    def test_telefono_invalido_lanza_error(self):
        proveedor = Proveedor(
            nombre="Proveedor Tres",
            email="prov3@test.com",
            telefono="abcd",
            cif="C12345678",
            direccion="Avenida Siempre Viva 742",
        )
        with self.assertRaises(ValidationError):
            proveedor.full_clean()

    def test_direccion_corta_lanza_error(self):
        proveedor = Proveedor(
            nombre="Proveedor Cuatro",
            email="prov4@test.com",
            telefono="+34123456781",
            cif="D12345678",
            direccion="Corta",
        )
        with self.assertRaises(ValidationError):
            proveedor.full_clean()

    def test_nombre_unico(self):
        proveedor = Proveedor(
            nombre="Proveedor Uno",
            email="prov5@test.com",
            telefono="+34123456782",
            cif="E12345678",
            direccion="Calle Real 1234",
        )
        with self.assertRaises(ValidationError):
            proveedor.full_clean()


class ProductoModelTests(CatalogoBaseTestCase):
    def test_producto_valido(self):
        self.producto.full_clean()

    def test_precio_minimo(self):
        producto = Producto(
            nombre="Nutriente A",
            categoria=Producto.Categoria.NUTRIENTES,
            precio=Decimal("0.00"),
            stock=1,
            sku="DEF123456",
            proveedor=self.proveedor,
            activo=True,
        )
        with self.assertRaises(ValidationError):
            producto.full_clean()

    def test_sku_invalido(self):
        producto = Producto(
            nombre="Nutriente B",
            categoria=Producto.Categoria.NUTRIENTES,
            precio=Decimal("9.99"),
            stock=1,
            sku="SKU",
            proveedor=self.proveedor,
            activo=True,
        )
        with self.assertRaises(ValidationError):
            producto.full_clean()

    def test_nombre_corto(self):
        producto = Producto(
            nombre="Ab",
            categoria=Producto.Categoria.RIEGO,
            precio=Decimal("9.99"),
            stock=1,
            sku="GHI123456",
            proveedor=self.proveedor,
            activo=True,
        )
        with self.assertRaises(ValidationError):
            producto.full_clean()

    def test_activo_sin_stock(self):
        producto = Producto(
            nombre="Producto Sin Stock",
            categoria=Producto.Categoria.RIEGO,
            precio=Decimal("9.99"),
            stock=0,
            sku="JKL123456",
            proveedor=self.proveedor,
            activo=True,
        )
        with self.assertRaises(ValidationError):
            producto.full_clean()


class ProveedorFormTests(CatalogoBaseTestCase):
    def test_error_required_nombre(self):
        form = ProveedorForm(
            data={
                "email": "x@test.com",
                "telefono": "+34123456783",
                "cif": "F12345678",
                "direccion": "Calle de prueba 123",
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("obligatorio", form.errors["nombre"][0].lower())

    def test_error_email_invalido(self):
        form = ProveedorForm(
            data={
                "nombre": "Proveedor X",
                "email": "email-invalido",
                "telefono": "+34123456784",
                "cif": "G12345678",
                "direccion": "Calle de prueba 123",
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("email", form.errors["email"][0].lower())

    def test_error_telefono_invalido(self):
        form = ProveedorForm(
            data={
                "nombre": "Proveedor X",
                "email": "x@test.com",
                "telefono": "abc",
                "cif": "H12345678",
                "direccion": "Calle de prueba 123",
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("formato", form.errors["telefono"][0].lower())

    def test_error_direccion_corta(self):
        form = ProveedorForm(
            data={
                "nombre": "Proveedor X",
                "email": "x@test.com",
                "telefono": "+34123456785",
                "cif": "I12345678",
                "direccion": "Corta",
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("al menos 10", form.errors["direccion"][0].lower())

    def test_formulario_valido(self):
        form = ProveedorForm(
            data={
                "nombre": "Proveedor Nuevo",
                "email": "nuevo@test.com",
                "telefono": "+34123456786",
                "cif": "J12345678",
                "direccion": "Calle de prueba 123",
            }
        )
        self.assertTrue(form.is_valid())


class ProductoFormTests(CatalogoBaseTestCase):
    def test_error_required_nombre(self):
        form = ProductoForm(
            data={
                "categoria": Producto.Categoria.SUSTRATO,
                "precio": "10.00",
                "stock": 2,
                "sku": "MNO123456",
                "proveedor": self.proveedor.pk,
                "activo": True,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("obligatorio", form.errors["nombre"][0].lower())

    def test_error_unique_nombre(self):
        form = ProductoForm(
            data={
                "nombre": "Sustrato Pro",
                "categoria": Producto.Categoria.SUSTRATO,
                "precio": "10.00",
                "stock": 2,
                "sku": "PQR123456",
                "proveedor": self.proveedor.pk,
                "activo": True,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("existe", form.errors["nombre"][0].lower())

    def test_error_nombre_corto(self):
        form = ProductoForm(
            data={
                "nombre": "Ab",
                "categoria": Producto.Categoria.SUSTRATO,
                "precio": "10.00",
                "stock": 2,
                "sku": "STU123456",
                "proveedor": self.proveedor.pk,
                "activo": True,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("al menos 3", form.errors["nombre"][0].lower())

    def test_error_activo_stock_cero(self):
        form = ProductoForm(
            data={
                "nombre": "Producto Nuevo",
                "categoria": Producto.Categoria.SUSTRATO,
                "precio": "10.00",
                "stock": 0,
                "sku": "VWX123456",
                "proveedor": self.proveedor.pk,
                "activo": True,
            }
        )
        self.assertFalse(form.is_valid())
        self.assertIn("stock 0", form.errors["stock"][0].lower())

    def test_formulario_valido(self):
        form = ProductoForm(
            data={
                "nombre": "Producto Correcto",
                "categoria": Producto.Categoria.SUSTRATO,
                "precio": "10.00",
                "stock": 3,
                "sku": "YZA123456",
                "proveedor": self.proveedor.pk,
                "activo": True,
            }
        )
        self.assertTrue(form.is_valid())


class CatalogoViewsTests(CatalogoBaseTestCase):
    def test_producto_list_anonimo(self):
        response = self.client.get(reverse("producto_list"))
        self.assertEqual(response.status_code, 200)

    def test_producto_list_logueado(self):
        self.client.login(username="empleado", password="pass12345")
        response = self.client.get(reverse("producto_list"))
        self.assertEqual(response.status_code, 200)

    def test_producto_create_anonimo(self):
        response = self.client.get(reverse("producto_create"))
        self.assertEqual(response.status_code, 302)

    def test_producto_create_logueado_con_rol(self):
        self.client.login(username="empleado", password="pass12345")
        response = self.client.get(reverse("producto_create"))
        self.assertEqual(response.status_code, 200)

    def test_producto_update_anonimo(self):
        response = self.client.get(reverse("producto_update", kwargs={"pk": self.producto.pk}))
        self.assertEqual(response.status_code, 302)

    def test_producto_update_logueado_con_rol(self):
        self.client.login(username="empleado", password="pass12345")
        response = self.client.get(reverse("producto_update", kwargs={"pk": self.producto.pk}))
        self.assertEqual(response.status_code, 200)

    def test_proveedor_list_anonimo(self):
        response = self.client.get(reverse("proveedor_list"))
        self.assertEqual(response.status_code, 302)

    def test_proveedor_list_logueado_con_rol(self):
        self.client.login(username="empleado", password="pass12345")
        response = self.client.get(reverse("proveedor_list"))
        self.assertEqual(response.status_code, 200)

    def test_proveedor_create_anonimo(self):
        response = self.client.get(reverse("proveedor_create"))
        self.assertEqual(response.status_code, 302)

    def test_proveedor_create_logueado_con_rol(self):
        self.client.login(username="empleado", password="pass12345")
        response = self.client.get(reverse("proveedor_create"))
        self.assertEqual(response.status_code, 200)
