from django.urls import path
from . import views

urlpatterns = [
    path("productos/", views.producto_list, name="producto_list"),
    path("productos/nuevo/", views.producto_create, name="producto_create"),
    path("productos/<int:pk>/editar/", views.producto_update, name="producto_update"),
    path("proveedores/", views.proveedor_list, name="proveedor_list"),
    path("proveedores/nuevo/", views.proveedor_create, name="proveedor_create"),
]
