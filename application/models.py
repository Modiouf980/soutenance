from django.db import models
from django.contrib.auth.models import User
from django.core.validators import MinValueValidator, MaxValueValidator
from django.utils import timezone
from django.core.exceptions import ValidationError
import secrets


class AnneeScolaire(models.Model):
    """Modèle pour les années scolaires"""
    libelle = models.CharField(max_length=20, unique=True)  # Ex: 2024-2025
    date_debut = models.DateField()
    date_fin = models.DateField()
    active = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Année scolaire"
        verbose_name_plural = "Années scolaires"
        ordering = ['-date_debut']
    
    def __str__(self):
        return self.libelle
    
    def clean(self):
        if self.date_debut >= self.date_fin:
            raise ValidationError("La date de début doit être antérieure à la date de fin")
    
    def save(self, *args, **kwargs):
        if self.active:
            # S'assurer qu'une seule année scolaire est active
            AnneeScolaire.objects.filter(active=True).exclude(pk=self.pk).update(active=False)
        super().save(*args, **kwargs)


class Trimestre(models.Model):
    """Modèle pour les trimestres"""
    NUMERO_CHOICES = [
        (1, 'Premier trimestre'),
        (2, 'Deuxième trimestre'),
        (3, 'Troisième trimestre'),
    ]
    
    annee_scolaire = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, related_name='trimestres')
    numero = models.PositiveIntegerField(choices=NUMERO_CHOICES)
    date_debut = models.DateField()
    date_fin = models.DateField()
    actif = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Trimestre"
        verbose_name_plural = "Trimestres"
        unique_together = ['annee_scolaire', 'numero']
        ordering = ['annee_scolaire', 'numero']
    
    def __str__(self):
        return f"{self.get_numero_display()} - {self.annee_scolaire.libelle}"
    
    def clean(self):
        if self.date_debut >= self.date_fin:
            raise ValidationError("La date de début doit être antérieure à la date de fin")


class Filiere(models.Model):
    """Modèle pour les filières (Scientifique, Littéraire, etc.)"""
    nom = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True, null=True)
    code = models.CharField(max_length=10, unique=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Filière"
        verbose_name_plural = "Filières"
        ordering = ['nom']
    
    def __str__(self):
        return self.nom


class Matiere(models.Model):
    """Modèle pour les matières enseignées"""
    nom = models.CharField(max_length=100, unique=True)
    code = models.CharField(max_length=10, unique=True)
    coefficient = models.DecimalField(max_digits=3, decimal_places=1, default=1.0)
    description = models.TextField(blank=True)
    niveau_minimum = models.CharField(max_length=20, blank=True)
    niveau_maximum = models.CharField(max_length=20, blank=True)
    active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Matière"
        verbose_name_plural = "Matières"
        ordering = ['nom']
    
    def __str__(self):
        return self.nom


class Classe(models.Model):
    """Modèle pour les classes"""
    NIVEAUX_CHOICES = [
        ('6eme', '6ème'),
        ('5eme', '5ème'),
        ('4eme', '4ème'),
        ('3eme', '3ème'),
        ('2nde', '2nde'),
        ('1ere', '1ère'),
        ('terminale', 'Terminale'),
    ]
    
    nom = models.CharField(max_length=50, unique=True)
    niveau = models.CharField(max_length=20, choices=NIVEAUX_CHOICES)
    filiere = models.ForeignKey(Filiere, on_delete=models.CASCADE, null=True, blank=True, related_name='classes')
    effectif_max = models.PositiveIntegerField(default=40)
    salle = models.CharField(max_length=50, blank=True)
    professeur_principal = models.ForeignKey('Professeur', on_delete=models.SET_NULL, null=True, blank=True, related_name='classes_principales')
    professeurs = models.ManyToManyField('Professeur', related_name='classes', blank=True)
    annee_scolaire = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, related_name='classes', null=True, blank=True)
    description = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    active = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Classe"
        verbose_name_plural = "Classes"
        ordering = ['niveau', 'nom']
    
    def __str__(self):
        return f"{self.nom} ({self.get_niveau_display()})"
    
    @property
    def nombre_eleves(self):
        return self.eleves.count()
    
    @property
    def taux_remplissage(self):
        if self.effectif_max == 0:
            return 0
        return (self.nombre_eleves / self.effectif_max) * 100
    
    @property
    def effectif_actuel(self):
        return self.eleves.filter(actif=True).count()


class Utilisateur(models.Model):
    """Modèle de base pour tous les utilisateurs du système"""
    TYPE_CHOICES = [
        ('admin', 'Administrateur'),
        ('comptable', 'Comptable'),
        ('eleve', 'Élève'),
    ]
    
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100, blank=True)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True)
    type_utilisateur = models.CharField(max_length=20, choices=TYPE_CHOICES)
    actif = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Utilisateur"
        verbose_name_plural = "Utilisateurs"
        ordering = ['nom', 'prenom']
    
    def __str__(self):
        return f"{self.nom} {self.prenom}"
    
    @property
    def nom_complet(self):
        return f"{self.nom} {self.prenom}".strip()






# Modèle Comptable supprimé car dupliqué - voir plus bas dans le fichier


class Eleve(Utilisateur):
    """Modèle pour les élèves"""
    classe = models.ForeignKey(Classe, on_delete=models.SET_NULL, null=True, blank=True, related_name='eleves')
    filiere = models.ForeignKey(Filiere, on_delete=models.CASCADE, related_name='eleves')
    date_naissance = models.DateField(null=True, blank=True)
    lieu_naissance = models.CharField(max_length=100, blank=True)
    adresse = models.TextField(blank=True)
    telephone_parent = models.CharField(max_length=20, blank=True)
    nom_parent = models.CharField(max_length=200, blank=True)
    qr_token = models.CharField(max_length=255, unique=True, null=True, blank=True)
    date_inscription = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Élève"
        verbose_name_plural = "Élèves"
    
    def save(self, *args, **kwargs):
        if not self.qr_token:
            self.qr_token = secrets.token_urlsafe(32)
        super().save(*args, **kwargs)


class Cours(models.Model):
    """Modèle pour les cours"""
    STATUT_CHOICES = [
        ('prevu', 'Prévu'),
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
        ('reporte', 'Reporté'),
        ('annule', 'Annulé'),
    ]

    titre = models.CharField(max_length=200)
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='cours')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='cours')

    date_cours = models.DateField()
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    contenu = models.TextField(blank=True)
    fichier = models.FileField(upload_to='cours/', blank=True)
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='prevu')
    
    class Meta:
        verbose_name = "Cours"
        verbose_name_plural = "Cours"
        ordering = ['-date_cours', '-heure_debut']

    def __str__(self):
        return f"{self.titre} - {self.classe} - {self.date_cours}"


class EmploiDuTemps(models.Model):
    """Modèle pour l'emploi du temps"""
    JOURS_CHOICES = [
        ('lundi', 'Lundi'),
        ('mardi', 'Mardi'),
        ('mercredi', 'Mercredi'),
        ('jeudi', 'Jeudi'),
        ('vendredi', 'Vendredi'),
        ('samedi', 'Samedi'),
    ]
    
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='emploi_du_temps')
    jour = models.CharField(max_length=10, choices=JOURS_CHOICES)
    heure_debut = models.TimeField()
    heure_fin = models.TimeField()
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE)

    salle = models.CharField(max_length=50, blank=True)
    
    class Meta:
        verbose_name = "Emploi du temps"
        verbose_name_plural = "Emplois du temps"
        unique_together = ['classe', 'jour', 'heure_debut']
        ordering = ['classe', 'jour', 'heure_debut']
    
    def __str__(self):
        return f"{self.classe} - {self.jour} {self.heure_debut}-{self.heure_fin} - {self.matiere}"


