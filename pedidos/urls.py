from django.urls import path
from . import views

urlpatterns = [
    path("pedidos/", views.pedido_list, name="pedido_list"),
    path("pedidos/nuevo/", views.pedido_create, name="pedido_create"),
    path("pedidos/<int:pk>/", views.pedido_detail, name="pedido_detail"),
    path("pedidos/<int:pk>/linea/add/", views.linea_add, name="linea_add"),
    path("pedidos/<int:pk>/estado/<str:estado>/", views.pedido_cambiar_estado, name="pedido_cambiar_estado"),
]