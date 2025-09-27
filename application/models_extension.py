# Modèles supplémentaires pour les fonctionnalités du dashboard
from django.db import models
from django.contrib.auth.models import User
from .models import Eleve, Matiere, Trimestre, AnneeScolaire, Classe, Professeur


class CarnetNote(models.Model):
    """Modèle pour le carnet de notes des élèves"""
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='carnets')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE)
    trimestre = models.ForeignKey(Trimestre, on_delete=models.CASCADE)
    note_controle = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    note_composition = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    note_finale = models.DecimalField(max_digits=4, decimal_places=2, null=True, blank=True)
    appreciation = models.TextField(blank=True)
    complet = models.BooleanField(default=False)
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ['eleve', 'matiere', 'trimestre']
        verbose_name = "Carnet de note"
        verbose_name_plural = "Carnets de notes"

    def __str__(self):
        return f"Carnet {self.eleve.nom_complet} - {self.matiere.nom}"


class HistoriqueScolaire(models.Model):
    """Modèle pour l'historique scolaire des élèves"""
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='historique')
    annee_scolaire = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE)
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE)
    statut = models.CharField(max_length=20, choices=[
        ('inscrit', 'Inscrit'),
        ('redoublant', 'Redoublant'),
        ('change_classe', 'Changement de classe'),
        ('abandon', 'Abandon'),
        ('transfert', 'Transfert')
    ])
    motif = models.TextField(blank=True)
    date_modification = models.DateTimeField(auto_now=True)
    modifie_par = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)

    class Meta:
        verbose_name = "Historique scolaire"
        verbose_name_plural = "Historiques scolaires"

    def __str__(self):
        return f"Historique {self.eleve.nom_complet} - {self.annee_scolaire}"


class Examen(models.Model):
    """Modèle pour les examens"""
    nom = models.CharField(max_length=200)
    type_examen = models.CharField(max_length=50, choices=[
        ('controle', 'Contrôle'),
        ('composition', 'Composition'),
        ('examen_final', 'Examen final'),
        ('rattrapage', 'Rattrapage')
    ])
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE)
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE)
    date_examen = models.DateTimeField()
    duree_minutes = models.PositiveIntegerField(default=120)
    coefficient = models.DecimalField(max_digits=3, decimal_places=1, default=1.0)
    salle = models.CharField(max_length=100, blank=True)
    surveillant = models.ForeignKey(Professeur, on_delete=models.SET_NULL, null=True, blank=True)
    actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Examen"
        verbose_name_plural = "Examens"

    def __str__(self):
        return f"{self.nom} - {self.matiere.nom}"


# Le modèle Sanction existe déjà dans models.py


class Activite(models.Model):
    """Modèle pour les activités scolaires"""
    nom = models.CharField(max_length=200)
    description = models.TextField()
    type_activite = models.CharField(max_length=50, choices=[
        ('sportive', 'Sportive'),
        ('culturelle', 'Culturelle'),
        ('scientifique', 'Scientifique'),
        ('artistique', 'Artistique'),
        ('sociale', 'Sociale')
    ])
    responsable = models.ForeignKey(Professeur, on_delete=models.SET_NULL, null=True, blank=True)
    date_activite = models.DateField()
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    lieu = models.CharField(max_length=200)
    participants_max = models.PositiveIntegerField(default=30)
    cout_participant = models.DecimalField(max_digits=8, decimal_places=2, default=0)
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Activité"
        verbose_name_plural = "Activités"

    def __str__(self):
        return f"{self.nom} - {self.date_activite}"


class Sortie(models.Model):
    """Modèle pour les sorties scolaires"""
    nom = models.CharField(max_length=200)
    destination = models.CharField(max_length=200)
    description = models.TextField()
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE)
    accompagnateurs = models.ManyToManyField(Professeur, blank=True)
    date_sortie = models.DateField()
    heure_depart = models.TimeField()
    heure_retour = models.TimeField()
    cout_total = models.DecimalField(max_digits=8, decimal_places=2)
    transport = models.CharField(max_length=100, blank=True)
    autorisation_parents = models.BooleanField(default=False)
    date_autorisation = models.DateField(null=True, blank=True)
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "Sortie"
        verbose_name_plural = "Sorties"

    def __str__(self):
        return f"{self.nom} - {self.destination}"