class Evaluation(models.Model):
    """Modèle pour les évaluations"""
    TYPES_CHOICES = [
        ('devoir', 'Devoir'),
        ('composition', 'Composition'),
        ('controle', 'Contrôle continu'),
        ('examen', 'Examen'),
    ]
    
    titre = models.CharField(max_length=200)
    type_evaluation = models.CharField(max_length=20, choices=TYPES_CHOICES)
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='evaluations')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='evaluations')

    date_evaluation = models.DateField()
    duree = models.DurationField()
    bareme = models.DecimalField(max_digits=5, decimal_places=2, default=20.00)
    coefficient = models.DecimalField(max_digits=3, decimal_places=1, default=1.0)
    
    class Meta:
        verbose_name = "Évaluation"
        verbose_name_plural = "Évaluations"
        ordering = ['-date_evaluation']
    
    def __str__(self):
        return f"{self.titre} - {self.classe} - {self.matiere}"


class Note(models.Model):
    """Modèle pour les notes"""
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='notes')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='notes')
    evaluation = models.ForeignKey(Evaluation, on_delete=models.CASCADE, null=True, blank=True, related_name='notes')
    note = models.DecimalField(max_digits=4, decimal_places=2, validators=[
        MinValueValidator(0),
        MaxValueValidator(20)
    ])
    bareme = models.DecimalField(max_digits=4, decimal_places=2, default=20.00)
    coefficient = models.DecimalField(max_digits=3, decimal_places=1, default=1.0)
    date_evaluation = models.DateField()
    commentaire = models.TextField(blank=True)
    trimestre = models.ForeignKey(Trimestre, on_delete=models.CASCADE, related_name='notes')
    
    class Meta:
        verbose_name = "Note"
        verbose_name_plural = "Notes"
        ordering = ['-date_evaluation']
    
    def __str__(self):
        return f"{self.eleve} - {self.matiere} - {self.note}/{self.bareme}"
    
    @property
    def note_sur_20(self):
        """Convertit la note sur 20"""
        return (self.note * 20) / self.bareme


class Bulletin(models.Model):
    """Modèle pour les bulletins de notes"""
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='bulletins')
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE)
    trimestre = models.ForeignKey(Trimestre, on_delete=models.CASCADE, related_name='bulletins')
    moyenne_generale = models.DecimalField(max_digits=4, decimal_places=2, default=0)
    rang = models.PositiveIntegerField(null=True, blank=True)
    effectif_classe = models.PositiveIntegerField(default=0)
    appreciation_generale = models.TextField(blank=True)
    date_conseil_classe = models.DateField(null=True, blank=True)
    decision_conseil = models.CharField(max_length=200, blank=True)
    genere = models.BooleanField(default=False)
    date_generation = models.DateTimeField(null=True, blank=True)
    fichier_pdf = models.FileField(upload_to='bulletins/', blank=True)
    
    class Meta:
        verbose_name = "Bulletin"
        verbose_name_plural = "Bulletins"
        unique_together = ['eleve', 'trimestre']
        ordering = ['-trimestre', 'rang']
    
    def __str__(self):
        return f"Bulletin {self.eleve} - {self.trimestre}"


class NoteBulletin(models.Model):
    """Modèle pour les notes dans un bulletin"""
    bulletin = models.ForeignKey(Bulletin, on_delete=models.CASCADE, related_name='notes')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE)

    moyenne = models.DecimalField(max_digits=4, decimal_places=2)
    coefficient = models.DecimalField(max_digits=3, decimal_places=1, default=1.0)
    rang = models.PositiveIntegerField(null=True, blank=True)
    appreciation = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Note de bulletin"
        verbose_name_plural = "Notes de bulletin"
        unique_together = ['bulletin', 'matiere']
    
    def __str__(self):
        return f"{self.bulletin.eleve} - {self.matiere} - {self.moyenne}"


class Absence(models.Model):
    """Modèle pour gérer les absences des élèves"""
    TYPES_CHOICES = [
        ('maladie', 'Maladie'),
        ('famille', 'Raison familiale'),
        ('transport', 'Problème de transport'),
        ('non_justifiee', 'Non justifiée'),
        ('autre', 'Autre'),
    ]
    
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='absences')
    cours = models.ForeignKey(Cours, on_delete=models.CASCADE, null=True, blank=True, related_name='absences')
    date_absence = models.DateField()
    type_absence = models.CharField(max_length=20, choices=TYPES_CHOICES)
    justifiee = models.BooleanField(default=False)
    motif = models.TextField(blank=True)
    justificatif = models.FileField(upload_to='justificatifs_absences/', blank=True)
    date_saisie = models.DateTimeField(auto_now_add=True)

    
    class Meta:
        verbose_name = "Absence"
        verbose_name_plural = "Absences"
        unique_together = ['eleve', 'date_absence', 'cours']
        ordering = ['-date_absence']
    
    def __str__(self):
        return f"{self.eleve} - {self.date_absence} - {self.get_type_absence_display()}"


class Sanction(models.Model):
    """Modèle pour les sanctions disciplinaires"""
    TYPES_CHOICES = [
        ('avertissement', 'Avertissement'),
        ('blame', 'Blâme'),
        ('exclusion_cours', 'Exclusion de cours'),
        ('exclusion_temporaire', 'Exclusion temporaire'),
        ('exclusion_definitive', 'Exclusion définitive'),
        ('travaux_interet', 'Travaux d\'intérêt général'),
        ('autre', 'Autre'),
    ]
    
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='sanctions')
    type_sanction = models.CharField(max_length=30, choices=TYPES_CHOICES)
    motif = models.TextField()
    description_faits = models.TextField()
    date_faits = models.DateField()
    date_sanction = models.DateField(auto_now_add=True)
    duree = models.PositiveIntegerField(null=True, blank=True, help_text="Durée en jours")
    prononcee_par = models.ForeignKey('Admin', on_delete=models.SET_NULL, null=True, related_name='sanctions_prononcees')
    notifiee_parents = models.BooleanField(default=False)
    date_notification = models.DateField(null=True, blank=True)
    executee = models.BooleanField(default=False)
    observations = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Sanction"
        verbose_name_plural = "Sanctions"
        ordering = ['-date_sanction']
    
    def __str__(self):
        return f"{self.eleve} - {self.get_type_sanction_display()} - {self.date_sanction}"


# Modèles pour la gestion financière
class Budget(models.Model):
    """Modèle pour la gestion du budget"""
    TYPES_CHOICES = [
        ('recette', 'Recette'),
        ('depense', 'Dépense'),
    ]
    
    libelle = models.CharField(max_length=200)
    type_budget = models.CharField(max_length=10, choices=TYPES_CHOICES)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    date_prevue = models.DateField()
    date_realisation = models.DateField(null=True, blank=True)
    description = models.TextField(blank=True)
    realise = models.BooleanField(default=False)
    annee_scolaire = models.ForeignKey(AnneeScolaire, on_delete=models.CASCADE, related_name='budgets')
    
    class Meta:
        verbose_name = "Budget"
        verbose_name_plural = "Budgets"
        ordering = ['-date_prevue']
    
    def __str__(self):
        return f"{self.libelle} - {self.montant} FCFA"



class Depense(models.Model):
    """Modèle pour les dépenses"""
    CATEGORIES_CHOICES = [
        ('fournitures', 'Fournitures'),
        ('maintenance', 'Maintenance'),
        ('salaires', 'Salaires'),
        ('utilities', 'Services publics'),
        ('transport', 'Transport'),
        ('equipement', 'Équipement'),
        ('autre', 'Autre'),
    ]
    
    libelle = models.CharField(max_length=200)
    categorie = models.CharField(max_length=20, choices=CATEGORIES_CHOICES)
    montant = models.DecimalField(max_digits=12, decimal_places=2)
    date = models.DateField()
    fournisseur = models.CharField(max_length=200, blank=True)
    facture = models.FileField(upload_to='factures/', blank=True)
    description = models.TextField(blank=True)
    approuvee = models.BooleanField(default=False)
    payee = models.BooleanField(default=False)
    approuvee_par = models.ForeignKey('Admin', on_delete=models.SET_NULL, null=True, blank=True, related_name='depenses_approuvees')
    
    class Meta:
        verbose_name = "Dépense"
        verbose_name_plural = "Dépenses"
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.libelle} - {self.montant} FCFA"


