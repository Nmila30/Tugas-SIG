from django.urls import path
from . import views, view_peta

urlpatterns = [
    path('', views.peta_indonesia, name='peta_indonesia'),
    path('petadua/', view_peta.petadua, name='petadua'),
]