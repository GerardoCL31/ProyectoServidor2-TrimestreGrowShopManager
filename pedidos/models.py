from django.conf import settings
from django.db import models
from django.core.validators import MinValueValidator
from django.core.exceptions import ValidationError
from catalogo.models import Producto


class Pedido(models.Model):
    class Estado(models.TextChoices):
        CREADO = "CREADO", "Creado"
        PAGADO = "PAGADO", "Pagado"
        ENVIADO = "ENVIADO", "Enviado"
        CANCELADO = "CANCELADO", "Cancelado"

    cliente = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="pedidos")
    estado = models.CharField(max_length=10, choices=Estado.choices, default=Estado.CREADO)
    direccion_envio = models.CharField(max_length=200)
    fecha_creacion = models.DateTimeField(auto_now_add=True)
    total = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def clean(self):
        super().clean()

        if len(self.direccion_envio.strip()) < 10:
            raise ValidationError({"direccion_envio": "La dirección de envío debe tener al menos 10 caracteres."})

        if self.pk:
            anterior = Pedido.objects.get(pk=self.pk)
            if anterior.estado == Pedido.Estado.CANCELADO and self.estado != Pedido.Estado.CANCELADO:
                raise ValidationError({"estado": "Un pedido cancelado no puede cambiar de estado."})
            if anterior.estado == Pedido.Estado.ENVIADO and self.estado == Pedido.Estado.CANCELADO:
                raise ValidationError({"estado": "Un pedido enviado no se puede cancelar."})

        if self.total < 0:
            raise ValidationError({"total": "El total no puede ser negativo."})

    def recalcular_total(self):
        total = sum((linea.subtotal for linea in self.lineas.all()), 0)
        self.total = total
        self.save(update_fields=["total"])

    def __str__(self):
        return f"Pedido #{self.id} - {self.cliente.username} - {self.estado}"


class LineaPedido(models.Model):
    pedido = models.ForeignKey(Pedido, on_delete=models.CASCADE, related_name="lineas")
    producto = models.ForeignKey(Producto, on_delete=models.PROTECT, related_name="lineas_pedido")
    cantidad = models.PositiveIntegerField(validators=[MinValueValidator(1)])
    precio_unitario = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    subtotal = models.DecimalField(max_digits=10, decimal_places=2, default=0)

    def clean(self):
        super().clean()

        if self.cantidad is None or self.precio_unitario is None:
            return

        esperado = self.cantidad * self.precio_unitario
        if self.subtotal != esperado:
            raise ValidationError({"subtotal": "El subtotal no coincide con cantidad x precio unitario."})

        if self.producto_id and self.cantidad > self.producto.stock:
            raise ValidationError({"cantidad": "No hay suficiente stock para esa cantidad."})

    def save(self, *args, **kwargs):
        if not self.precio_unitario:
            self.precio_unitario = self.producto.precio
        self.subtotal = self.cantidad * self.precio_unitario
        super().save(*args, **kwargs)

    def __str__(self):
        return f"{self.producto.nombre} x{self.cantidad}"
