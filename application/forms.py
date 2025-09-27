from django import forms
from django.contrib.auth.hashers import make_password
from .models import (
    Admin, Inscription, EmploiDuTemps, Budget, Document, Reunion, 
    Candidature, Programme, Evaluation, Livre, CertificatDiplome, Cours, 
    Reglement, Depense, Maintenance, Devoir, Note, Ressource, Empechement, 
    Reclamation, Eleve, Classe, Filiere, ReglementArticle,
    Absence, Matiere, Bulletin, AnneeScolaire, CarnetCorrespondance, 
    ConseilClasse, ActiviteExtraScolaire, SortiePedagogique, Association,
    Sanction, Proviseur, Censeur, Secretaire, SecretaireGeneral, Comptable,
    Gestionnaire, Bibliothecaire, Fournisseur, FactureFournisseur, Client, Paiement, Rapport,
    MaterielInformatique, EquipementLaboratoire, EquipementSportif, EquipementSecurite,
    Fourniture, Local, Travail, SystemeSecurite, ControleAcces, ControleHygiene
)

# Formulaire de connexion admin
class ConnexionAdminForm(forms.Form):
    email = forms.EmailField(label="Email")
    mot_de_passe = forms.CharField(label="Mot de passe", widget=forms.PasswordInput)



# Formulaire pour les absences
class AbsenceForm(forms.ModelForm):
    class Meta:
        model = Absence
        fields = ['eleve', 'date_absence', 'justifiee', 'motif', 'justificatif']
        labels = {
            'eleve': 'Élève',
            'date_absence': 'Date d\'absence',
            'justifiee': 'Justifiée',
            'motif': 'Motif',
            'justificatif': 'Justificatif',
        }
        widgets = {
            'eleve': forms.Select(attrs={'class': 'form-control'}),
            'date_absence': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'justifiee': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'motif': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Motif de l\'absence'}),
            'justificatif': forms.FileInput(attrs={'class': 'form-control'}),
        }

# Formulaire pour les élèves
class EleveForm(forms.ModelForm):
    class Meta:
        model = Eleve
        fields = ['nom', 'prenom', 'email', 'telephone', 'date_naissance', 'lieu_naissance', 
                 'adresse', 'classe', 'filiere', 'telephone_parent', 'nom_parent']
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'email': 'Email',
            'telephone': 'Téléphone',
            'date_naissance': 'Date de naissance',
            'lieu_naissance': 'Lieu de naissance',
            'adresse': 'Adresse',
            'classe': 'Classe',
            'filiere': 'Filière',
            'telephone_parent': 'Téléphone du parent',
            'nom_parent': 'Nom du parent',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de famille'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@exemple.com'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '0123456789'}),
            'date_naissance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'lieu_naissance': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ville de naissance'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Adresse complète'}),
            'classe': forms.Select(attrs={'class': 'form-select'}),
            'filiere': forms.Select(attrs={'class': 'form-select'}),
            'telephone_parent': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Téléphone du parent'}),
            'nom_parent': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du parent'}),
        }

# Formulaire pour le carnet de correspondance
class CarnetCorrespondanceForm(forms.ModelForm):
    class Meta:
        model = CarnetCorrespondance
        fields = ['eleve', 'sujet', 'message', 'destinataire', 'reponse']
        labels = {
            'eleve': 'Élève',
            'sujet': 'Sujet',
            'message': 'Message',
            'destinataire': 'Destinataire',
            'reponse': 'Réponse',
        }
        widgets = {
            'eleve': forms.Select(attrs={'class': 'form-control'}),
            'sujet': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Sujet du message'}),
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Contenu du message...'}),
            'destinataire': forms.Select(attrs={'class': 'form-control'}),
            'reponse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Réponse (optionnel)'}),
        }

# Nouveaux formulaires pour les rôles administratifs
class ProviseurForm(forms.ModelForm):
    class Meta:
        model = Proviseur
        fields = ['nom', 'prenom', 'email', 'telephone', 'signature', 'autorisations_speciales']
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'email': 'Email',
            'telephone': 'Téléphone',
            'signature': 'Signature',
            'autorisations_speciales': 'Autorisations spéciales',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de famille'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@ecole.com'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+221 XX XXX XX XX'}),
            'signature': forms.FileInput(attrs={'class': 'form-control'}),
            'autorisations_speciales': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class CenseurForm(forms.ModelForm):
    class Meta:
        model = Censeur
        fields = ['nom', 'prenom', 'email', 'telephone', 'specialite', 'delegations']
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'email': 'Email',
            'telephone': 'Téléphone',
            'specialite': 'Spécialité pédagogique',
            'delegations': 'Délégations du proviseur',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de famille'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@ecole.com'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+221 XX XXX XX XX'}),
            'specialite': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Mathématiques, Sciences...'}),
            'delegations': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Décrivez les délégations reçues du proviseur...'}),
        }


class SecretaireForm(forms.ModelForm):
    class Meta:
        model = Secretaire
        fields = ['nom', 'prenom', 'email', 'telephone', 'bureau', 'responsabilites']
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'email': 'Email',
            'telephone': 'Téléphone',
            'bureau': 'Bureau',
            'responsabilites': 'Responsabilités spécifiques',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de famille'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@ecole.com'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+221 XX XXX XX XX'}),
            'bureau': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Numéro du bureau'}),
            'responsabilites': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Décrivez les responsabilités spécifiques...'}),
        }


