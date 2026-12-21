from django.urls import path

from . import views

urlpatterns = [
    path("", views.index, name="index"),
    path("interfaces/", views.interfaces, name="interfaces"),
]