class Fournisseur(models.Model):
    """Modèle pour les fournisseurs"""
    SPECIALITES_CHOICES = [
        ('materiel_scolaire', 'Matériel scolaire'),
        ('informatique', 'Informatique'),
        ('mobilier', 'Mobilier'),
        ('fournitures_bureau', 'Fournitures de bureau'),
        ('maintenance', 'Maintenance'),
        ('nettoyage', 'Nettoyage'),
        ('catering', 'Restauration'),
        ('transport', 'Transport'),
        ('autre', 'Autre'),
    ]
    
    nom = models.CharField(max_length=200, verbose_name="Nom du fournisseur")
    contact = models.CharField(max_length=200, verbose_name="Personne de contact")
    email = models.EmailField(verbose_name="Email")
    telephone = models.CharField(max_length=20, verbose_name="Téléphone")
    adresse = models.TextField(blank=True, verbose_name="Adresse")
    specialite = models.CharField(max_length=30, choices=SPECIALITES_CHOICES, verbose_name="Spécialité")
    site_web = models.URLField(blank=True, verbose_name="Site web")
    notes = models.TextField(blank=True, verbose_name="Notes")
    actif = models.BooleanField(default=True, verbose_name="Fournisseur actif")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Fournisseur"
        verbose_name_plural = "Fournisseurs"
        ordering = ['nom']
    
    def __str__(self):
        return f"{self.nom} - {self.get_specialite_display()}"


class FactureFournisseur(models.Model):
    """Modèle pour les factures des fournisseurs"""
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('approuvee', 'Approuvée'),
        ('payee', 'Payée'),
        ('annulee', 'Annulée'),
    ]
    
    fournisseur = models.ForeignKey(Fournisseur, on_delete=models.CASCADE, related_name='factures')
    numero_facture = models.CharField(max_length=100, verbose_name="Numéro de facture")
    montant = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Montant")
    date_facture = models.DateField(verbose_name="Date de facture")
    date_echeance = models.DateField(verbose_name="Date d'échéance")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    description = models.TextField(blank=True, verbose_name="Description")
    fichier_facture = models.FileField(upload_to='factures_fournisseurs/', blank=True, verbose_name="Fichier facture")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Facture Fournisseur"
        verbose_name_plural = "Factures Fournisseurs"
        ordering = ['-date_facture']
    
    def __str__(self):
        return f"{self.fournisseur.nom} - {self.numero_facture} - {self.montant} FCFA"


class Client(models.Model):
    """Modèle pour les clients (parents d'élèves)"""
    TYPE_CLIENT_CHOICES = [
        ('parent', 'Parent d\'élève'),
        ('entreprise', 'Entreprise'),
        ('particulier', 'Particulier'),
        ('institution', 'Institution'),
    ]
    
    STATUT_CHOICES = [
        ('actif', 'Actif'),
        ('inactif', 'Inactif'),
        ('suspendu', 'Suspendu'),
    ]
    
    nom = models.CharField(max_length=200, verbose_name="Nom")
    prenom = models.CharField(max_length=200, verbose_name="Prénom")
    email = models.EmailField(verbose_name="Email")
    telephone = models.CharField(max_length=20, verbose_name="Téléphone")
    adresse = models.TextField(verbose_name="Adresse")
    type_client = models.CharField(max_length=20, choices=TYPE_CLIENT_CHOICES, default='parent', verbose_name="Type de client")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='actif', verbose_name="Statut")
    profession = models.CharField(max_length=200, blank=True, verbose_name="Profession")
    entreprise = models.CharField(max_length=200, blank=True, verbose_name="Entreprise")
    notes = models.TextField(blank=True, verbose_name="Notes")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Client"
        verbose_name_plural = "Clients"
        ordering = ['nom', 'prenom']
    
    def __str__(self):
        return f"{self.prenom} {self.nom} - {self.get_type_client_display()}"


class Paiement(models.Model):
    """Modèle pour les paiements des clients"""
    MODE_PAIEMENT_CHOICES = [
        ('especes', 'Espèces'),
        ('cheque', 'Chèque'),
        ('virement', 'Virement bancaire'),
        ('carte', 'Carte bancaire'),
        ('mobile_money', 'Mobile Money'),
        ('autre', 'Autre'),
    ]
    
    STATUT_CHOICES = [
        ('en_attente', 'En attente'),
        ('confirme', 'Confirmé'),
        ('annule', 'Annulé'),
    ]
    
    client = models.ForeignKey(Client, on_delete=models.CASCADE, related_name='paiements')
    montant = models.DecimalField(max_digits=12, decimal_places=2, verbose_name="Montant")
    mode_paiement = models.CharField(max_length=20, choices=MODE_PAIEMENT_CHOICES, verbose_name="Mode de paiement")
    date_paiement = models.DateField(verbose_name="Date de paiement")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_attente')
    reference = models.CharField(max_length=100, blank=True, verbose_name="Référence")
    description = models.TextField(blank=True, verbose_name="Description")
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Paiement"
        verbose_name_plural = "Paiements"
        ordering = ['-date_paiement']
    
    def __str__(self):
        return f"{self.client.prenom} {self.client.nom} - {self.montant} FCFA - {self.get_mode_paiement_display()}"


class Rapport(models.Model):
    """Modèle pour les rapports financiers"""
    TYPE_RAPPORT_CHOICES = [
        ('mensuel', 'Rapport mensuel'),
        ('trimestriel', 'Rapport trimestriel'),
        ('annuel', 'Rapport annuel'),
        ('personnalise', 'Rapport personnalisé'),
    ]
    
    STATUT_CHOICES = [
        ('en_cours', 'En cours'),
        ('termine', 'Terminé'),
        ('archive', 'Archivé'),
    ]
    
    nom = models.CharField(max_length=200, verbose_name="Nom du rapport")
    type_rapport = models.CharField(max_length=20, choices=TYPE_RAPPORT_CHOICES, verbose_name="Type de rapport")
    date_debut = models.DateField(verbose_name="Date de début")
    date_fin = models.DateField(verbose_name="Date de fin")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_cours')
    description = models.TextField(blank=True, verbose_name="Description")
    fichier_rapport = models.FileField(upload_to='rapports/', blank=True, verbose_name="Fichier rapport")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Rapport"
        verbose_name_plural = "Rapports"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.nom} - {self.get_type_rapport_display()} ({self.date_debut} - {self.date_fin})"


# Modèles pour la bibliothèque et les ressources
class Livre(models.Model):
    """Modèle pour la bibliothèque"""
    titre = models.CharField(max_length=200)
    auteur = models.CharField(max_length=200)
    isbn = models.CharField(max_length=20, unique=True, blank=True)
    editeur = models.CharField(max_length=100, blank=True)
    annee_publication = models.PositiveIntegerField(blank=True, null=True)
    genre = models.CharField(max_length=100)
    nombre_exemplaires = models.PositiveIntegerField(default=1)
    exemplaires_disponibles = models.PositiveIntegerField(default=1)
    emplacement = models.CharField(max_length=50, blank=True)
    
    class Meta:
        verbose_name = "Livre"
        verbose_name_plural = "Livres"
        ordering = ['titre']
    
    def __str__(self):
        return f"{self.titre} - {self.auteur}"


class Ressource(models.Model):
    """Modèle pour les ressources pédagogiques"""
    TYPES_CHOICES = [
        ('document', 'Document'),
        ('video', 'Vidéo'),
        ('audio', 'Audio'),
        ('lien', 'Lien web'),
        ('exercice', 'Exercice'),
    ]
    
    titre = models.CharField(max_length=200)
    type_ressource = models.CharField(max_length=20, choices=TYPES_CHOICES)
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='ressources')
    matiere = models.ForeignKey(Matiere, on_delete=models.CASCADE, related_name='ressources')

    description = models.TextField(blank=True)
    fichier = models.FileField(upload_to='ressources/', blank=True)
    lien_url = models.URLField(blank=True)
    date_ajout = models.DateTimeField(auto_now_add=True)
    visible = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Ressource"
        verbose_name_plural = "Ressources"
        ordering = ['-date_ajout']
    
    def __str__(self):
        return f"{self.titre} - {self.classe} - {self.matiere}"