class SecretaireGeneralForm(forms.ModelForm):
    class Meta:
        model = SecretaireGeneral
        fields = ['nom', 'prenom', 'email', 'telephone', 'domaine_responsabilite']
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'email': 'Email',
            'telephone': 'Téléphone',
            'domaine_responsabilite': 'Domaine de responsabilité',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de famille'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@ecole.com'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+221 XX XXX XX XX'}),
            'domaine_responsabilite': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Coordination administrative, RH...'}),
        }


class ComptableForm(forms.ModelForm):
    class Meta:
        model = Comptable
        fields = ['nom', 'prenom', 'email', 'telephone', 'specialisation', 'autorisations_financieres']
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'email': 'Email',
            'telephone': 'Téléphone',
            'specialisation': 'Spécialisation comptable',
            'autorisations_financieres': 'Autorisations financières (FCFA)',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de famille'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@ecole.com'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+221 XX XXX XX XX'}),
            'specialisation': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Comptabilité générale, Trésorerie...'}),
            'autorisations_financieres': forms.NumberInput(attrs={'class': 'form-control', 'step': '1000', 'min': '0'}),
        }


class GestionnaireForm(forms.ModelForm):
    class Meta:
        model = Gestionnaire
        fields = ['nom', 'prenom', 'email', 'telephone', 'domaine_gestion', 'niveau_autorisation']
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'email': 'Email',
            'telephone': 'Téléphone',
            'domaine_gestion': 'Domaine de gestion',
            'niveau_autorisation': 'Niveau d\'autorisation',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de famille'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@ecole.com'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+221 XX XXX XX XX'}),
            'domaine_gestion': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Logistique, RH, Maintenance...'}),
            'niveau_autorisation': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Niveau 1, Niveau 2...'}),
        }


class BibliothecaireForm(forms.ModelForm):
    class Meta:
        model = Bibliothecaire
        fields = ['nom', 'prenom', 'email', 'telephone', 'specialisation', 'formation_bibliotheconomie']
        labels = {
            'nom': 'Nom',
            'prenom': 'Prénom',
            'email': 'Email',
            'telephone': 'Téléphone',
            'specialisation': 'Spécialisation',
            'formation_bibliotheconomie': 'Formation en bibliothéconomie',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de famille'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@ecole.com'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+221 XX XXX XX XX'}),
            'specialisation': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Littérature, Sciences, Documentation...'}),
            'formation_bibliotheconomie': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }





# Formulaire pour la création d'utilisateur avec rôle
class CreateUserWithRoleForm(forms.Form):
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
    
    nom = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de famille'})
    )
    prenom = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'})
    )
    email = forms.EmailField(
        widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@ecole.com'})
    )
    telephone = forms.CharField(
        max_length=20,
        required=False,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+221 XX XXX XX XX'})
    )
    role = forms.ChoiceField(
        choices=ROLE_CHOICES,
        widget=forms.Select(attrs={'class': 'form-control'})
    )
    mot_de_passe = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Mot de passe'})
    )
    confirmer_mot_de_passe = forms.CharField(
        widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'Confirmer le mot de passe'})
    )
    
    def clean(self):
        cleaned_data = super().clean()
        mot_de_passe = cleaned_data.get('mot_de_passe')
        confirmer_mot_de_passe = cleaned_data.get('confirmer_mot_de_passe')
        
        if mot_de_passe and confirmer_mot_de_passe:
            if mot_de_passe != confirmer_mot_de_passe:
                raise forms.ValidationError("Les mots de passe ne correspondent pas.")
        
        return cleaned_data


class InscriptionForm(forms.ModelForm):
    class Meta:
        model = Inscription
        fields = ['nom', 'email']


class EmploiDuTempsForm(forms.ModelForm):
    class Meta:
        model = EmploiDuTemps
        fields = ['classe', 'jour', 'heure_debut', 'heure_fin', 'matiere']
        widgets = {
            'classe': forms.TextInput(attrs={'class': 'form-control'}),
            'jour': forms.TextInput(attrs={'class': 'form-control'}),
            'heure_debut': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'heure_fin': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'matiere': forms.TextInput(attrs={'class': 'form-control'}),

        }


class BudgetForm(forms.ModelForm):
    class Meta:
        model = Budget
        fields = [
            'libelle',
            'type_budget',
            'montant',
            'date_prevue',
            'date_realisation',
            'description',
            'realise',
            'annee_scolaire',
        ]
        labels = {
            'libelle': 'Libellé de la ligne budgétaire',
            'type_budget': 'Type de budget',
            'montant': 'Montant (FCFA)',
            'date_prevue': 'Date prévue',
            'date_realisation': 'Date de réalisation',
            'description': 'Description',
            'realise': 'Réalisé',
            'annee_scolaire': 'Année scolaire',
        }
        widgets = {
            'libelle': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Achat de fournitures scolaires'
            }),
            'type_budget': forms.Select(attrs={
                'class': 'form-control form-select'
            }),
            'montant': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0.00',
                'step': '0.01',
                'min': '0'
            }),
            'date_prevue': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'date_realisation': forms.DateInput(attrs={
                'class': 'form-control',
                'type': 'date'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Description détaillée de la ligne budgétaire...'
            }),
            'realise': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            }),
            'annee_scolaire': forms.Select(attrs={
                'class': 'form-control form-select'
            }),
        }


