from django.urls import path
from cocina import views

urlpatterns = [
    path("", views.inicio),
    path("estado", views.estado),
    path("health", views.health),
]