# Modèles administratifs
class Inscription(models.Model):
    """Modèle pour les inscriptions en attente"""
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100, blank=True)
    email = models.EmailField()
    telephone = models.CharField(max_length=20, blank=True)
    niveau_souhaite = models.CharField(max_length=50)
    filiere_souhaitee = models.ForeignKey(Filiere, on_delete=models.SET_NULL, null=True, blank=True)
    commentaire = models.TextField(blank=True)
    date_inscription = models.DateTimeField(auto_now_add=True)
    validee = models.BooleanField(default=False)
    validee_par = models.ForeignKey('Admin', on_delete=models.SET_NULL, null=True, blank=True, related_name='inscriptions_validees')
    date_validation = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Inscription"
        verbose_name_plural = "Inscriptions"
        ordering = ['-date_inscription']
    
    def __str__(self):
        return f"{self.nom} {self.prenom} - {self.niveau_souhaite}"


class Document(models.Model):
    """Modèle pour les documents"""
    TYPES_CHOICES = [
        ('administratif', 'Administratif'),
        ('pedagogique', 'Pédagogique'),
        ('financier', 'Financier'),
        ('autre', 'Autre'),
    ]
    
    titre = models.CharField(max_length=200)
    type_document = models.CharField(max_length=20, choices=TYPES_CHOICES)
    fichier = models.FileField(upload_to='documents/')
    description = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    auteur = models.ForeignKey(Utilisateur, on_delete=models.SET_NULL, null=True, blank=True, related_name='documents')
    
    class Meta:
        verbose_name = "Document"
        verbose_name_plural = "Documents"
        ordering = ['-date_creation']
    
    def __str__(self):
        return self.titre


class Reunion(models.Model):
    """Modèle pour les réunions"""
    STATUT_CHOICES = [
        ('prevue', 'Prévue'),
        ('en_cours', 'En cours'),
        ('terminee', 'Terminée'),
        ('reportee', 'Reportée'),
        ('annulee', 'Annulée'),
    ]
    
    titre = models.CharField(max_length=200)
    date_reunion = models.DateTimeField()
    lieu = models.CharField(max_length=100)
    organisateur = models.ForeignKey('Admin', on_delete=models.CASCADE, related_name='reunions_organisees')
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='prevue')
    description = models.TextField(blank=True, null=True)
    
    def __str__(self):
        return f"{self.titre} - {self.date_reunion.strftime('%d/%m/%Y %H:%M')}"
    
    class Meta:
        verbose_name = "Réunion"
        verbose_name_plural = "Réunions"
        ordering = ['-date_reunion']


from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Maintenance(models.Model):
    titre = models.CharField(max_length=200, verbose_name="Titre de la maintenance")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    date_debut = models.DateTimeField(verbose_name="Date de début")
    date_fin = models.DateTimeField(blank=True, null=True, verbose_name="Date de fin")
    responsable = models.ForeignKey(
        User, on_delete=models.SET_NULL, null=True, blank=True,
        verbose_name="Responsable"
    )
    actif = models.BooleanField(default=True, verbose_name="Maintenance en cours")

    def __str__(self):
        return f"{self.titre} - {'En cours' if self.actif else 'Terminé'}"

    class Meta:
        verbose_name = "Maintenance"
        verbose_name_plural = "Maintenances"
        ordering = ['-date_debut']


from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()  # Pour lier éventuellement à un utilisateur (élève ou candidat)

class Candidature(models.Model):
    candidat = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Candidat")
    date_candidature = models.DateTimeField(auto_now_add=True)
    programme_souhaite = models.CharField(max_length=200, verbose_name="Programme souhaité")
    statut = models.CharField(
        max_length=50,
        choices=[('en_attente', 'En attente'), ('accepté', 'Accepté'), ('refusé', 'Refusé')],
        default='en_attente'
    )
    commentaire = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"{self.candidat} - {self.programme_souhaite} ({self.statut})"

    class Meta:
        verbose_name = "Candidature"
        verbose_name_plural = "Candidatures"
        ordering = ['-date_candidature']
        
        
        
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()  # pour lier le certificat à un élève

class CertificatDiplome(models.Model):
    """Modèle pour les certificats et diplômes"""
    STATUT_CHOICES = [
        ('en_cours', 'En cours'),
        ('approuve', 'Approuvé'),
        ('refuse', 'Refusé'),
        ('livre', 'Livré'),
    ]
    
    TYPE_CHOICES = [
        ('brevet', 'Brevet des Collèges'),
        ('bac', 'Baccalauréat'),
        ('attestation', 'Attestation de réussite'),
        ('diplome', 'Diplôme technique'),
        ('certificat', 'Certificat de fin d\'études'),
    ]
    
    nom_eleve = models.CharField(max_length=200, verbose_name="Nom de l'élève")
    classe = models.CharField(max_length=100, verbose_name="Classe")
    type_certificat = models.CharField(max_length=50, choices=TYPE_CHOICES, verbose_name="Type de certificat")
    annee_scolaire = models.CharField(max_length=20, verbose_name="Année scolaire")
    date_demande = models.DateField(verbose_name="Date de demande")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='en_cours', verbose_name="Statut")
    observations = models.TextField(blank=True, null=True, verbose_name="Observations")
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    date_modification = models.DateTimeField(auto_now=True, verbose_name="Date de modification")

    class Meta:
        verbose_name = "Certificat"
        verbose_name_plural = "Certificats"
        ordering = ['-date_creation']

    def __str__(self):
        return f"{self.type_certificat} - {self.nom_eleve} ({self.annee_scolaire})"



from django.db import models

class Programme(models.Model):
    nom = models.CharField(max_length=200, verbose_name="Nom du programme")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    date_debut = models.DateField(verbose_name="Date de début")
    date_fin = models.DateField(verbose_name="Date de fin")
    actif = models.BooleanField(default=True, verbose_name="Programme actif")

    def __str__(self):
        return f"{self.nom} ({'Actif' if self.actif else 'Inactif'})"

    class Meta:
        verbose_name = "Programme"
        verbose_name_plural = "Programmes"
        ordering = ['date_debut']





from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Devoir(models.Model):
    titre = models.CharField(max_length=200, verbose_name="Titre du devoir")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    date_remise = models.DateField(verbose_name="Date de remise")

    classe = models.CharField(max_length=100, verbose_name="Classe concernée")
    actif = models.BooleanField(default=True, verbose_name="Devoir actif")

    def __str__(self):
        return f"{self.titre} - {self.classe}"

    class Meta:
        verbose_name = "Devoir"
        verbose_name_plural = "Devoirs"
        ordering = ['date_remise']


from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Empechement(models.Model):
    utilisateur = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Utilisateur concerné")
    date_debut = models.DateTimeField(verbose_name="Début de l'empêchement")
    date_fin = models.DateTimeField(verbose_name="Fin de l'empêchement")
    raison = models.TextField(blank=True, null=True, verbose_name="Raison de l'empêchement")
    actif = models.BooleanField(default=True, verbose_name="Empêchement en cours")

    def __str__(self):
        return f"{self.utilisateur} : {self.date_debut.strftime('%d/%m/%Y %H:%M')} - {self.date_fin.strftime('%d/%m/%Y %H:%M')}"

    class Meta:
        verbose_name = "Empêchement"
        verbose_name_plural = "Empêchements"
        ordering = ['-date_debut']
        
from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()




from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()

class Reclamation(models.Model):
    auteur = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Auteur")
    titre = models.CharField(max_length=200, verbose_name="Titre")
    description = models.TextField(verbose_name="Description")
    date_creation = models.DateTimeField(auto_now_add=True, verbose_name="Date de création")
    statut = models.CharField(
        max_length=50,
        choices=[('en_attente', 'En attente'), ('traitee', 'Traitée'), ('refusee', 'Refusée')],
        default='en_attente',
        verbose_name="Statut"
    )

    def __str__(self):
        return f"{self.titre} - {self.auteur} ({self.statut})"

    class Meta:
        verbose_name = "Réclamation"
        verbose_name_plural = "Réclamations"
        ordering = ['-date_creation']
        
