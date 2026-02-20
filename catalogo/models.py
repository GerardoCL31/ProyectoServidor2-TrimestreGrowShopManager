from django.db import models
from django.core.validators import MinValueValidator, RegexValidator
from django.core.exceptions import ValidationError


def validar_cif(valor: str):
    import re
    if not re.fullmatch(r"[A-Z]\d{8}", valor.upper()):
        raise ValidationError("El CIF debe tener el formato: 1 letra y 8 números (ej: B12345678).")


def validar_sku(valor: str):
    import re
    if not re.fullmatch(r"[A-Z]{3}\d{6}", valor.upper()):
        raise ValidationError("El SKU debe tener el formato: 3 letras y 6 números (ej: ABC123456).")


class Proveedor(models.Model):
    nombre = models.CharField(max_length=100, unique=True)
    email = models.EmailField()
    telefono = models.CharField(
        max_length=15,
        validators=[
            RegexValidator(
                regex=r"^\+?\d{9,15}$",
                message="El teléfono debe tener entre 9 y 15 dígitos (puede empezar por +)."
            )
        ],
    )
    cif = models.CharField(max_length=9, unique=True, validators=[validar_cif])
    direccion = models.CharField(max_length=200)

    def clean(self):
        super().clean()
        if len(self.direccion.strip()) < 10:
            raise ValidationError({"direccion": "La dirección debe tener al menos 10 caracteres."})

    def __str__(self):
        return self.nombre


class Producto(models.Model):
    class Categoria(models.TextChoices):
        SUSTRATO = "SUSTRATO", "Sustrato"
        NUTRIENTES = "NUTRIENTES", "Nutrientes"
        RIEGO = "RIEGO", "Riego"
        ILUMINACION = "ILUMINACION", "Iluminación"
        MEDICION = "MEDICION", "Medición"
        ACCESORIOS = "ACCESORIOS", "Accesorios"

    nombre = models.CharField(max_length=120, unique=True)
    categoria = models.CharField(max_length=20, choices=Categoria.choices)
    precio = models.DecimalField(max_digits=10, decimal_places=2, validators=[MinValueValidator(0.01)])
    stock = models.PositiveIntegerField()
    sku = models.CharField(max_length=9, unique=True, validators=[validar_sku])
    proveedor = models.ForeignKey(Proveedor, on_delete=models.PROTECT, related_name="productos")
    activo = models.BooleanField(default=True)

    def clean(self):
        super().clean()
        if len(self.nombre.strip()) < 3:
            raise ValidationError({"nombre": "El nombre debe tener al menos 3 caracteres."})
        if self.activo and self.stock == 0:
            raise ValidationError({"stock": "Un producto activo no puede tener stock 0."})

    def __str__(self):
        return f"{self.nombre} ({self.sku})"