from django.db import models
from django.contrib.auth import get_user_model
from .models import Eleve, Classe, Professeur, Matiere

User = get_user_model()

# ========================================
# MODÈLES POUR LA GESTION DES ABSENCES
# ========================================

# Modèle Absence déplacé vers models.py pour éviter les conflits de migration


class Presence(models.Model):
    """Modèle pour gérer les présences des élèves"""
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='presences')
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='presences')
    professeur = models.ForeignKey(Professeur, on_delete=models.CASCADE, related_name='presences_marquees')
    date_presence = models.DateField(verbose_name="Date de présence")
    heure_arrivee = models.TimeField(verbose_name="Heure d'arrivée", null=True, blank=True)
    statut = models.CharField(max_length=20, choices=[
        ('present', 'Présent'),
        ('retard', 'En retard'),
        ('absent', 'Absent'),
        ('exclu', 'Exclu'),
    ], default='present', verbose_name="Statut")
    commentaire = models.TextField(blank=True, verbose_name="Commentaire")
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Présence"
        verbose_name_plural = "Présences"
        ordering = ['-date_presence', '-date_creation']
        unique_together = ['eleve', 'date_presence', 'professeur']
    
    def __str__(self):
        return f"{self.eleve.nom} {self.eleve.prenom} - {self.date_presence} ({self.get_statut_display()})"


# ========================================
# MODÈLES POUR LES RESSOURCES PÉDAGOGIQUES
# ========================================

class CategorieRessource(models.Model):
    """Catégories pour organiser les ressources pédagogiques"""
    nom = models.CharField(max_length=100, unique=True, verbose_name="Nom de la catégorie")
    description = models.TextField(blank=True, verbose_name="Description")
    couleur = models.CharField(max_length=7, default='#00853E', verbose_name="Couleur")
    icone = models.CharField(max_length=50, default='bi-folder', verbose_name="Icône")
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Catégorie de ressource"
        verbose_name_plural = "Catégories de ressources"
        ordering = ['nom']
    
    def __str__(self):
        return self.nom


class RessourcePedagogique(models.Model):
    """Modèle pour les ressources pédagogiques avancées"""
    titre = models.CharField(max_length=200, verbose_name="Titre")
    description = models.TextField(verbose_name="Description")
    fichier = models.FileField(upload_to='ressources_pedagogiques/%Y/%m/', verbose_name="Fichier")
    categorie = models.ForeignKey(CategorieRessource, on_delete=models.CASCADE, related_name='ressources')
    professeur = models.ForeignKey(Professeur, on_delete=models.CASCADE, related_name='ressources')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='ressources_pedagogiques', null=True, blank=True)
    niveau = models.CharField(max_length=50, choices=[
        ('6eme', '6ème'),
        ('5eme', '5ème'),
        ('4eme', '4ème'),
        ('3eme', '3ème'),
        ('2nde', '2nde'),
        ('1ere', '1ère'),
        ('terminale', 'Terminale'),
        ('tous', 'Tous niveaux'),
    ], default='tous', verbose_name="Niveau")
    mots_cles = models.TextField(blank=True, verbose_name="Mots-clés (séparés par des virgules)")
    version = models.CharField(max_length=20, default='1.0', verbose_name="Version")
    partage_public = models.BooleanField(default=False, verbose_name="Partage public")
    telechargements = models.PositiveIntegerField(default=0, verbose_name="Nombre de téléchargements")
    taille_fichier = models.PositiveIntegerField(null=True, blank=True, verbose_name="Taille du fichier (octets)")
    type_fichier = models.CharField(max_length=50, blank=True, verbose_name="Type de fichier")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    date_derniere_utilisation = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Ressource pédagogique"
        verbose_name_plural = "Ressources pédagogiques"
        ordering = ['-date_creation']
    
    def __str__(self):
        return self.titre
    
    def save(self, *args, **kwargs):
        if self.fichier:
            self.taille_fichier = self.fichier.size
            self.type_fichier = self.fichier.name.split('.')[-1].lower()
        super().save(*args, **kwargs)
    
    @property
    def taille_fichier_humaine(self):
        """Retourne la taille du fichier en format lisible"""
        if not self.taille_fichier:
            return "Inconnu"
        
        taille = self.taille_fichier
        for unit in ['B', 'KB', 'MB', 'GB']:
            if taille < 1024.0:
                return f"{taille:.1f} {unit}"
            taille /= 1024.0
        return f"{taille:.1f} TB"


class PartageRessource(models.Model):
    """Modèle pour gérer le partage de ressources entre professeurs"""
    ressource = models.ForeignKey(RessourcePedagogique, on_delete=models.CASCADE, related_name='partages')
    professeur_destinataire = models.ForeignKey(Professeur, on_delete=models.CASCADE, related_name='ressources_partagees')
    professeur_expediteur = models.ForeignKey(Professeur, on_delete=models.CASCADE, related_name='ressources_envoyees')
    message = models.TextField(blank=True, verbose_name="Message d'accompagnement")
    date_partage = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False, verbose_name="Lu")
    date_lecture = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Partage de ressource"
        verbose_name_plural = "Partages de ressources"
        ordering = ['-date_partage']
        unique_together = ['ressource', 'professeur_destinataire']
    
    def __str__(self):
        return f"{self.ressource.titre} partagé avec {self.professeur_destinataire.nom}"


class VersionRessource(models.Model):
    """Modèle pour gérer les versions des ressources"""
    ressource = models.ForeignKey(RessourcePedagogique, on_delete=models.CASCADE, related_name='versions')
    version = models.CharField(max_length=20, verbose_name="Numéro de version")
    fichier = models.FileField(upload_to='ressources_pedagogiques/versions/%Y/%m/', verbose_name="Fichier")
    changelog = models.TextField(verbose_name="Notes de version")
    professeur = models.ForeignKey(Professeur, on_delete=models.CASCADE, related_name='versions_ressources')
    date_creation = models.DateTimeField(auto_now_add=True)
    est_actuelle = models.BooleanField(default=False, verbose_name="Version actuelle")
    
    class Meta:
        verbose_name = "Version de ressource"
        verbose_name_plural = "Versions de ressources"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.ressource.titre} v{self.version}"
