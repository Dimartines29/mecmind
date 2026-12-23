from django.urls import path
from django.views.static import serve

from . import views
from .settings import PASTA

urlpatterns = [
    path('', views.quadro, name='quadro'),
    path('card/<int:cid>/', views.card, name='card'),
    path('anexo/<int:aid>/', views.anexo, name='anexo'),
    path('api/mover/', views.mover, name='mover'),
    path('static/<path:path>', serve, {'document_root': PASTA / 'static'}),
]