class DocumentForm(forms.ModelForm):
    class Meta:
        model = Document
        fields = ['titre', 'fichier']
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'fichier': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class ReunionForm(forms.ModelForm):
    class Meta:
        model = Reunion
        fields = [
            'titre',           # ancien "sujet"
            'date_reunion',    # ancien "date" + "heure"
            'lieu',
            'organisateur',
            'statut',
            'description',
        ]
        widgets = {
            'date_reunion': forms.DateTimeInput(attrs={'type': 'datetime-local'}),
            'description': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Description de la réunion...'}),
        }


class CandidatureForm(forms.ModelForm):
    class Meta:
        model = Candidature
        fields = [
            'candidat',          # lien vers le User
            'programme_souhaite',
            'statut',            # optionnel si tu veux le laisser modifiable
            'commentaire',
        ]
        widgets = {
            'programme_souhaite': forms.TextInput(attrs={'placeholder': 'Programme souhaité'}),
            'commentaire': forms.Textarea(attrs={'rows': 4}),
        }



class ProgrammeForm(forms.ModelForm):
    class Meta:
        model = Programme
        fields = ['nom', 'description', 'date_debut', 'date_fin', 'actif']
        labels = {
            'nom': 'Nom du programme',
            'description': 'Description',
            'date_debut': 'Date de début',
            'date_fin': 'Date de fin',
            'actif': 'Programme actif',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du programme'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Description du programme...'}),
            'date_debut': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_fin': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }


class EvaluationForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = [
            'titre',
            'type_evaluation',
            'classe',
            'matiere',
            'date_evaluation',  # ✅ corriger ici
            'duree',
            'bareme',
            'coefficient',
        ]
        labels = {
            'titre': 'Titre de l’évaluation',
            'type_evaluation': 'Type',
            'classe': 'Classe',
            'matiere': 'Matière',

            'date_evaluation': 'Date',
            'duree': 'Durée',
            'bareme': 'Barème',
            'coefficient': 'Coefficient',
        }
        widgets = {
            'date_evaluation': forms.DateInput(attrs={'type': 'date'}),
            'duree': forms.TimeInput(attrs={'type': 'time'}),
        }


class LivreForm(forms.ModelForm):
    class Meta:
        model = Livre
        fields = [
            'titre',
            'auteur',
            'isbn',
            'editeur',
            'annee_publication',
            'genre',
            'nombre_exemplaires',
            'exemplaires_disponibles',
            'emplacement',
        ]
        labels = {
            'titre': 'Titre',
            'auteur': 'Auteur',
            'isbn': 'ISBN',
            'editeur': 'Éditeur',
            'annee_publication': "Année de publication",
            'genre': 'Genre',
            'nombre_exemplaires': 'Nombre d’exemplaires',
            'exemplaires_disponibles': 'Exemplaires disponibles',
            'emplacement': 'Emplacement',
        }
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'auteur': forms.TextInput(attrs={'class': 'form-control'}),
            'isbn': forms.TextInput(attrs={'class': 'form-control'}),
            'editeur': forms.TextInput(attrs={'class': 'form-control'}),
            'annee_publication': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'YYYY'}),
            'genre': forms.TextInput(attrs={'class': 'form-control'}),
            'nombre_exemplaires': forms.NumberInput(attrs={'class': 'form-control', 'value': '1', 'min': '1'}),
            'exemplaires_disponibles': forms.NumberInput(attrs={'class': 'form-control', 'value': '1', 'min': '0'}),
            'emplacement': forms.TextInput(attrs={'class': 'form-control'}),
        }

class CertificatForm(forms.ModelForm):
    class Meta:
        model = CertificatDiplome
        fields = ['nom_eleve', 'classe', 'type_certificat', 'annee_scolaire', 'date_demande', 'statut', 'observations']
        labels = {
            'nom_eleve': 'Nom de l\'élève',
            'classe': 'Classe',
            'type_certificat': 'Type de certificat',
            'annee_scolaire': 'Année scolaire',
            'date_demande': 'Date de demande',
            'statut': 'Statut',
            'observations': 'Observations',
        }
        widgets = {
            'nom_eleve': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom et prénom de l\'élève'}),
            'classe': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 3ème A, Terminale S'}),
            'type_certificat': forms.Select(attrs={'class': 'form-control'}),
            'annee_scolaire': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '2023-2024'}),
            'date_demande': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'observations': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Observations ou commentaires...'}),
        }





