# actions/admin.py

from django.contrib import admin
from django.shortcuts import redirect, get_object_or_404
from django.urls import path, reverse # Importation essentielle pour les URLs de l'admin
from django.utils.safestring import mark_safe 

# Importation de tous les modèles nécessaires
from .models import Action, Commande, PortfolioImage 

# ===================================================================
# 1. Configuration pour le Modèle Action
# ===================================================================
@admin.register(Action)
class ActionAdmin(admin.ModelAdmin):
    """Personnalise l'affichage des Actions dans l'administration."""
    list_display = ('nom', 'prix', 'is_active') 
    list_filter = ('is_active',) 
    search_fields = ('nom', 'description') 

# ===================================================================
# 2. Configuration pour le Modèle Commande (avec Actions personnalisées)
# ===================================================================
@admin.register(Commande)
class CommandeAdmin(admin.ModelAdmin):
    """Personnalise l'affichage et les actions des Commandes."""
    
    list_display = (
        'id_commande', 
        'action_commandee', 
        'montant', 
        'statut_paiement', 
        'option_commande', 
        'date_commande',
        'marquer_paye_action' # Méthode ajoutée pour un bouton rapide
    )
    
    list_filter = ('statut_paiement', 'option_commande', 'action_commandee', 'date_commande')
    readonly_fields = ('date_commande', 'id_commande', 'ref_transaction_wave')
    search_fields = ('id_commande', 'numero_telephone')
    
    # --- Fonction pour créer le bouton de validation (E108 corrigée par l'indentation) ---
    def marquer_paye_action(self, obj):
        """Affiche un bouton pour changer le statut si la commande est PENDING."""
        if obj.statut_paiement == 'PENDING':
            # Utilisation de reverse() pour construire l'URL de l'action
            url = reverse('admin:actions_commande_mark_paid', args=[obj.pk])
            return mark_safe(f'<a class="button" href="{url}">✅ Valider Paiement</a>')
        return "Payé/Annulé"
    
    marquer_paye_action.short_description = "Action rapide"

    # --- Fonction qui exécute l'action de validation ---
    def mark_paid(self, request, pk):
        """Marque une commande spécifique comme 'PAID'."""
        commande = get_object_or_404(Commande, pk=pk)
        commande.statut_paiement = 'PAID'
        commande.save()
        self.message_user(request, f"La commande {commande.id_commande} a été marquée comme Payée.", level='success')
        return redirect('admin:actions_commande_changelist') 
    
    # --- Définition des URLs personnalisées de l'admin ---
    def get_urls(self):
        urls = super().get_urls()
        custom_urls = [
            path('<int:pk>/mark_paid/', self.admin_site.admin_view(self.mark_paid), name='actions_commande_mark_paid'),
        ]
        return custom_urls + urls

# ===================================================================
# 3. Configuration pour le Modèle PortfolioImage (CORRIGÉE)
# ===================================================================
@admin.register(PortfolioImage)
class PortfolioImageAdmin(admin.ModelAdmin):
    """Personnalise l'affichage des images du portfolio."""
    list_display = ('titre', 'ordre', 'is_visible', 'get_image_preview')
    list_editable = ('ordre', 'is_visible')
    
    # CORRECTION : Filtres basés uniquement sur les champs existants dans PortfolioImage (is_visible)
    list_filter = ('is_visible', 'ordre') 
    
    search_fields = ('titre', 'description')
    
    def get_image_preview(self, obj):
        """Affiche un aperçu de l'image dans le tableau de l'administration."""
        if obj.image:
            return mark_safe(f'<img src="{obj.image.url}" width="100" height="auto" />')
        return "Pas d'image"
    
    get_image_preview.short_description = "Aperçu"