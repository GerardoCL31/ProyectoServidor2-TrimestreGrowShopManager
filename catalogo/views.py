from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required, user_passes_test
from django.core.paginator import Paginator
from django.db.models import Q
from .models import Producto, Proveedor
from .forms import ProductoForm, ProveedorForm


def es_empleado(user):
    return user.is_staff or user.groups.filter(name="EMPLEADO").exists()


def producto_list(request):
    productos = Producto.objects.all().order_by("nombre")

    categoria = request.GET.get("categoria")
    orden = request.GET.get("orden")

    if categoria:
        productos = productos.filter(categoria=categoria)

    if orden in ["precio", "-precio", "stock", "-stock", "nombre", "-nombre"]:
        productos = productos.order_by(orden)

    paginator = Paginator(productos, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "catalogo/producto_list.html", {"page_obj": page_obj})


@login_required
@user_passes_test(es_empleado)
def producto_create(request):
    if request.method == "POST":
        form = ProductoForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("producto_list")
    else:
        form = ProductoForm()

    return render(request, "catalogo/producto_form.html", {"form": form})


@login_required
@user_passes_test(es_empleado)
def producto_update(request, pk):
    producto = get_object_or_404(Producto, pk=pk)

    if request.method == "POST":
        form = ProductoForm(request.POST, instance=producto)
        if form.is_valid():
            form.save()
            return redirect("producto_list")
    else:
        form = ProductoForm(instance=producto)

    return render(request, "catalogo/producto_form.html", {"form": form})


@login_required
@user_passes_test(es_empleado)
def proveedor_list(request):
    proveedores = Proveedor.objects.all().order_by("nombre")
    paginator = Paginator(proveedores, 5)
    page_number = request.GET.get("page")
    page_obj = paginator.get_page(page_number)

    return render(request, "catalogo/proveedor_list.html", {"page_obj": page_obj})


@login_required
@user_passes_test(es_empleado)
def proveedor_create(request):
    if request.method == "POST":
        form = ProveedorForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect("proveedor_list")
    else:
        form = ProveedorForm()

    return render(request, "catalogo/proveedor_form.html", {"form": form})