class DepenseForm(forms.ModelForm):
    class Meta:
        model = Depense
        fields = ['libelle', 'montant', 'date']
        widgets = {
            'libelle': forms.TextInput(attrs={'class': 'form-control'}),
            'montant': forms.NumberInput(attrs={'class': 'form-control'}),
            'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class MaintenanceForm(forms.ModelForm):
    class Meta:
        model = Maintenance
        # On utilise les champs réels du modèle
        fields = ['titre', 'description', 'date_debut', 'date_fin', 'responsable', 'actif']
        labels = {
            'titre': 'Titre de la maintenance',
            'description': 'Description',
            'date_debut': 'Date de début',
            'date_fin': 'Date de fin',
            'responsable': 'Responsable',
            'actif': 'Maintenance en cours',
        }
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'date_debut': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'date_fin': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'responsable': forms.Select(attrs={'class': 'form-control'}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }



class RessourceForm(forms.ModelForm):
    class Meta:
        model = Ressource
        fields = ['titre', 'fichier']
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'fichier': forms.ClearableFileInput(attrs={'class': 'form-control'}),
        }


class EmpechementForm(forms.ModelForm):
    class Meta:
        model = Empechement
        fields = ['utilisateur', 'date_debut', 'date_fin', 'raison', 'actif']
        labels = {
            'utilisateur': "Utilisateur concerné",
            'date_debut': "Début de l'empêchement",
            'date_fin': "Fin de l'empêchement",
            'raison': "Raison de l'empêchement",
            'actif': "Empêchement en cours",
        }
        widgets = {
            'utilisateur': forms.Select(attrs={'class': 'form-control'}),
            'date_debut': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'date_fin': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'raison': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }




class ReclamationForm(forms.ModelForm):
    class Meta:
        model = Reclamation
        fields = ['auteur', 'titre', 'description', 'statut']
        labels = {
            'auteur': "Auteur",
            'titre': "Titre",
            'description': "Description",
            'statut': "Statut",
        }
        widgets = {
            'auteur': forms.Select(attrs={'class': 'form-control'}),
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
        }

    # Optionnel : afficher la date de création en lecture seule
    date_creation = forms.DateTimeField(
        disabled=True,
        required=False,
        label="Date de création",
        widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'})
    )




class ClasseForm(forms.ModelForm):
    class Meta:
        model = Classe
        fields = ['nom', 'niveau', 'filiere', 'effectif_max', 'salle']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de la classe'}),
            'niveau': forms.Select(attrs={'class': 'form-control'}),
            'filiere': forms.Select(attrs={'class': 'form-control'}),
            'effectif_max': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 100}),
            'salle': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Numéro de salle'}),
        }

    # Optionnel : afficher la date de création en lecture seule
    date_creation = forms.DateTimeField(
        disabled=True,
        required=False,
        label="Date de création",
        widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'})
    )

class FiliereForm(forms.ModelForm):
    class Meta:
        model = Filiere
        fields = ['nom']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
        }

class CoursForm(forms.ModelForm):
    class Meta:
        model = Cours
        fields = [
            'titre', 'classe', 'matiere',
            'date_cours', 'heure_debut', 'heure_fin',
            'contenu', 'fichier', 'statut'
        ]
        labels = {
            'titre': 'Titre du cours',
            'classe': 'Classe',
            'matiere': 'Matière',

            'date_cours': 'Date du cours',
            'heure_debut': 'Heure de début',
            'heure_fin': 'Heure de fin',
            'contenu': 'Contenu du cours',
            'fichier': 'Fichier joint',
            'statut': 'Statut',
        }
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'classe': forms.Select(attrs={'class': 'form-control'}),
            'matiere': forms.Select(attrs={'class': 'form-control'}),

            'date_cours': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'heure_debut': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'heure_fin': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'contenu': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'fichier': forms.ClearableFileInput(attrs={'class': 'form-control'}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
        }

class ReglementForm(forms.ModelForm):
    class Meta:
        model = Reglement
        fields = ['titre']
        labels = {
            'titre': 'Titre du règlement',
        }
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
        }

    # Optionnel : afficher la date de création en lecture seule
    date_creation = forms.DateField(
        disabled=True,
        required=False,
        label="Date de création",
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'})
    )


