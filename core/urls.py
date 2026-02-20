from django.urls import path

from .views import estadisticas, home

urlpatterns = [
    path("", home, name="home"),
    path("estadisticas/", estadisticas, name="estadisticas"),
]