from django.db import models

class Administrateur(models.Model):  # pas "Admin"
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    mot_de_passe = models.CharField(max_length=128)

    def __str__(self):
        return f"{self.nom} {self.prenom}"


# Modèles pour les équipements spécialisés
class MaterielInformatique(models.Model):
    """Modèle pour le matériel informatique"""
    ETAT_CHOICES = [
        ('Fonctionnel', 'Fonctionnel'),
        ('Maintenance', 'En Maintenance'),
        ('Panne', 'En Panne'),
        ('Hors Service', 'Hors Service'),
    ]
    
    nom = models.CharField(max_length=200, verbose_name="Nom de l'équipement")
    marque = models.CharField(max_length=100, verbose_name="Marque")
    modele = models.CharField(max_length=100, verbose_name="Modèle")
    numero_serie = models.CharField(max_length=100, blank=True, null=True, verbose_name="Numéro de série")
    etat = models.CharField(max_length=20, choices=ETAT_CHOICES, default='Fonctionnel', verbose_name="État")
    localisation = models.CharField(max_length=200, verbose_name="Localisation")
    date_acquisition = models.DateField(verbose_name="Date d'acquisition")
    prix_acquisition = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Prix d'acquisition")
    responsable = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Responsable")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Matériel Informatique"
        verbose_name_plural = "Matériels Informatiques"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.nom} - {self.marque} {self.modele}"


class EquipementLaboratoire(models.Model):
    """Modèle pour les équipements de laboratoire"""
    ETAT_CHOICES = [
        ('Fonctionnel', 'Fonctionnel'),
        ('Maintenance', 'En Maintenance'),
        ('Panne', 'En Panne'),
        ('Hors Service', 'Hors Service'),
    ]
    
    TYPE_CHOICES = [
        ('Biologie', 'Biologie'),
        ('Chimie', 'Chimie'),
        ('Physique', 'Physique'),
        ('Autre', 'Autre'),
    ]
    
    nom = models.CharField(max_length=200, verbose_name="Nom de l'équipement")
    marque = models.CharField(max_length=100, verbose_name="Marque")
    modele = models.CharField(max_length=100, verbose_name="Modèle")
    type_labo = models.CharField(max_length=20, choices=TYPE_CHOICES, default='Biologie', verbose_name="Type de laboratoire")
    numero_serie = models.CharField(max_length=100, blank=True, null=True, verbose_name="Numéro de série")
    etat = models.CharField(max_length=20, choices=ETAT_CHOICES, default='Fonctionnel', verbose_name="État")
    localisation = models.CharField(max_length=200, verbose_name="Localisation")
    date_acquisition = models.DateField(verbose_name="Date d'acquisition")
    prix_acquisition = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Prix d'acquisition")
    responsable = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Responsable")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Équipement de Laboratoire"
        verbose_name_plural = "Équipements de Laboratoire"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.nom} - {self.marque} {self.modele}"


class EquipementSportif(models.Model):
    """Modèle pour les équipements sportifs"""
    ETAT_CHOICES = [
        ('Bon', 'Bon État'),
        ('Usé', 'Usé'),
        ('Mauvais', 'Mauvais État'),
        ('Hors Service', 'Hors Service'),
    ]
    
    CATEGORIE_CHOICES = [
        ('Football', 'Football'),
        ('Basketball', 'Basketball'),
        ('Tennis', 'Tennis'),
        ('Athlétisme', 'Athlétisme'),
        ('Gymnastique', 'Gymnastique'),
        ('Musculation', 'Musculation'),
        ('Autre', 'Autre'),
    ]
    
    nom = models.CharField(max_length=200, verbose_name="Nom de l'équipement")
    marque = models.CharField(max_length=100, verbose_name="Marque")
    modele = models.CharField(max_length=100, verbose_name="Modèle")
    categorie = models.CharField(max_length=20, choices=CATEGORIE_CHOICES, default='Autre', verbose_name="Catégorie")
    etat = models.CharField(max_length=20, choices=ETAT_CHOICES, default='Bon', verbose_name="État")
    localisation = models.CharField(max_length=200, verbose_name="Localisation")
    date_acquisition = models.DateField(verbose_name="Date d'acquisition")
    prix_acquisition = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Prix d'acquisition")
    responsable = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Responsable")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Équipement Sportif"
        verbose_name_plural = "Équipements Sportifs"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.nom} - {self.marque} {self.modele}"


class EquipementSecurite(models.Model):
    """Modèle pour les équipements de sécurité"""
    ETAT_CHOICES = [
        ('Fonctionnel', 'Fonctionnel'),
        ('Maintenance', 'En Maintenance'),
        ('Panne', 'En Panne'),
        ('Hors Service', 'Hors Service'),
    ]
    
    TYPE_CHOICES = [
        ('Surveillance', 'Surveillance'),
        ('Alarme', 'Alarme'),
        ('Extincteur', 'Extincteur'),
        ('Détecteur', 'Détecteur'),
        ('Autre', 'Autre'),
    ]
    
    nom = models.CharField(max_length=200, verbose_name="Nom de l'équipement")
    marque = models.CharField(max_length=100, verbose_name="Marque")
    modele = models.CharField(max_length=100, verbose_name="Modèle")
    type_securite = models.CharField(max_length=20, choices=TYPE_CHOICES, default='Surveillance', verbose_name="Type de sécurité")
    numero_serie = models.CharField(max_length=100, blank=True, null=True, verbose_name="Numéro de série")
    etat = models.CharField(max_length=20, choices=ETAT_CHOICES, default='Fonctionnel', verbose_name="État")
    localisation = models.CharField(max_length=200, verbose_name="Localisation")
    date_acquisition = models.DateField(verbose_name="Date d'acquisition")
    prix_acquisition = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Prix d'acquisition")
    responsable = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Responsable")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Équipement de Sécurité"
        verbose_name_plural = "Équipements de Sécurité"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.nom} - {self.marque} {self.modele}"


# Modèles pour les fournitures et gestion
class Fourniture(models.Model):
    """Modèle pour les fournitures"""
    nom = models.CharField(max_length=200, verbose_name="Nom de la fourniture")
    quantite = models.IntegerField(verbose_name="Quantité")
    unite = models.CharField(max_length=50, verbose_name="Unité")
    seuil = models.IntegerField(verbose_name="Seuil d'alerte")
    localisation = models.CharField(max_length=200, verbose_name="Localisation")
    prix_unitaire = models.DecimalField(max_digits=10, decimal_places=2, blank=True, null=True, verbose_name="Prix unitaire")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Fourniture"
        verbose_name_plural = "Fournitures"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.nom} - {self.quantite} {self.unite}"


class Local(models.Model):
    """Modèle pour les locaux"""
    ETAT_CHOICES = [
        ('Fonctionnel', 'Fonctionnel'),
        ('Maintenance', 'En Maintenance'),
        ('Panne', 'En Panne'),
        ('Hors Service', 'Hors Service'),
    ]
    
    TYPE_CHOICES = [
        ('Salle de cours', 'Salle de cours'),
        ('Laboratoire', 'Laboratoire'),
        ('Salle informatique', 'Salle informatique'),
        ('Bureau', 'Bureau'),
        ('Bibliothèque', 'Bibliothèque'),
        ('Cantine', 'Cantine'),
        ('Toilettes', 'Toilettes'),
        ('Autre', 'Autre'),
    ]
    
    nom = models.CharField(max_length=200, verbose_name="Nom du local")
    type_local = models.CharField(max_length=50, choices=TYPE_CHOICES, verbose_name="Type de local")
    capacite = models.IntegerField(verbose_name="Capacité")
    surface = models.CharField(max_length=50, verbose_name="Surface")
    etat = models.CharField(max_length=20, choices=ETAT_CHOICES, default='Fonctionnel', verbose_name="État")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Local"
        verbose_name_plural = "Locaux"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.nom} - {self.type_local}"


