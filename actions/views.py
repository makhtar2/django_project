# actions/views.py
from django.shortcuts import render, redirect, get_object_or_404
from django.views.generic import ListView, CreateView
from django.urls import reverse
from django.http import HttpResponseRedirect
from urllib.parse import quote # Pour encoder le message WhatsApp

from .models import Action, Commande
from .forms import CommandeForm

# --- VUES DE BASE (inchangées) ---

class ListeActionsView(ListView):
    """Affiche la liste de toutes les actions Photoshop actives."""
    model = Action
    template_name = 'actions/liste_actions.html'
    context_object_name = 'actions' 
    
    def get_queryset(self):
        return Action.objects.filter(is_active=True).order_by('prix')

# actions/views.py - Modification de la fonction verification_paiement

# ... (les imports et la fonction ListeActionsView restent inchangés) ...

def verification_paiement(request, commande_id):
    """
    Cette vue est la page de confirmation/suivi.
    Elle informe l'utilisateur de la prochaine étape selon l'option choisie.
    """
    commande = get_object_or_404(Commande, id_commande=commande_id)
    
    # Message par défaut
    message = "Votre commande est enregistrée."
    statut_paye = commande.statut_paiement == 'PAID'
    
    # Logique spécifique selon l'option
    if commande.option_commande == 'WHATSAPP':
        message = (
            "✅ Commande enregistrée ! Une discussion WhatsApp a été initiée "
            "avec notre service. Veuillez suivre les instructions sur WhatsApp "
            "pour finaliser le paiement et la livraison de votre action."
        )
        # Assure-toi que la redirection vers WhatsApp se fait AVANT d'arriver ici.
        
    elif commande.option_commande == 'WAVE_LINK':
        if statut_paye:
            message = "✅ Paiement confirmé ! Votre commande est en cours de traitement."
        else:
            message = (
                "⏳ Paiement en attente. Si vous avez déjà payé sur le lien Wave, "
                "notre équipe vérifiera la transaction manuellement sous peu. "
                "En cas de doute, veuillez nous contacter via WhatsApp."
            )
            
    # Vous pouvez ajouter ici la logique de notification interne (email/admin)
    
    return render(request, 'actions/succes_commande.html', {
        'commande': commande,
        'message': message,
        'statut_paye': statut_paye,
        'option_commande': commande.get_option_commande_display() # Afficher le nom de l'option
    })

# ... (CommandeCreateView reste inchangée) ...


# --- Vue de Création et Redirection (mise à jour) ---
class CommandeCreateView(CreateView):
    """
    Gère le formulaire, crée la commande et redirige vers le canal choisi (Wave ou WhatsApp).
    """
    model = Commande
    form_class = CommandeForm
    template_name = 'actions/passer_commande.html' 
    
    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        action_id = self.kwargs.get('pk') 
        context['action'] = get_object_or_404(Action, pk=action_id, is_active=True)
        return context

    def form_valid(self, form):
        action = get_object_or_404(Action, pk=self.kwargs.get('pk'))
        commande = form.save(commit=False)
        commande.action_commandee = action
        commande.montant = action.prix
        commande.statut_paiement = 'PENDING'
        commande.save()

        # --- Variables de Redirection ---
        option_choisie = commande.option_commande
        montant_paye = f"{int(commande.montant)} F CFA"
        
        # *** ⚠️ REMPLACER CES VALEURS PAR LES VÔTRES ! ⚠️ ***
        CODE_MARCHAND_WAVE = "votre-code-marchand-wave" # Votre code ou identifiant unique
        NUMERO_WHATSAPP = "221770000000"              # Votre numéro de contact service client (sans '+')
        
        # --- LOGIQUE DE REDIRECTION ---
        if option_choisie == 'WAVE_LINK':
            
            # Construction du lien Wave simple (à vérifier selon votre intégration)
            # Nous utilisons l'ID de la commande comme référence
            wave_link = (
                f"https://pay.wave.com/m/M_sn_Cd0GylPIGd-V/c/sn/?amount=100."
                f"?amount={commande.montant}"
                f"&currency=XOF"
                f"&ref={commande.id_commande}"
            )
            
            # Rediriger vers la page de vérification après la redirection Wave (même si le paiement n'est pas confirmé automatiquement)
            return HttpResponseRedirect(wave_link) 

        elif option_choisie == 'WHATSAPP':
            
            # Préparation du message personnalisé
            message_whatsapp = (
                f"Bonjour,\n"
                f"Je souhaite commander l'action Photoshop :\n"
                f"- Nom : {action.nom}\n"
                f"- Montant : {montant_paye}\n"
                f"- ID Commande : {commande.id_commande}\n"
                f"Mon numéro de contact : {commande.numero_telephone}\n"
                f"Veuillez m'indiquer la procédure de finalisation."
            )
            
            # Construction du lien WhatsApp
            lien_whatsapp = (
                f"https://wa.me/{221754469097}"
                f"?text={quote(message_whatsapp)}"
            )
            
            # Rediriger vers WhatsApp, puis vers la page de succès de la commande pour information
            return redirect(lien_whatsapp)

        else:
            return redirect('actions:liste')