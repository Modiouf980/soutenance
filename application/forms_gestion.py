from django import forms
from .models import Fourniture, Local, Travail, SystemeSecurite, ControleAcces, ControleHygiene


# Formulaires pour les fournitures et gestion
class FournitureForm(forms.ModelForm):
    class Meta:
        model = Fourniture
        fields = ['nom', 'quantite', 'unite', 'seuil', 'localisation', 'prix_unitaire', 'description']
        labels = {
            'nom': 'Nom de la fourniture',
            'quantite': 'Quantité',
            'unite': 'Unité',
            'seuil': 'Seuil d\'alerte',
            'localisation': 'Localisation',
            'prix_unitaire': 'Prix unitaire (FCFA)',
            'description': 'Description',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'quantite': forms.NumberInput(attrs={'class': 'form-control'}),
            'unite': forms.Select(attrs={'class': 'form-control'}),
            'seuil': forms.NumberInput(attrs={'class': 'form-control'}),
            'localisation': forms.TextInput(attrs={'class': 'form-control'}),
            'prix_unitaire': forms.NumberInput(attrs={'class': 'form-control', 'step': '0.01'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class LocalForm(forms.ModelForm):
    class Meta:
        model = Local
        fields = ['nom', 'type_local', 'capacite', 'surface', 'etat', 'description']
        labels = {
            'nom': 'Nom du local',
            'type_local': 'Type de local',
            'capacite': 'Capacité',
            'surface': 'Surface',
            'etat': 'État',
            'description': 'Description',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'type_local': forms.Select(attrs={'class': 'form-control'}),
            'capacite': forms.NumberInput(attrs={'class': 'form-control'}),
            'surface': forms.TextInput(attrs={'class': 'form-control'}),
            'etat': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class TravailForm(forms.ModelForm):
    class Meta:
        model = Travail
        fields = ['nom', 'type_travail', 'localisation', 'date_debut', 'date_fin', 'statut', 'description', 'responsable']
        labels = {
            'nom': 'Nom du travail',
            'type_travail': 'Type de travail',
            'localisation': 'Localisation',
            'date_debut': 'Date de début',
            'date_fin': 'Date de fin',
            'statut': 'Statut',
            'description': 'Description',
            'responsable': 'Responsable',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'type_travail': forms.Select(attrs={'class': 'form-control'}),
            'localisation': forms.TextInput(attrs={'class': 'form-control'}),
            'date_debut': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'date_fin': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
            'responsable': forms.Select(attrs={'class': 'form-control'}),
        }


class SystemeSecuriteForm(forms.ModelForm):
    class Meta:
        model = SystemeSecurite
        fields = ['nom', 'type_systeme', 'etat', 'localisation', 'derniere_verification', 'prochaine_verification', 'responsable', 'notes']
        labels = {
            'nom': 'Nom du système',
            'type_systeme': 'Type de système',
            'etat': 'État',
            'localisation': 'Localisation',
            'derniere_verification': 'Dernière vérification',
            'prochaine_verification': 'Prochaine vérification',
            'responsable': 'Responsable',
            'notes': 'Notes',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'type_systeme': forms.Select(attrs={'class': 'form-control'}),
            'etat': forms.Select(attrs={'class': 'form-control'}),
            'localisation': forms.TextInput(attrs={'class': 'form-control'}),
            'derniere_verification': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'prochaine_verification': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'responsable': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }


class ControleAccesForm(forms.ModelForm):
    class Meta:
        model = ControleAcces
        fields = ['local', 'type_local', 'acces_autorise', 'horaires', 'derniere_activite', 'statut', 'responsable']
        labels = {
            'local': 'Local',
            'type_local': 'Type de local',
            'acces_autorise': 'Accès autorisé',
            'horaires': 'Horaires',
            'derniere_activite': 'Dernière activité',
            'statut': 'Statut',
            'responsable': 'Responsable',
        }
        widgets = {
            'local': forms.TextInput(attrs={'class': 'form-control'}),
            'type_local': forms.TextInput(attrs={'class': 'form-control'}),
            'acces_autorise': forms.TextInput(attrs={'class': 'form-control'}),
            'horaires': forms.TextInput(attrs={'class': 'form-control'}),
            'derniere_activite': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'responsable': forms.Select(attrs={'class': 'form-control'}),
        }


class ControleHygieneForm(forms.ModelForm):
    class Meta:
        model = ControleHygiene
        fields = ['nom', 'type_controle', 'localisation', 'statut', 'dernier_controle', 'prochain_controle', 'responsable', 'notes']
        labels = {
            'nom': 'Nom du contrôle',
            'type_controle': 'Type de contrôle',
            'localisation': 'Localisation',
            'statut': 'Statut',
            'dernier_controle': 'Dernier contrôle',
            'prochain_controle': 'Prochain contrôle',
            'responsable': 'Responsable',
            'notes': 'Notes',
        }
        widgets = {
            'nom': forms.TextInput(attrs={'class': 'form-control'}),
            'type_controle': forms.Select(attrs={'class': 'form-control'}),
            'localisation': forms.TextInput(attrs={'class': 'form-control'}),
            'statut': forms.Select(attrs={'class': 'form-control'}),
            'dernier_controle': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'prochain_controle': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'responsable': forms.Select(attrs={'class': 'form-control'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3}),
        }