class Travail(models.Model):
    """Modèle pour les travaux"""
    STATUT_CHOICES = [
        ('Planifié', 'Planifié'),
        ('En cours', 'En cours'),
        ('Terminé', 'Terminé'),
        ('Annulé', 'Annulé'),
    ]
    
    TYPE_CHOICES = [
        ('Rénovation', 'Rénovation'),
        ('Réparation', 'Réparation'),
        ('Amélioration', 'Amélioration'),
        ('Maintenance', 'Maintenance'),
        ('Autre', 'Autre'),
    ]
    
    nom = models.CharField(max_length=200, verbose_name="Nom du travail")
    type_travail = models.CharField(max_length=50, choices=TYPE_CHOICES, verbose_name="Type de travail")
    localisation = models.CharField(max_length=200, verbose_name="Localisation")
    date_debut = models.DateField(verbose_name="Date de début")
    date_fin = models.DateField(verbose_name="Date de fin")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='Planifié', verbose_name="Statut")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    responsable = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Responsable")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Travail"
        verbose_name_plural = "Travaux"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.nom} - {self.localisation}"


class SystemeSecurite(models.Model):
    """Modèle pour les systèmes de sécurité"""
    ETAT_CHOICES = [
        ('Fonctionnel', 'Fonctionnel'),
        ('Maintenance', 'En Maintenance'),
        ('Panne', 'En Panne'),
        ('Hors Service', 'Hors Service'),
    ]
    
    TYPE_CHOICES = [
        ('Alarme', 'Alarme'),
        ('Surveillance', 'Surveillance'),
        ('Sécurité Incendie', 'Sécurité Incendie'),
        ('Détection', 'Détection'),
        ('Autre', 'Autre'),
    ]
    
    nom = models.CharField(max_length=200, verbose_name="Nom du système")
    type_systeme = models.CharField(max_length=50, choices=TYPE_CHOICES, verbose_name="Type de système")
    etat = models.CharField(max_length=20, choices=ETAT_CHOICES, default='Fonctionnel', verbose_name="État")
    localisation = models.CharField(max_length=200, verbose_name="Localisation")
    derniere_verification = models.DateField(verbose_name="Dernière vérification")
    prochaine_verification = models.DateField(verbose_name="Prochaine vérification")
    responsable = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Responsable")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Système de Sécurité"
        verbose_name_plural = "Systèmes de Sécurité"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.nom} - {self.type_systeme}"


class ControleAcces(models.Model):
    """Modèle pour le contrôle d'accès"""
    STATUT_CHOICES = [
        ('Actif', 'Actif'),
        ('Inactif', 'Inactif'),
        ('Maintenance', 'En Maintenance'),
    ]
    
    local = models.CharField(max_length=200, verbose_name="Local")
    type_local = models.CharField(max_length=100, verbose_name="Type de local")
    acces_autorise = models.CharField(max_length=200, verbose_name="Accès autorisé")
    horaires = models.CharField(max_length=100, verbose_name="Horaires")
    derniere_activite = models.TimeField(verbose_name="Dernière activité")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, default='Actif', verbose_name="Statut")
    responsable = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Responsable")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Contrôle d'Accès"
        verbose_name_plural = "Contrôles d'Accès"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.local} - {self.type_local}"


class ControleHygiene(models.Model):
    """Modèle pour les contrôles d'hygiène"""
    STATUT_CHOICES = [
        ('Excellent', 'Excellent'),
        ('Bon', 'Bon'),
        ('Moyen', 'Moyen'),
        ('Mauvais', 'Mauvais'),
    ]
    
    TYPE_CHOICES = [
        ('Sanitaires', 'Sanitaires'),
        ('Restauration', 'Restauration'),
        ('Laboratoire', 'Laboratoire'),
        ('Salle de cours', 'Salle de cours'),
        ('Ventilation', 'Ventilation'),
        ('Désinfection', 'Désinfection'),
        ('Autre', 'Autre'),
    ]
    
    nom = models.CharField(max_length=200, verbose_name="Nom du contrôle")
    type_controle = models.CharField(max_length=50, choices=TYPE_CHOICES, verbose_name="Type de contrôle")
    localisation = models.CharField(max_length=200, verbose_name="Localisation")
    statut = models.CharField(max_length=20, choices=STATUT_CHOICES, verbose_name="Statut")
    dernier_controle = models.DateField(verbose_name="Dernier contrôle")
    prochain_controle = models.DateField(verbose_name="Prochain contrôle")
    responsable = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Responsable")
    notes = models.TextField(blank=True, null=True, verbose_name="Notes")
    date_creation = models.DateTimeField(auto_now_add=True)
    date_modification = models.DateTimeField(auto_now=True)
    
    class Meta:
        verbose_name = "Contrôle d'Hygiène"
        verbose_name_plural = "Contrôles d'Hygiène"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.nom} - {self.localisation}"


class Reglement(models.Model):
    titre = models.CharField(max_length=200, verbose_name="Titre du règlement")
    date_creation = models.DateField(auto_now_add=True)

    def __str__(self):
        return self.titre

class ReglementArticle(models.Model):
    """Modèle pour les articles du règlement intérieur"""
    
    TYPE_CHOICES = [
        ('discipline', 'Discipline et comportement'),
        ('scolarite', 'Scolarité et études'),
        ('securite', 'Sécurité et hygiène'),
        ('vie_quotidienne', 'Vie quotidienne'),
        ('communication', 'Communication et relations'),
        ('activites', 'Activités et sorties'),
        ('autre', 'Autre'),
    ]
    
    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    type_reglement = models.CharField(max_length=20, choices=TYPE_CHOICES, default='discipline')
    ordre = models.PositiveIntegerField(default=0)
    actif = models.BooleanField(default=True)
    reglement = models.ForeignKey(Reglement, on_delete=models.CASCADE)

    def __str__(self):
        return f"{self.reglement.titre} - Article {self.ordre}: {self.titre}"
    

# Modèle Admin étendant User pour l'authentification
class Admin(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='admin_profile')
    poste = models.CharField(max_length=100, verbose_name="Poste")
    
    class Meta:
        verbose_name = "Administrateur"
        verbose_name_plural = "Administrateurs"
    
    def __str__(self):
        return f"{self.user.username} - {self.poste}"
    
    @property
    def username(self):
        return self.user.username
    
    @property
    def email(self):
        return self.user.email
    
    @property
    def is_staff(self):
        return self.user.is_staff
    
    @property
    def is_superuser(self):
        return self.user.is_superuser
    
    @property
    def is_active(self):
        return self.user.is_active


# Nouveaux modèles pour les rôles administratifs
class Proviseur(models.Model):
    """Modèle pour le Proviseur (chef d'établissement)"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='proviseur_profile', null=True, blank=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True)
    date_embauche = models.DateField(auto_now_add=True)
    signature = models.ImageField(upload_to='signatures/', blank=True, null=True)
    autorisations_speciales = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Proviseur"
        verbose_name_plural = "Proviseurs"
        ordering = ['nom', 'prenom']
    
    def __str__(self):
        return f"Proviseur {self.nom} {self.prenom}"
    
    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"


class Censeur(models.Model):
    """Modèle pour le Censeur (adjoint au proviseur)"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='censeur_profile', null=True, blank=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True)
    date_embauche = models.DateField(auto_now_add=True)
    specialite = models.CharField(max_length=100, blank=True, help_text="Spécialité pédagogique")
    delegations = models.TextField(blank=True, help_text="Délégations du proviseur")
    
    class Meta:
        verbose_name = "Censeur"
        verbose_name_plural = "Censeurs"
        ordering = ['nom', 'prenom']
    
    def __str__(self):
        return f"Censeur {self.nom} {self.prenom}"
    
    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"