class ReglementArticleForm(forms.ModelForm):
    class Meta:
        model = ReglementArticle
        fields = ['titre', 'description', 'type_reglement', 'ordre', 'actif']
        labels = {
            'titre': "Titre de l'article",
            'description': "Description détaillée",
            'type_reglement': "Type de règlement",
            'ordre': "Ordre d'affichage",
            'actif': "Article actif"
        }
        widgets = {
            'titre': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Ex: Respect des horaires'
            }),
            'description': forms.Textarea(attrs={
                'class': 'form-control',
                'rows': 4,
                'placeholder': 'Description détaillée de la règle...'
            }),
            'type_reglement': forms.Select(attrs={
                'class': 'form-control form-select'
            }),
            'ordre': forms.NumberInput(attrs={
                'class': 'form-control',
                'placeholder': '0'
            }),
            'actif': forms.CheckboxInput(attrs={
                'class': 'form-check-input'
            })
        }
    class Meta:
        model = ReglementArticle
        fields = ['reglement', 'titre', 'description', 'ordre']
        labels = {
            'reglement': 'Règlement',
            'titre': 'Titre de l’article',
            'description': 'Description',
            'ordre': 'Ordre',
        }
        widgets = {
            'reglement': forms.Select(attrs={'class': 'form-control'}),
            'titre': forms.TextInput(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'ordre': forms.NumberInput(attrs={'class': 'form-control'}),
        }

        
# Formulaire pour les ajustements (modèle non défini - supprimé)
# class AjustementForm(forms.ModelForm):
#     class Meta:
#         model = Ajustement
#         fields = ['titre', 'description']
#         widgets = {
#             'titre': forms.TextInput(attrs={'class': 'form-control'}),
#             'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 5}),
#         }

# Formulaire pour les salaires (modèle non défini - supprimé)
# class SalaireForm(forms.ModelForm):
#     class Meta:
#         model = Salaire
#         fields = ['employe', 'mois', 'base_salaire', 'primes', 'retenues']
#         widgets = {
#             'employed': forms.Select(attrs={'class': 'form-control'}),
#             'mois': forms.Select(attrs={'class': 'form-control'}),
#             'base_salaire': forms.NumberInput(attrs={'class': 'form-control'}),
#             'primes': forms.NumberInput(attrs={'class': 'form-control'}),
#             'retenues': forms.NumberInput(attrs={'class': 'form-control'}),
#         }

# Formulaire pour les rapports financiers (modèle non défini - supprimé)
# class RapportFinancierForm(forms.ModelForm):
#     class Meta:
#         model = RapportFinancier
#         fields = ['titre', 'description', 'date_rapport']
#         widgets = {
#             'titre': forms.TextInput(attrs={'class': 'form-control'}),
#             'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4}),
#             'date_rapport': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
#         }

# Formulaire pour la planification financière (modèle non défini - supprimé)
# class PlanificationFinanciereForm(forms.ModelForm):
#     class Meta:
#         model = PlanificationFinanciere
#         fields = ['objectif', 'budget_prevu', 'date']
#         widgets = {
#             'objectif': forms.TextInput(attrs={'class': 'form-control'}),
#             'budget_prevu': forms.NumberInput(attrs={'class': 'form-control'}),
#             'date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
#         }

class CandidatureForm(forms.ModelForm):
    class Meta:
        model = Candidature
        fields = "__all__"  # ou ['nom', 'prenom', 'email', ...] selon tes champs
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'Email'}),
            # ajoute ici les autres champs
        }

class DevoirForm(forms.ModelForm):
    class Meta:
        model = Devoir
        fields = ['titre', 'description', 'date_remise', 'classe', 'actif']
        labels = {
            'titre': 'Titre du devoir',
            'description': 'Description',
            'date_remise': 'Date de remise',
            'classe': 'Classe concernée',
            'actif': 'Devoir actif',
        }
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Titre du devoir'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Description du devoir...'}),
            'date_remise': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'classe': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 6ème A, 5ème B'}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class NoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = [
            'eleve',
            'matiere',
            'evaluation',
            'note',
            'bareme',
            'coefficient',
            'date_evaluation',
            'commentaire',
            'trimestre',
        ]
        labels = {
            'eleve': 'Élève',
            'matiere': 'Matière',
            'evaluation': 'Évaluation',
            'note': 'Note',
            'bareme': 'Barème',
            'coefficient': 'Coefficient',
            'date_evaluation': 'Date de l’évaluation',
            'commentaire': 'Commentaire',
            'trimestre': 'Trimestre',
        }
        widgets = {
            'eleve': forms.Select(attrs={'class': 'form-control'}),
            'matiere': forms.Select(attrs={'class': 'form-control'}),
            'evaluation': forms.Select(attrs={'class': 'form-control'}),
            'note': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'bareme': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'coefficient': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1'}),
            'date_evaluation': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'commentaire': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'trimestre': forms.Select(attrs={'class': 'form-control'}),
        }

        
class AdminForm(forms.ModelForm):
    class Meta:
        model = Admin
        fields = ['poste']  # Seulement le champ poste, les autres viennent de User
        labels = {
            'poste': 'Poste occupé',
        }
        widgets = {
            'poste': forms.TextInput(attrs={'class': 'form-control'}),
        }


class MatiereForm(forms.ModelForm):
    class Meta:
        model = Matiere
        fields = ['nom', 'code', 'coefficient', 'description', 'niveau_minimum', 'niveau_maximum']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de la matière'}),
            'code': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Code de la matière'}),
            'coefficient': forms.NumberInput(attrs={'class': 'form-control', 'min': 0.5, 'max': 10, 'step': 0.5}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description de la matière'}),
            'niveau_minimum': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Niveau minimum'}),
            'niveau_maximum': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Niveau maximum'}),
        }

class BulletinForm(forms.ModelForm):
    class Meta:
        model = Bulletin
        fields = ['eleve', 'classe', 'trimestre', 'moyenne_generale', 'rang', 'effectif_classe', 'appreciation_generale', 'decision_conseil']
        widgets = {
            'eleve': forms.Select(attrs={'class': 'form-control'}),
            'classe': forms.Select(attrs={'class': 'form-control'}),
            'trimestre': forms.Select(attrs={'class': 'form-control'}),
            'moyenne_generale': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'max': 20, 'step': 0.01}),
            'rang': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'effectif_classe': forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
            'appreciation_generale': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'decision_conseil': forms.TextInput(attrs={'class': 'form-control'}),
        }

