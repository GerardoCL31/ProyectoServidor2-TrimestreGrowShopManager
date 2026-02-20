from django import forms
from django.core.exceptions import ValidationError

from .models import Pedido, LineaPedido


class PedidoForm(forms.ModelForm):
    class Meta:
        model = Pedido
        fields = ["direccion_envio"]
        error_messages = {
            "direccion_envio": {
                "required": "La direccion de envio es obligatoria.",
                "max_length": "La direccion de envio es demasiado larga.",
                "invalid": "La direccion de envio no tiene un formato valido.",
            }
        }

    def clean_direccion_envio(self):
        direccion = self.cleaned_data.get("direccion_envio", "").strip()
        if len(direccion) < 10:
            raise ValidationError("La direccion de envio debe tener al menos 10 caracteres.")
        return direccion


class LineaPedidoForm(forms.ModelForm):
    class Meta:
        model = LineaPedido
        fields = ["producto", "cantidad"]
        error_messages = {
            "producto": {
                "required": "Debes seleccionar un producto.",
            },
            "cantidad": {
                "required": "La cantidad es obligatoria.",
                "invalid": "La cantidad debe ser un numero.",
            },
        }

    def clean_cantidad(self):
        cantidad = self.cleaned_data.get("cantidad")
        if cantidad is None:
            return cantidad
        if cantidad < 1:
            raise ValidationError("La cantidad minima es 1.")
        return cantidad

    def clean(self):
        cleaned = super().clean()
        producto = cleaned.get("producto")
        cantidad = cleaned.get("cantidad")

        if producto and cantidad and cantidad > producto.stock:
            self.add_error("cantidad", "No hay stock suficiente para esa cantidad.")
        return cleaned