class Secretaire(models.Model):
    """Modèle pour le Secrétaire administratif"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='secretaire_profile', null=True, blank=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True)
    date_embauche = models.DateField(auto_now_add=True)
    bureau = models.CharField(max_length=50, blank=True)
    responsabilites = models.TextField(blank=True, help_text="Responsabilités spécifiques")
    
    class Meta:
        verbose_name = "Secrétaire"
        verbose_name_plural = "Secrétaires"
        ordering = ['nom', 'prenom']
    
    def __str__(self):
        return f"Secrétaire {self.nom} {self.prenom}"
    
    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"


class SecretaireGeneral(models.Model):
    """Modèle pour le Secrétaire Général (coordination administrative)"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='secretaire_general_profile', null=True, blank=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True)
    date_embauche = models.DateField(auto_now_add=True)
    domaine_responsabilite = models.CharField(max_length=200, blank=True)
    autorites_hierarchiques = models.ManyToManyField('self', blank=True, symmetrical=False)
    
    class Meta:
        verbose_name = "Secrétaire Général"
        verbose_name_plural = "Secrétaires Généraux"
        ordering = ['nom', 'prenom']
    
    def __str__(self):
        return f"Secrétaire Général {self.nom} {self.prenom}"
    
    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"


class Comptable(models.Model):
    """Modèle pour le Comptable (gestion financière)"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='comptable_profile', null=True, blank=True)
    nom = models.CharField(max_length=100, null=True, blank=True)  # Temporairement nullable pour la migration
    prenom = models.CharField(max_length=100, null=True, blank=True)  # Temporairement nullable pour la migration
    email = models.EmailField(unique=True, null=True, blank=True)  # Temporairement nullable pour la migration
    telephone = models.CharField(max_length=20, blank=True)
    date_embauche = models.DateField(auto_now_add=True)
    specialisation = models.CharField(max_length=100, blank=True, help_text="Spécialisation comptable")
    autorisations_financieres = models.DecimalField(max_digits=10, decimal_places=2, default=0, help_text="Montant maximum d'autorisation")
    
    class Meta:
        verbose_name = "Comptable"
        verbose_name_plural = "Comptables"
        ordering = ['nom', 'prenom']
    
    def __str__(self):
        return f"Comptable {self.nom} {self.prenom}"
    
    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"


class Gestionnaire(models.Model):
    """Modèle pour le Gestionnaire (gestion administrative et logistique)"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='gestionnaire_profile', null=True, blank=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True)
    date_embauche = models.DateField(auto_now_add=True)
    domaine_gestion = models.CharField(max_length=200, blank=True, help_text="Domaine de gestion (logistique, RH, etc.)")
    niveau_autorisation = models.CharField(max_length=50, blank=True, help_text="Niveau d'autorisation")
    
    class Meta:
        verbose_name = "Gestionnaire"
        verbose_name_plural = "Gestionnaires"
        ordering = ['nom', 'prenom']
    
    def __str__(self):
        return f"Gestionnaire {self.nom} {self.prenom}"
    
    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"


class Bibliothecaire(models.Model):
    """Modèle pour le Bibliothécaire (gestion de la bibliothèque)"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='bibliothecaire_profile', null=True, blank=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True)
    date_embauche = models.DateField(auto_now_add=True)
    specialisation = models.CharField(max_length=100, blank=True, help_text="Spécialisation bibliothécaire")
    formation_bibliotheconomie = models.BooleanField(default=False, help_text="Formation en bibliothéconomie")
    
    class Meta:
        verbose_name = "Bibliothécaire"
        verbose_name_plural = "Bibliothécaires"
        ordering = ['nom', 'prenom']
    
    def __str__(self):
        return f"Bibliothécaire {self.nom} {self.prenom}"
    
    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"





# Modèle pour gérer les permissions et rôles
class RolePermission(models.Model):
    """Modèle pour gérer les permissions des différents rôles"""
    ROLE_CHOICES = [
        ('proviseur', 'Proviseur'),
        ('censeur', 'Censeur'),
        ('secretaire', 'Secrétaire'),
        ('secretaire_general', 'Secrétaire Général'),
        ('comptable', 'Comptable'),
        ('gestionnaire', 'Gestionnaire'),
        ('bibliothecaire', 'Bibliothécaire'),
        ('admin', 'Administrateur'),
    ]
    
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, unique=True)
    permissions = models.JSONField(default=dict, help_text="Permissions spécifiques au rôle")
    description = models.TextField(blank=True)
    
    class Meta:
        verbose_name = "Permission de rôle"
        verbose_name_plural = "Permissions de rôles"
        ordering = ['role']
    
    def __str__(self):
        return f"Permissions {self.get_role_display()}"
    
    def get_permission(self, permission_name):
        """Récupérer une permission spécifique"""
        return self.permissions.get(permission_name, False)
    
    def set_permission(self, permission_name, value):
        """Définir une permission spécifique"""
        self.permissions[permission_name] = value
        self.save()


from django.db import models
from django.contrib.auth import get_user_model

User = get_user_model()  # pour lier aux employés/admins

# Modèle pour les ajustements
class Ajustement(models.Model):
    titre = models.CharField(max_length=200, verbose_name="Titre de l'ajustement")
    description = models.TextField(blank=True, null=True, verbose_name="Description")
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.titre

# Modèle pour les salaires
class Salaire(models.Model):
    MOIS_CHOICES = [
        ('janvier', 'Janvier'), ('fevrier', 'Février'), ('mars', 'Mars'),
        ('avril', 'Avril'), ('mai', 'Mai'), ('juin', 'Juin'),
        ('juillet', 'Juillet'), ('aout', 'Août'), ('septembre', 'Septembre'),
        ('octobre', 'Octobre'), ('novembre', 'Novembre'), ('decembre', 'Décembre')
    ]

    employe = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Employé")
    mois = models.CharField(max_length=20, choices=MOIS_CHOICES)
    base_salaire = models.DecimalField(max_digits=10, decimal_places=2)
    primes = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    retenues = models.DecimalField(max_digits=10, decimal_places=2, default=0)
    date_creation = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.employe} - {self.mois}"

# Modèle pour les rapports financiers
class RapportFinancier(models.Model):
    titre = models.CharField(max_length=200)
    description = models.TextField(blank=True, null=True)
    date_rapport = models.DateField()

    def __str__(self):
        return f"{self.titre} ({self.date_rapport})"

# Modèle pour la planification financière
class PlanificationFinanciere(models.Model):
    objectif = models.CharField(max_length=200)
    budget_prevu = models.DecimalField(max_digits=15, decimal_places=2)
    date = models.DateField()

    def __str__(self):
        return f"{self.objectif} - {self.date}"

# Suppression de la classe Admin en double

# Nouveaux modèles pour les fonctionnalités ajoutées au menu
class CarnetCorrespondance(models.Model):
    """Modèle pour le carnet de correspondance"""
    eleve = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='messages_carnet')
    sujet = models.CharField(max_length=200)
    message = models.TextField()
    destinataire = models.CharField(max_length=20, choices=[
        ('parent', 'Parent'),
        ('eleve', 'Élève'),
    ])
    date_creation = models.DateTimeField(auto_now_add=True)
    lu = models.BooleanField(default=False)
    reponse = models.TextField(blank=True)
    date_reponse = models.DateTimeField(null=True, blank=True)
    
    class Meta:
        verbose_name = "Message du carnet"
        verbose_name_plural = "Messages du carnet"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.eleve} - {self.sujet} - {self.date_creation.strftime('%d/%m/%Y')}"

class ConseilClasse(models.Model):
    """Modèle pour les conseils de classe"""
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='conseils')
    date_conseil = models.DateTimeField()
    lieu = models.CharField(max_length=100)
    ordre_du_jour = models.TextField()

    compte_rendu = models.TextField(blank=True)
    decisions = models.TextField(blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Conseil de classe"
        verbose_name_plural = "Conseils de classe"
        ordering = ['-date_conseil']
    
    def __str__(self):
        return f"Conseil {self.classe} - {self.date_conseil.strftime('%d/%m/%Y %H:%M')}"

class ActiviteExtraScolaire(models.Model):
    """Modèle pour les activités extra-scolaires"""
    nom = models.CharField(max_length=200)
    description = models.TextField()

    date_debut = models.DateField()
    date_fin = models.DateField()
    lieu = models.CharField(max_length=100)
    participants_max = models.PositiveIntegerField()
    participants_inscrits = models.ManyToManyField(Eleve, related_name='activites_inscrites', blank=True)
    active = models.BooleanField(default=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Activité extra-scolaire"
        verbose_name_plural = "Activités extra-scolaires"
        ordering = ['-date_debut']
    
    def __str__(self):
        return f"{self.nom} - {self.date_debut.strftime('%d/%m/%Y')}"
    
    @property
    def nombre_inscrits(self):
        return self.participants_inscrits.count()
    
    @property
    def places_disponibles(self):
        return self.participants_max - self.nombre_inscrits

class SortiePedagogique(models.Model):
    """Modèle pour les sorties pédagogiques"""
    titre = models.CharField(max_length=200)
    description = models.TextField()
    classe = models.ForeignKey(Classe, on_delete=models.CASCADE, related_name='sorties')

    destination = models.CharField(max_length=200)
    date_depart = models.DateTimeField()
    date_retour = models.DateTimeField()
    cout_eleve = models.DecimalField(max_digits=8, decimal_places=2)
    eleves_inscrits = models.ManyToManyField(Eleve, related_name='sorties_inscrites', blank=True)
    autorisee = models.BooleanField(default=False)
    autorisee_par = models.ForeignKey('Admin', on_delete=models.SET_NULL, null=True, blank=True, related_name='sorties_autorisees')
    date_autorisation = models.DateTimeField(null=True, blank=True)
    date_creation = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Sortie pédagogique"
        verbose_name_plural = "Sorties pédagogiques"
        ordering = ['-date_depart']
    
    def __str__(self):
        return f"{self.titre} - {self.classe} - {self.date_depart.strftime('%d/%m/%Y')}"

class Association(models.Model):
    """Modèle pour les associations d'élèves"""
    nom = models.CharField(max_length=200, unique=True)
    type_association = models.CharField(max_length=20, choices=[
        ('culturelle', 'Culturelle'),
        ('sportive', 'Sportive'),
        ('scientifique', 'Scientifique'),
        ('artistique', 'Artistique'),
        ('sociale', 'Sociale'),
        ('autre', 'Autre'),
    ])
    description = models.TextField()
    president = models.ForeignKey(Eleve, on_delete=models.CASCADE, related_name='associations_president')

    date_creation = models.DateField()
    nombre_membres = models.PositiveIntegerField(default=1)
    membres = models.ManyToManyField(Eleve, related_name='associations_membre', blank=True)
    active = models.BooleanField(default=True)
    date_creation_model = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        verbose_name = "Association"
        verbose_name_plural = "Associations"
        ordering = ['nom']
    
    def __str__(self):
        return f"{self.nom} - {self.get_type_association_display()}"
    
    def save(self, *args, **kwargs):
        super().save(*args, **kwargs)
        if not self.pk:  # Nouvelle association
            self.membres.add(self.president)

