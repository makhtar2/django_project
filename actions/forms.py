# actions/forms.py
from django import forms
from .models import Commande

class CommandeForm(forms.ModelForm):
    """
    Formulaire pour collecter les informations minimales et le choix de l'option.
    """
    class Meta:
        model = Commande
        fields = ['numero_telephone', 'option_commande']
        
        labels = {
            'numero_telephone': 'Votre Numéro de Téléphone (Contact pour le suivi)',
            'option_commande': 'Comment souhaitez-vous continuer ?',
        }