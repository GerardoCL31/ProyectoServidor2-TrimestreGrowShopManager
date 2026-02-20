from django.contrib.auth.decorators import login_required, user_passes_test
from django.db.models import Count, DecimalField, ExpressionWrapper, F, Sum, Value
from django.db.models.functions import Coalesce
from django.shortcuts import render

from catalogo.models import Producto
from pedidos.models import Pedido


def es_empleado(user):
    return user.is_staff or user.groups.filter(name__in=["EMPLEADO", "GERENTE"]).exists()


def home(request):
    return render(request, "core/home.html")


@login_required
@user_passes_test(es_empleado)
def estadisticas(request):
    total_productos = Producto.objects.count()
    stock_total = Producto.objects.aggregate(total=Coalesce(Sum("stock"), 0))["total"]
    valor_inventario = (
        Producto.objects.aggregate(
            total=Coalesce(
                Sum(ExpressionWrapper(F("stock") * F("precio"), output_field=DecimalField(max_digits=14, decimal_places=2))),
                Value(0, output_field=DecimalField(max_digits=14, decimal_places=2)),
            )
        )["total"]
        or 0
    )
    pedidos_totales = Pedido.objects.count()
    ingresos_totales = Pedido.objects.exclude(estado=Pedido.Estado.CANCELADO).aggregate(
        total=Coalesce(
            Sum("total"),
            Value(0, output_field=DecimalField(max_digits=14, decimal_places=2)),
        )
    )["total"]

    categoria_qs = Producto.objects.values("categoria").annotate(total=Count("id")).order_by("categoria")
    estado_qs = Pedido.objects.values("estado").annotate(total=Count("id")).order_by("estado")

    context = {
        "total_productos": total_productos,
        "stock_total": stock_total,
        "valor_inventario": valor_inventario,
        "pedidos_totales": pedidos_totales,
        "ingresos_totales": ingresos_totales,
        "categoria_labels": [item["categoria"] for item in categoria_qs],
        "categoria_values": [item["total"] for item in categoria_qs],
        "estado_labels": [item["estado"] for item in estado_qs],
        "estado_values": [item["total"] for item in estado_qs],
    }

    return render(request, "core/estadisticas.html", context)