class ConseilClasseForm(forms.ModelForm):
    class Meta:
        model = ConseilClasse
        fields = ['classe', 'date_conseil', 'lieu', 'ordre_du_jour']
        widgets = {
            'classe': forms.Select(attrs={'class': 'form-control'}),
            'date_conseil': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'lieu': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Lieu du conseil'}),
            'ordre_du_jour': forms.Textarea(attrs={'class': 'form-control', 'rows': 5, 'placeholder': 'Ordre du jour'}),
        }

class ExamenForm(forms.ModelForm):
    class Meta:
        model = Evaluation
        fields = ['titre', 'type_evaluation', 'classe', 'matiere', 'date_evaluation', 'duree', 'bareme', 'coefficient']
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Titre de l\'examen'}),
            'type_evaluation': forms.Select(attrs={'class': 'form-control'}),
            'classe': forms.Select(attrs={'class': 'form-control'}),
            'matiere': forms.Select(attrs={'class': 'form-control'}),

            'date_evaluation': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'duree': forms.DurationField(widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'HH:MM:SS'})),
            'bareme': forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': 0.01}),
            'coefficient': forms.NumberInput(attrs={'class': 'form-control', 'min': 0.5, 'max': 10, 'step': 0.5}),
        }

class SanctionForm(forms.ModelForm):
    class Meta:
        model = Sanction
        fields = ['eleve', 'type_sanction', 'motif', 'description_faits', 'date_faits', 'duree', 'notifiee_parents']
        widgets = {
            'eleve': forms.Select(attrs={'class': 'form-control'}),
            'type_sanction': forms.Select(attrs={'class': 'form-control'}),
            'motif': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Motif de la sanction'}),
            'description_faits': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Description des faits'}),
            'date_faits': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'duree': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'placeholder': 'Durée en jours'}),
            'notifiee_parents': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }

class ActiviteExtraScolaireForm(forms.Form):
    nom = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de l\'activité'}),
        label="Nom de l'activité"
    )
    description = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Description de l\'activité'}),
        label="Description"
    )

    date_debut = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        label="Date de début"
    )
    date_fin = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        label="Date de fin"
    )
    lieu = forms.CharField(
        max_length=100,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Lieu de l\'activité'}),
        label="Lieu"
    )
    participants_max = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Nombre maximum de participants'}),
        label="Nombre maximum de participants"
    )

class SortiePedagogiqueForm(forms.Form):
    titre = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Titre de la sortie'}),
        label="Titre de la sortie"
    )
    description = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Description de la sortie'}),
        label="Description"
    )
    classe = forms.ModelChoiceField(
        queryset=Classe.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Classe concernée"
    )

    destination = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Destination'}),
        label="Destination"
    )
    date_depart = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        label="Date et heure de départ"
    )
    date_retour = forms.DateTimeField(
        widget=forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
        label="Date et heure de retour"
    )
    cout_eleve = forms.DecimalField(
        max_digits=8,
        decimal_places=2,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 0, 'step': 0.01}),
        label="Coût par élève (FCFA)"
    )

class AssociationForm(forms.Form):
    nom = forms.CharField(
        max_length=200,
        widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de l\'association'}),
        label="Nom de l'association"
    )
    type_association = forms.ChoiceField(
        choices=[
            ('culturelle', 'Culturelle'),
            ('sportive', 'Sportive'),
            ('scientifique', 'Scientifique'),
            ('artistique', 'Artistique'),
            ('sociale', 'Sociale'),
            ('autre', 'Autre'),
        ],
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Type d'association"
    )
    description = forms.CharField(
        widget=forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Description de l\'association'}),
        label="Description"
    )
    president = forms.ModelChoiceField(
        queryset=Eleve.objects.all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
        label="Président"
    )

    date_creation = forms.DateField(
        widget=forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        label="Date de création"
    )
    nombre_membres = forms.IntegerField(
        min_value=1,
        widget=forms.NumberInput(attrs={'class': 'form-control', 'min': 1}),
        label="Nombre de membres"
    )

# Formulaires spécifiques pour les professeurs
class ProfesseurClasseForm(forms.ModelForm):
    class Meta:
        model = Classe
        fields = ['nom', 'niveau', 'effectif_max', 'description']
        labels = {
            'nom': 'Nom de la salle',
            'niveau': 'Niveau',
            'effectif_max': 'Effectif maximum',
            'description': 'Description',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: Salle 101, Salle A12...'}),
            'niveau': forms.Select(attrs={'class': 'form-control'}),
            'effectif_max': forms.NumberInput(attrs={'class': 'form-control', 'min': 1, 'max': 50}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description de la salle...'}),
        }

class ProfesseurDevoirForm(forms.ModelForm):
    class Meta:
        model = Devoir
        fields = ['titre', 'description', 'date_remise', 'classe']
        labels = {
            'titre': 'Titre du devoir',
            'description': 'Description',
            'date_remise': 'Date de remise',
            'classe': 'Classe concernée',
        }
        widgets = {
            'titre': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Titre du devoir'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Description du devoir...'}),
            'date_remise': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'classe': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Ex: 6ème A, 5ème B'}),
        }