class Notification(models.Model):
    """Modèle pour les notifications du proviseur"""
    TYPES_CHOICES = [
        ('budget_ajoute', 'Budget ajouté'),
        ('budget_modifie', 'Budget modifié'),
        ('budget_supprime', 'Budget supprimé'),
        ('depense_ajoutee', 'Dépense ajoutée'),
        ('depense_modifiee', 'Dépense modifiée'),
        ('depense_supprimee', 'Dépense supprimée'),
        ('document_ajoute', 'Document ajouté'),
        ('document_modifie', 'Document modifié'),
        ('document_supprime', 'Document supprimé'),
    ]
    
    type_notification = models.CharField(max_length=20, choices=TYPES_CHOICES, default='info')
    titre = models.CharField(max_length=200)
    message = models.TextField()
    destinataire = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications_recues', null=True, blank=True)
    utilisateur_source = models.ForeignKey(User, on_delete=models.CASCADE, related_name='notifications_envoyees')
    role_source = models.CharField(max_length=20, default='proviseur')
    module = models.CharField(max_length=100, default='')
    action = models.CharField(max_length=100, default='')
    objet_id = models.PositiveIntegerField(null=True, blank=True)
    priorite = models.CharField(max_length=10, choices=[
        ('faible', 'Faible'),
        ('normale', 'Normale'),
        ('haute', 'Haute'),
        ('urgente', 'Urgente'),
    ], default='normale')
    date_creation = models.DateTimeField(auto_now_add=True)
    lue = models.BooleanField(default=False)
    date_lecture = models.DateTimeField(null=True, blank=True)
    lien_objet = models.CharField(max_length=200, blank=True, null=True)  # URL vers l'objet concerné
    
    class Meta:
        verbose_name = "Notification"
        verbose_name_plural = "Notifications"
        ordering = ['-date_creation']
    
    def __str__(self):
        return f"{self.get_type_display()} - {self.titre} - {self.destinataire}"
    
    def marquer_comme_lue(self):
        """Marque la notification comme lue"""
        if not self.lue:
            self.lue = True
            self.date_lecture = timezone.now()
            self.save()
    
    @classmethod
    def creer_notification(cls, utilisateur_source, role_source, module, action, titre, message, objet_id=None, priorite='normale'):
        """Créer une nouvelle notification pour le proviseur"""
        # Trouver le proviseur (utilisateur avec le rôle admin)
        try:
            proviseur = User.objects.filter(is_superuser=True).first()
            if not proviseur:
                # Si pas de superuser, prendre le premier utilisateur admin
                proviseur = User.objects.filter(groups__name='Administrateurs').first()
        except:
            proviseur = None
        
        if proviseur:
            return cls.objects.create(
                utilisateur_source=utilisateur_source,
                role_source=role_source,
                destinataire=proviseur,
                module=module,
                action=action,
                titre=titre,
                message=message,
                objet_id=objet_id,
                priorite=priorite
            )
        return None
    
    @classmethod
    def get_notifications_non_lues(cls, destinataire):
        """Récupérer les notifications non lues pour un utilisateur"""
        return cls.objects.filter(destinataire=destinataire, lue=False)
    
    @classmethod
    def get_notifications_recentes(cls, destinataire, limite=10):
        """Récupérer les notifications récentes pour un utilisateur"""
        return cls.objects.filter(destinataire=destinataire).order_by('-date_creation')[:limite]
    
    @classmethod
    def creer_notification_comptable(cls, type_notif, titre, message, expediteur, lien_objet=None):
        """Crée une notification pour tous les proviseurs"""
        proviseurs = Proviseur.objects.all()
        notifications = []
        
        for proviseur in proviseurs:
            notification = cls(
                type_notification=type_notif,
                titre=titre,
                message=message,
                destinataire=proviseur.user if hasattr(proviseur, 'user') else None,
                utilisateur_source=expediteur,
                lien_objet=lien_objet
            )
            notifications.append(notification)
        
        # Créer toutes les notifications en une seule requête
        cls.objects.bulk_create(notifications)
        return notifications


class Professeur(models.Model):
    """Modèle pour les Professeurs"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='professeur_profile', null=True, blank=True)
    nom = models.CharField(max_length=100)
    prenom = models.CharField(max_length=100)
    email = models.EmailField(unique=True)
    telephone = models.CharField(max_length=20, blank=True)
    date_embauche = models.DateField(auto_now_add=True)
    specialite = models.CharField(max_length=100, blank=True, help_text="Matière enseignée")
    niveau_enseignement = models.CharField(max_length=50, blank=True, help_text="Niveau d'enseignement")
    diplome = models.CharField(max_length=200, blank=True, help_text="Diplôme obtenu")
    experience_annees = models.PositiveIntegerField(default=0, help_text="Années d'expérience")
    statut = models.CharField(max_length=20, choices=[
        ('actif', 'Actif'),
        ('inactif', 'Inactif'),
        ('en_conge', 'En congé'),
        ('retraite', 'Retraité'),
    ], default='actif')
    
    class Meta:
        verbose_name = "Professeur"
        verbose_name_plural = "Professeurs"
        ordering = ['nom', 'prenom']
    
    def __str__(self):
        return f"Professeur {self.nom} {self.prenom}"
    
    @property
    def nom_complet(self):
        return f"{self.prenom} {self.nom}"




