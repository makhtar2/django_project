# actions/models.py
from django.db import models
import uuid

# --- 1. Modèle pour l'Action (inchangé) ---
class Action(models.Model):
    """Représente une Action Photoshop que l'utilisateur peut commander."""
    
    nom = models.CharField(max_length=100, verbose_name="Nom de l'Action")
    description = models.TextField(verbose_name="Description détaillée")
    prix = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Prix (CFA)")
    is_active = models.BooleanField(default=True, verbose_name="Disponible à la commande")

    class Meta:
        verbose_name = "Action Photoshop"
        verbose_name_plural = "Actions Photoshop"

    def __str__(self):
        return self.nom

# --- 2. Modèle pour la Commande (mis à jour) ---
class Commande(models.Model):
    """Représente une commande passée par un utilisateur."""

    STATUT_CHOICES = [
        ('PENDING', 'En attente de paiement/validation'),
        ('PAID', 'Payé'),
        ('FAILED', 'Échec du paiement'),
    ]
    
    # Choix pour l'option de commande
    OPTION_CHOICES = [
        ('WAVE_LINK', 'Paiement par Lien Wave'),
        ('WHATSAPP', 'Commande par WhatsApp'),
    ]

    id_commande = models.UUIDField(default=uuid.uuid4, unique=True, editable=False, verbose_name="ID de la Commande")
    action_commandee = models.ForeignKey(Action, on_delete=models.CASCADE, verbose_name="Action Commandée")
    montant = models.DecimalField(max_digits=10, decimal_places=2, verbose_name="Montant Total (CFA)")
    date_commande = models.DateTimeField(auto_now_add=True, verbose_name="Date de Commande")
    
    statut_paiement = models.CharField(
        max_length=10,
        choices=STATUT_CHOICES,
        default='PENDING',
        verbose_name="Statut du Paiement"
    )
    
    # Nouveau champ pour l'option choisie
    option_commande = models.CharField(
        max_length=10,
        choices=OPTION_CHOICES,
        default='WAVE_LINK',
        verbose_name="Option de Commande"
    )

    numero_telephone = models.CharField(max_length=15, verbose_name="Numéro de Téléphone Contact")
    ref_transaction_wave = models.CharField(max_length=100, blank=True, null=True, verbose_name="Référence Wave")
    
    class Meta:
        verbose_name = "Commande"
        verbose_name_plural = "Commandes"
        ordering = ['-date_commande']

    def __str__(self):
        return f"Commande #{self.id_commande} - {self.action_commandee.nom}"

        # actions/models.py
# ... (Après le modèle Commande) ...

# --- 3. Modèle pour le Portfolio du Photographe ---
class PortfolioImage(models.Model):
    """Représente une image à afficher dans le portfolio."""
    
    titre = models.CharField(
        max_length=100,
        verbose_name="Titre ou Description Courte"
    )
    # Champ pour télécharger l'image
    image = models.ImageField(
        upload_to='portfolio/', # Les images seront stockées dans media/portfolio/
        verbose_name="Fichier Image"
    )
    description = models.TextField(
        blank=True,
        verbose_name="Description détaillée (optionnel)"
    )
    ordre = models.IntegerField(
        default=0,
        verbose_name="Ordre d'affichage"
    )
    is_visible = models.BooleanField(
        default=True,
        verbose_name="Visible sur le site"
    )
    
    class Meta:
        verbose_name = "Image Portfolio"
        verbose_name_plural = "Images Portfolio"
        ordering = ['ordre', 'titre']

    def __str__(self):
        return self.titre