class ProfesseurNoteForm(forms.ModelForm):
    class Meta:
        model = Note
        fields = ['eleve', 'matiere', 'note', 'bareme', 'coefficient', 'commentaire']
        labels = {
            'eleve': 'Élève',
            'matiere': 'Matière',
            'note': 'Note',
            'bareme': 'Barème',
            'coefficient': 'Coefficient',
            'commentaire': 'Commentaire',
        }
        widgets = {
            'eleve': forms.Select(attrs={'class': 'form-control'}),
            'matiere': forms.Select(attrs={'class': 'form-control'}),
            'note': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0', 'max': '20'}),
            'bareme': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0', 'max': '20', 'value': '20'}),
            'coefficient': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.1', 'min': '0.1', 'max': '10', 'value': '1.0'}),
            'commentaire': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Commentaire sur la note...'}),
        }

class ProfesseurEmpechementForm(forms.ModelForm):
    class Meta:
        model = Empechement
        fields = ['date_debut', 'date_fin', 'raison']
        labels = {
            'date_debut': 'Début de l\'empêchement',
            'date_fin': 'Fin de l\'empêchement',
            'raison': 'Raison de l\'empêchement',
        }
        widgets = {
            'date_debut': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'date_fin': forms.DateTimeInput(attrs={'class': 'form-control', 'type': 'datetime-local'}),
            'raison': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Décrivez la raison de votre empêchement...'}),
        }


# Formulaires pour les fournisseurs
class FournisseurForm(forms.ModelForm):
    class Meta:
        model = Fournisseur
        fields = ['nom', 'contact', 'email', 'telephone', 'adresse', 'specialite', 'site_web', 'notes', 'actif']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du fournisseur'}),
            'contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Personne de contact'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@fournisseur.com'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+221 XX XXX XX XX'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Adresse complète'}),
            'specialite': forms.Select(attrs={'class': 'form-control'}),
            'site_web': forms.URLInput(attrs={'class': 'form-control', 'placeholder': 'https://www.site.com'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notes sur le fournisseur'}),
            'actif': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }
        labels = {
            'nom': 'Nom du fournisseur',
            'contact': 'Personne de contact',
            'email': 'Email',
            'telephone': 'Téléphone',
            'adresse': 'Adresse',
            'specialite': 'Spécialité',
            'site_web': 'Site web',
            'notes': 'Notes',
            'actif': 'Fournisseur actif',
        }


class FactureFournisseurForm(forms.ModelForm):
    class Meta:
        model = FactureFournisseur
        fields = ['fournisseur', 'numero_facture', 'montant', 'date_facture', 'date_echeance', 'statut', 'description', 'fichier_facture']
        widgets = {
            'fournisseur': forms.Select(attrs={'class': 'form-control'}),
            'numero_facture': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Numéro de facture'}),
            'montant': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'date_facture': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_echeance': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description de la facture'}),
            'fichier_facture': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.jpg,.jpeg,.png'}),
        }
        labels = {
            'fournisseur': 'Fournisseur',
            'numero_facture': 'Numéro de facture',
            'montant': 'Montant (FCFA)',
            'date_facture': 'Date de facture',
            'date_echeance': 'Date d\'échéance',
            'statut': 'Statut',
            'description': 'Description',
            'fichier_facture': 'Fichier facture',
        }


# Formulaires pour les clients
class ClientForm(forms.ModelForm):
    class Meta:
        model = Client
        fields = ['nom', 'prenom', 'email', 'telephone', 'adresse', 'type_client', 'statut', 'profession', 'entreprise', 'notes']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de famille'}),
            'prenom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Prénom'}),
            'email': forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'email@client.com'}),
            'telephone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': '+221 XX XXX XX XX'}),
            'adresse': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Adresse complète'}),
            'type_client': forms.Select(attrs={'class': 'form-control'}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'profession': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Profession'}),
            'entreprise': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom de l\'entreprise'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Notes sur le client'}),
        }
        labels = {
            'nom': 'Nom de famille',
            'prenom': 'Prénom',
            'email': 'Email',
            'telephone': 'Téléphone',
            'adresse': 'Adresse',
            'type_client': 'Type de client',
            'statut': 'Statut',
            'profession': 'Profession',
            'entreprise': 'Entreprise',
            'notes': 'Notes',
        }


class PaiementForm(forms.ModelForm):
    class Meta:
        model = Paiement
        fields = ['client', 'montant', 'mode_paiement', 'date_paiement', 'statut', 'reference', 'description']
        widgets = {
            'client': forms.Select(attrs={'class': 'form-control'}),
            'montant': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01', 'min': '0'}),
            'mode_paiement': forms.Select(attrs={'class': 'form-control'}),
            'date_paiement': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'reference': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Référence du paiement'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description du paiement'}),
        }
        labels = {
            'client': 'Client',
            'montant': 'Montant (FCFA)',
            'mode_paiement': 'Mode de paiement',
            'date_paiement': 'Date de paiement',
            'statut': 'Statut',
            'reference': 'Référence',
            'description': 'Description',
        }


# Formulaires pour les rapports
class RapportForm(forms.ModelForm):
    class Meta:
        model = Rapport
        fields = ['nom', 'type_rapport', 'date_debut', 'date_fin', 'statut', 'description', 'fichier_rapport']
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Nom du rapport'}),
            'type_rapport': forms.Select(attrs={'class': 'form-control'}),
            'date_debut': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_fin': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Description du rapport'}),
            'fichier_rapport': forms.FileInput(attrs={'class': 'form-control', 'accept': '.pdf,.xlsx,.docx'}),
        }
        labels = {
            'nom': 'Nom du rapport',
            'type_rapport': 'Type de rapport',
            'date_debut': 'Date de début',
            'date_fin': 'Date de fin',
            'statut': 'Statut',
            'description': 'Description',
            'fichier_rapport': 'Fichier rapport',
        }


