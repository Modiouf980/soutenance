from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.utils import timezone
from datetime import datetime, timedelta
from django.db.models import Q, Count
from .models import Professeur, Eleve, Classe, AnneeScolaire

# Modèles temporaires pour les absences (à remplacer par les vrais modèles)
class Absence:
    def __init__(self, eleve, classe, professeur, date_absence, motif="", justifiee=False):
        self.eleve = eleve
        self.classe = classe
        self.professeur = professeur
        self.date_absence = date_absence
        self.motif = motif
        self.justifiee = justifiee
        self.date_creation = timezone.now()

class Presence:
    def __init__(self, eleve, classe, professeur, date_presence, statut="present"):
        self.eleve = eleve
        self.classe = classe
        self.professeur = professeur
        self.date_presence = date_presence
        self.statut = statut
        self.date_creation = timezone.now()

@login_required(login_url='connexion_unifiee')
def signaler_absence(request):
    """Vue pour signaler une absence d'élève"""
    try:
        professeur = Professeur.objects.get(user=request.user)
        
        if request.method == 'POST':
            eleve_id = request.POST.get('eleve_id')
            classe_id = request.POST.get('classe_id')
            date_absence = request.POST.get('date_absence')
            heure_debut = request.POST.get('heure_debut')
            heure_fin = request.POST.get('heure_fin')
            motif = request.POST.get('motif', '')
            
            if eleve_id and classe_id and date_absence:
                eleve = get_object_or_404(Eleve, id=eleve_id)
                classe = get_object_or_404(Classe, id=classe_id)
                
                # Ici, vous devriez sauvegarder dans la vraie base de données
                # Pour l'instant, on simule juste
                messages.success(request, f"Absence de {eleve.nom} {eleve.prenom} signalée avec succès!")
                return redirect('gerer_absences')
            else:
                messages.error(request, "Veuillez remplir tous les champs obligatoires.")
        
        # Récupérer les classes du professeur
        annee_active = AnneeScolaire.objects.filter(active=True).first()
        classes = Classe.objects.filter(
            professeurs=professeur,
            annee_scolaire=annee_active
        ).prefetch_related('eleves')
        
        context = {
            'professeur': professeur,
            'classes': classes,
            'annee_active': annee_active
        }
        return render(request, 'absences/signaler_absence.html', context)
        
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')

@login_required(login_url='connexion_unifiee')
def gerer_absences(request):
    """Vue pour gérer les absences"""
    try:
        professeur = Professeur.objects.get(user=request.user)
        
        # Récupérer les classes du professeur
        annee_active = AnneeScolaire.objects.filter(active=True).first()
        classes = Classe.objects.filter(
            professeurs=professeur,
            annee_scolaire=annee_active
        ).prefetch_related('eleves')
        
        # Récupérer les absences récentes (simulation)
        absences_recentes = []
        for classe in classes:
            for eleve in classe.eleves.all()[:3]:  # Limite pour la démo
                absences_recentes.append({
                    'eleve': eleve,
                    'classe': classe,
                    'date_absence': timezone.now().date() - timedelta(days=1),
                    'motif': 'Absence non justifiée',
                    'justifiee': False
                })
        
        context = {
            'professeur': professeur,
            'classes': classes,
            'absences_recentes': absences_recentes,
            'annee_active': annee_active
        }
        return render(request, 'absences/gerer_absences.html', context)
        
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')

@login_required(login_url='connexion_unifiee')
def marquer_presence(request):
    """Vue pour marquer les présences"""
    try:
        professeur = Professeur.objects.get(user=request.user)
        
        if request.method == 'POST':
            classe_id = request.POST.get('classe_id')
            date_presence = request.POST.get('date_presence')
            
            if classe_id and date_presence:
                classe = get_object_or_404(Classe, id=classe_id)
                # Traitement des présences
                messages.success(request, f"Présences marquées pour la classe {classe.nom}")
                return redirect('marquer_presence')
        
        # Récupérer les classes du professeur
        annee_active = AnneeScolaire.objects.filter(active=True).first()
        classes = Classe.objects.filter(
            professeurs=professeur,
            annee_scolaire=annee_active
        ).prefetch_related('eleves')
        
        context = {
            'professeur': professeur,
            'classes': classes,
            'annee_active': annee_active
        }
        return render(request, 'absences/marquer_presence.html', context)
        
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')

@login_required(login_url='connexion_unifiee')
def statistiques_absences(request):
    """Vue pour afficher les statistiques d'absences"""
    try:
        professeur = Professeur.objects.get(user=request.user)
        
        # Récupérer les classes du professeur
        annee_active = AnneeScolaire.objects.filter(active=True).first()
        classes = Classe.objects.filter(
            professeurs=professeur,
            annee_scolaire=annee_active
        ).prefetch_related('eleves')
        
        # Statistiques simulées
        stats = {
            'total_absences': 15,
            'absences_justifiees': 8,
            'absences_non_justifiees': 7,
            'taux_absentéisme': 12.5,
            'eleves_plus_absents': [
                {'nom': 'Dupont', 'prenom': 'Jean', 'absences': 5},
                {'nom': 'Martin', 'prenom': 'Marie', 'absences': 3},
            ]
        }
        
        context = {
            'professeur': professeur,
            'classes': classes,
            'stats': stats,
            'annee_active': annee_active
        }
        return render(request, 'absences/statistiques_absences.html', context)
        
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')

def get_eleves_classe(request, classe_id):
    """API pour récupérer les élèves d'une classe"""
    try:
        classe = get_object_or_404(Classe, id=classe_id)
        eleves = []
        for eleve in classe.eleves.all():
            eleves.append({
                'id': eleve.id,
                'nom': eleve.nom,
                'prenom': eleve.prenom,
                'email': eleve.email
            })
        return JsonResponse({'eleves': eleves})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)
