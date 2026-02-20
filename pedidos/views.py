from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from .models import Pedido, LineaPedido
from .forms import PedidoForm, LineaPedidoForm


def es_empleado(user):
    return user.is_staff or user.groups.filter(name__in=["EMPLEADO", "GERENTE"]).exists()


@login_required
def pedido_list(request):
    pedidos = Pedido.objects.filter(cliente=request.user).order_by("-fecha_creacion")
    paginator = Paginator(pedidos, 5)
    page_obj = paginator.get_page(request.GET.get("page"))
    return render(request, "pedidos/pedido_list.html", {"page_obj": page_obj})


@login_required
def pedido_create(request):
    if request.method == "POST":
        form = PedidoForm(request.POST)
        if form.is_valid():
            pedido = form.save(commit=False)
            pedido.cliente = request.user
            pedido.save()
            return redirect("pedido_detail", pk=pedido.pk)
    else:
        form = PedidoForm()
    return render(request, "pedidos/pedido_form.html", {"form": form})


@login_required
def pedido_detail(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)

    if pedido.cliente != request.user and not es_empleado(request.user):
        return redirect("pedido_list")

    lineas = pedido.lineas.select_related("producto").all()
    form = LineaPedidoForm()

    return render(request, "pedidos/pedido_detail.html", {"pedido": pedido, "lineas": lineas, "form": form})


@login_required
def linea_add(request, pk):
    pedido = get_object_or_404(Pedido, pk=pk)
    if pedido.cliente != request.user:
        return redirect("pedido_list")

    if request.method == "POST":
        form = LineaPedidoForm(request.POST)
        if form.is_valid():
            linea = form.save(commit=False)
            linea.pedido = pedido
            linea.precio_unitario = linea.producto.precio
            linea.save()
            pedido.recalcular_total()
    return redirect("pedido_detail", pk=pedido.pk)


@login_required
@user_passes_test(es_empleado)
def pedido_cambiar_estado(request, pk, estado):
    pedido = get_object_or_404(Pedido, pk=pk)
    pedido.estado = estado
    pedido.full_clean()
    pedido.save()
    return redirect("pedido_detail", pk=pedido.pk)