# Formulaires pour les équipements spécialisés
class MaterielInformatiqueForm(forms.ModelForm):
    class Meta:
        model = MaterielInformatique
        fields = ['nom', 'marque', 'modele', 'numero_serie', 'etat', 'localisation', 
                 'date_acquisition', 'prix_acquisition', 'responsable', 'notes']
        labels = {
            'nom': 'Nom de l\'équipement',
            'marque': 'Marque',
            'modele': 'Modèle',
            'numero_serie': 'Numéro de série',
            'etat': 'État',
            'localisation': 'Localisation',
            'date_acquisition': 'Date d\'acquisition',
            'prix_acquisition': 'Prix d\'acquisition',
            'responsable': 'Responsable',
            'notes': 'Notes',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'marque': forms.TextInput(attrs={'class': 'form-control'}),
            'modele': forms.TextInput(attrs={'class': 'form-control'}),
            'numero_serie': forms.TextInput(attrs={'class': 'form-control'}),
            'etat': forms.Select(attrs={'class': 'form-control'}),
            'localisation': forms.TextInput(attrs={'class': 'form-control'}),
            'date_acquisition': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'prix_acquisition': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'responsable': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class EquipementLaboratoireForm(forms.ModelForm):
    class Meta:
        model = EquipementLaboratoire
        fields = ['nom', 'marque', 'modele', 'type_labo', 'numero_serie', 'etat', 
                 'localisation', 'date_acquisition', 'prix_acquisition', 'responsable', 'notes']
        labels = {
            'nom': 'Nom de l\'équipement',
            'marque': 'Marque',
            'modele': 'Modèle',
            'type_labo': 'Type de laboratoire',
            'numero_serie': 'Numéro de série',
            'etat': 'État',
            'localisation': 'Localisation',
            'date_acquisition': 'Date d\'acquisition',
            'prix_acquisition': 'Prix d\'acquisition',
            'responsable': 'Responsable',
            'notes': 'Notes',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'marque': forms.TextInput(attrs={'class': 'form-control'}),
            'modele': forms.TextInput(attrs={'class': 'form-control'}),
            'type_labo': forms.Select(attrs={'class': 'form-control'}),
            'numero_serie': forms.TextInput(attrs={'class': 'form-control'}),
            'etat': forms.Select(attrs={'class': 'form-control'}),
            'localisation': forms.TextInput(attrs={'class': 'form-control'}),
            'date_acquisition': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'prix_acquisition': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'responsable': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class EquipementSportifForm(forms.ModelForm):
    class Meta:
        model = EquipementSportif
        fields = ['nom', 'marque', 'modele', 'categorie', 'etat', 'localisation', 
                 'date_acquisition', 'prix_acquisition', 'responsable', 'notes']
        labels = {
            'nom': 'Nom de l\'équipement',
            'marque': 'Marque',
            'modele': 'Modèle',
            'categorie': 'Catégorie',
            'etat': 'État',
            'localisation': 'Localisation',
            'date_acquisition': 'Date d\'acquisition',
            'prix_acquisition': 'Prix d\'acquisition',
            'responsable': 'Responsable',
            'notes': 'Notes',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'marque': forms.TextInput(attrs={'class': 'form-control'}),
            'modele': forms.TextInput(attrs={'class': 'form-control'}),
            'categorie': forms.Select(attrs={'class': 'form-control'}),
            'etat': forms.Select(attrs={'class': 'form-control'}),
            'localisation': forms.TextInput(attrs={'class': 'form-control'}),
            'date_acquisition': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'prix_acquisition': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'responsable': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class EquipementSecuriteForm(forms.ModelForm):
    class Meta:
        model = EquipementSecurite
        fields = ['nom', 'marque', 'modele', 'type_securite', 'numero_serie', 'etat', 
                 'localisation', 'date_acquisition', 'prix_acquisition', 'responsable', 'notes']
        labels = {
            'nom': 'Nom de l\'équipement',
            'marque': 'Marque',
            'modele': 'Modèle',
            'type_securite': 'Type de sécurité',
            'numero_serie': 'Numéro de série',
            'etat': 'État',
            'localisation': 'Localisation',
            'date_acquisition': 'Date d\'acquisition',
            'prix_acquisition': 'Prix d\'acquisition',
            'responsable': 'Responsable',
            'notes': 'Notes',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'marque': forms.TextInput(attrs={'class': 'form-control'}),
            'modele': forms.TextInput(attrs={'class': 'form-control'}),
            'type_securite': forms.Select(attrs={'class': 'form-control'}),
            'numero_serie': forms.TextInput(attrs={'class': 'form-control'}),
            'etat': forms.Select(attrs={'class': 'form-control'}),
            'localisation': forms.TextInput(attrs={'class': 'form-control'}),
            'date_acquisition': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'prix_acquisition': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'responsable': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }