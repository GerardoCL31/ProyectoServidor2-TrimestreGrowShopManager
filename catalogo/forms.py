from django import forms
from django.core.exceptions import ValidationError
from .models import Proveedor, Producto


class ProveedorForm(forms.ModelForm):
    class Meta:
        model = Proveedor
        fields = ["nombre", "email", "telefono", "cif", "direccion"]
        error_messages = {
            "nombre": {
                "required": "El nombre del proveedor es obligatorio.",
                "unique": "Ya existe un proveedor con ese nombre.",
                "max_length": "El nombre es demasiado largo.",
            },
            "email": {
                "required": "El email es obligatorio.",
                "invalid": "Introduce un email válido (ej: proveedor@tienda.com).",
            },
            "telefono": {
                "required": "El teléfono es obligatorio.",
                "invalid": "El teléfono no tiene un formato válido.",
            },
            "cif": {
                "required": "El CIF es obligatorio.",
                "unique": "Ya existe un proveedor con ese CIF.",
            },
            "direccion": {
                "required": "La dirección es obligatoria.",
                "max_length": "La dirección es demasiado larga.",
            },
        }

    def clean_direccion(self):
        direccion = self.cleaned_data.get("direccion", "").strip()
        if len(direccion) < 10:
            raise ValidationError("La dirección debe tener al menos 10 caracteres.")
        return direccion


class ProductoForm(forms.ModelForm):
    class Meta:
        model = Producto
        fields = ["nombre", "categoria", "precio", "stock", "sku", "proveedor", "activo"]
        error_messages = {
            "nombre": {
                "required": "El nombre del producto es obligatorio.",
                "unique": "Ya existe un producto con ese nombre.",
            },
            "precio": {
                "required": "El precio es obligatorio.",
                "invalid": "Introduce un precio válido.",
            },
            "stock": {
                "required": "El stock es obligatorio.",
                "invalid": "El stock debe ser un número.",
            },
            "sku": {
                "required": "El SKU es obligatorio.",
                "unique": "Ya existe un producto con ese SKU.",
            },
            "proveedor": {
                "required": "Debes seleccionar un proveedor.",
            },
        }

    def clean_nombre(self):
        nombre = self.cleaned_data.get("nombre", "").strip()
        if len(nombre) < 3:
            raise ValidationError("El nombre debe tener al menos 3 caracteres.")
        return nombre

    def clean(self):
        cleaned = super().clean()
        activo = cleaned.get("activo")
        stock = cleaned.get("stock")

        
        if activo and stock == 0:
            self.add_error("stock", "Si el producto está activo, no puede tener stock 0.")
        return cleaned