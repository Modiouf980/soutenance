from django.shortcuts import render, redirect
from django.contrib import messages
from .models import (
    Proviseur, Censeur, Secretaire, SecretaireGeneral, 
    Comptable, Gestionnaire, Bibliothecaire
)


def dashboard_proviseur(request):
    """Dashboard pour le Proviseur avec accès complet et notifications"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        proviseur = Proviseur.objects.get(user=request.user)
        # Récupérer les notifications non lues
        from .models import Notification
        notifications_non_lues = Notification.objects.filter(destinataire=proviseur, lue=False).count()
        # Récupérer les dernières notifications
        dernieres_notifications = Notification.objects.filter(destinataire=proviseur).order_by('-date_creation')[:5]
        
        context = {
            'user': request.user,
            'role': 'Proviseur',
            'profile': proviseur,
            'notifications_non_lues': notifications_non_lues,
            'dernieres_notifications': dernieres_notifications,
        }
        
        return render(request, 'dashboards/dashboard_proviseur.html', context)
    except Proviseur.DoesNotExist:
        messages.error(request, "Accès non autorisé")
        return redirect('connexion_unifiee')


def dashboard_censeur(request):
    """Dashboard pour le Censeur avec accès pédagogique"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        censeur = Censeur.objects.get(user=request.user)
        return render(request, 'dashboards/dashboard_censeur.html', {'user': request.user})
    except Censeur.DoesNotExist:
        messages.error(request, "Accès non autorisé")
        return redirect('connexion_unifiee')


def dashboard_secretaire(request):
    """Dashboard pour le Secrétaire avec accès administratif"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        secretaire = Secretaire.objects.get(user=request.user)
        return render(request, 'dashboard_secretaire.html', {'user': request.user})
    except Secretaire.DoesNotExist:
        messages.error(request, "Accès non autorisé")
        return redirect('connexion_unifiee')


def dashboard_secretaire_general(request):
    """Dashboard pour le Secrétaire Général avec accès de coordination"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        secretaire_general = SecretaireGeneral.objects.get(user=request.user)
        return render(request, 'dashboards/dashboard_secretaire_general.html', {'user': request.user})
    except SecretaireGeneral.DoesNotExist:
        messages.error(request, "Accès non autorisé")
        return redirect('connexion_unifiee')


def dashboard_comptable_new(request):
    """Dashboard pour le Comptable avec accès financier"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        comptable = Comptable.objects.get(user=request.user)
        return render(request, 'dashboard_comptable_new.html', {'user': request.user})
    except Comptable.DoesNotExist:
        messages.error(request, "Accès non autorisé")
        return redirect('connexion_unifiee')


def dashboard_gestionnaire(request):
    """Dashboard pour le Gestionnaire avec accès administratif et logistique"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        gestionnaire = Gestionnaire.objects.get(user=request.user)
        return render(request, 'dashboards/dashboard_gestionnaire.html', {'user': request.user})
    except Gestionnaire.DoesNotExist:
        messages.error(request, "Accès non autorisé")
        return redirect('connexion_unifiee')


def dashboard_bibliothecaire(request):
    """Dashboard pour le Bibliothécaire avec accès aux ressources documentaires"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        from .models import Bibliothecaire, Eleve, Classe, AnneeScolaire, Ressource, Livre, Document
        from django.db.models import Count, Q
        from datetime import datetime, timedelta
        
        bibliothecaire = Bibliothecaire.objects.get(user=request.user)
        
        # Statistiques générales
        total_eleves = Eleve.objects.count()
        total_classes = Classe.objects.count()
        annee_active = AnneeScolaire.objects.filter(active=True).first()
        
        # Statistiques des ressources
        total_ressources = Ressource.objects.count() + Livre.objects.count() + Document.objects.count()
        ressources_recentes = Ressource.objects.filter(
            date_ajout__gte=datetime.now() - timedelta(days=30)
        ).count()
        
        # Ressources par catégorie
        ressources_par_categorie = Ressource.objects.values('type_ressource').annotate(
            count=Count('id')
        ).order_by('-count')[:5]
        
        # Ressources les plus consultées (simulation)
        ressources_populaires = Ressource.objects.all()[:5]
        
        # Activités récentes (simulation)
        activites_recentes = [
            {'titre': 'Nouveau livre ajouté', 'date': '2024-01-15', 'type': 'ajout'},
            {'titre': 'Rapport mensuel généré', 'date': '2024-01-14', 'type': 'rapport'},
            {'titre': 'Mise à jour catalogue', 'date': '2024-01-13', 'type': 'mise_a_jour'},
        ]
        
        # Prochaines échéances
        prochaines_echeances = [
            {'titre': 'Inventaire trimestriel', 'date': '2024-01-20', 'priorite': 'haute'},
            {'titre': 'Rapport d\'activité', 'date': '2024-01-25', 'priorite': 'moyenne'},
            {'titre': 'Formation nouveaux outils', 'date': '2024-01-30', 'priorite': 'basse'},
        ]
        
        context = {
            'user': request.user,
            'bibliothecaire': bibliothecaire,
            'total_eleves': total_eleves,
            'total_classes': total_classes,
            'total_ressources': total_ressources,
            'ressources_recentes': ressources_recentes,
            'ressources_par_categorie': list(ressources_par_categorie),
            'ressources_populaires': ressources_populaires,
            'activites_recentes': activites_recentes,
            'prochaines_echeances': prochaines_echeances,
        }
        
        return render(request, 'dashboards/dashboard_bibliothecaire.html', context)
    except Bibliothecaire.DoesNotExist:
        messages.error(request, "Accès non autorisé")
        return redirect('connexion_unifiee')






