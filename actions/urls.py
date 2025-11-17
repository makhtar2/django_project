# actions/urls.py
from django.urls import path
from .views import ListeActionsView, CommandeCreateView, verification_paiement

app_name = 'actions'

urlpatterns = [
    path('', ListeActionsView.as_view(), name='liste'),
    path('commander/<int:pk>/', CommandeCreateView.as_view(), name='commander'),
    path('paiement-retour/<uuid:commande_id>/', verification_paiement, name='verification_paiement'),
]