from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import HttpResponseRedirect, JsonResponse
from django.urls import reverse
from django.utils import timezone
from application.models import (
    Proviseur, Censeur, SecretaireGeneral, Gestionnaire, 
    Comptable, Admin, Notification
)

def connexion_intelligente(request):
    """Vue de connexion intelligente qui redirige vers le bon dashboard selon le rôle"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        role = request.POST.get('role')
        
        if not email or not password or not role:
            messages.error(request, 'Tous les champs sont requis.')
            return render(request, 'connexion_unifiee.html')
        
        # Authentifier l'utilisateur
        user = authenticate(request, username=email, password=password)
        
        if user is not None:
            if user.is_active:
                login(request, user)
                
                # Détecter automatiquement le rôle et rediriger
                dashboard_url = detecter_et_rediriger_role(user, role)
                
                if dashboard_url:
                    return redirect(dashboard_url)
                else:
                    messages.error(request, 'Rôle non reconnu ou utilisateur non autorisé.')
                    return render(request, 'connexion_unifiee.html')
            else:
                messages.error(request, 'Compte désactivé.')
        else:
            messages.error(request, 'Identifiants invalides.')
    
    return render(request, 'connexion_unifiee.html')

def detecter_et_rediriger_role(user, role_selectionne):
    """Détecte le rôle de l'utilisateur et retourne l'URL du dashboard approprié"""
    
    # Vérifier les profils dans l'ordre de priorité
    try:
        # 1. Vérifier si c'est un Admin
        if Admin.objects.filter(user=user).exists():
            return '/admin_unifie/'  # Accès complet au dashboard admin
    except:
        pass
    
    try:
        # 2. Vérifier si c'est un Proviseur
        if Proviseur.objects.filter(user=user).exists():
            return '/admin_unifie/'  # Accès complet au dashboard admin
    except:
        pass
    
    try:
        # 3. Vérifier si c'est un Censeur
        if Censeur.objects.filter(user=user).exists():
            return '/dashboard_censeur/'  # Dashboard spécifique au censeur
    except:
        pass
    
    try:
        # 4. Vérifier si c'est un Secrétaire Général
        if SecretaireGeneral.objects.filter(user=user).exists():
            return '/dashboard_secretaire_general/'  # Dashboard spécifique au secretaire general
    except:
        pass
    
    try:
        # 5. Vérifier si c'est un Gestionnaire
        if Gestionnaire.objects.filter(user=user).exists():
            return '/dashboard_gestionnaire/'  # Dashboard spécifique au gestionnaire
    except:
        pass
    
    try:
        # 6. Vérifier si c'est un Comptable
        if Comptable.objects.filter(user=user).exists():
            return '/dashboard_comptable/'  # Dashboard spécifique au comptable
    except:
        pass
    

    
    # Si aucun rôle n'est trouvé, rediriger vers le dashboard admin unifié
    # qui gérera automatiquement la redirection selon les permissions
    return '/admin_unifie/'

@login_required
def dashboard_admin_unifie(request):
    """Dashboard admin unifié avec toutes les fonctionnalités"""
    user = request.user
    
    # Vérifier si l'utilisateur a les permissions admin
    if not (user.is_superuser or user.is_staff):
        messages.error(request, 'Accès non autorisé.')
        return redirect('connexion_unifiee')
    
    context = {
        'user': user,
        'is_admin': True,
        'fonctionnalites': [
            'Gestion des utilisateurs',
            'Gestion des rôles',
            'Configuration système',
            'Statistiques globales',
            'Maintenance système',
            'Sécurité et permissions'
        ]
    }
    
    return render(request, 'dashboards/dashboard_admin_unifie.html', context)

@login_required
def dashboard_proviseur(request):
    """Dashboard spécifique au Proviseur"""
    user = request.user
    
    try:
        proviseur = Proviseur.objects.get(user=user)
        # Récupérer les notifications non lues
        notifications_non_lues = Notification.objects.filter(destinataire=proviseur, lue=False).count()
        # Récupérer les dernières notifications
        dernieres_notifications = Notification.objects.filter(destinataire=proviseur).order_by('-date_creation')[:5]
    except Proviseur.DoesNotExist:
        messages.error(request, 'Profil Proviseur non trouvé.')
        return redirect('connexion_unifiee')
    
    context = {
        'user': user,
        'role': 'Proviseur',
        'profile': proviseur,
        'notifications_non_lues': notifications_non_lues,
        'dernieres_notifications': dernieres_notifications,
        'fonctionnalites': [
            'Gestion de l\'établissement',
            'Gestion du personnel',
            'Gestion des classes',
            'Gestion des élèves',
            'Gestion des examens',
            'Rapports et statistiques',
            'Configuration générale'
        ]
    }
    
    return render(request, 'dashboards/dashboard_proviseur.html', context)

@login_required
def dashboard_censeur(request):
    """Dashboard spécifique au Censeur"""
    user = request.user
    
    try:
        censeur = Censeur.objects.get(user=user)
    except Censeur.DoesNotExist:
        messages.error(request, 'Profil Censeur non trouvé.')
        return redirect('connexion_unifiee')
    
    context = {
        'user': user,
        'role': 'Censeur',
        'profile': censeur,
        'fonctionnalites': [
            'Gestion pédagogique',

            'Gestion des classes',
            'Gestion des matières',
            'Gestion des évaluations',
            'Suivi des élèves',
            'Discipline et sanctions'
        ]
    }
    
    return render(request, 'dashboards/dashboard_censeur.html', context)

@login_required
def dashboard_secretaire(request):
    """Dashboard spécifique au Secrétaire Général"""
    user = request.user
    
    try:
        secretaire = SecretaireGeneral.objects.get(user=user)
    except SecretaireGeneral.DoesNotExist:
        messages.error(request, 'Profil Secrétaire Général non trouvé.')
        return redirect('connexion_unifiee')
    
    context = {
        'user': user,
        'role': 'Secrétaire Général',
        'profile': secretaire,
        'fonctionnalites': [
            'Gestion des élèves',
            'Gestion des inscriptions',
            'Gestion des documents',
            'Communication interne',
            'Gestion des réunions',
            'Archivage',
            'Accueil et renseignements'
        ]
    }
    
    return render(request, 'dashboards/dashboard_secretaire.html', context)

@login_required
def dashboard_gestionnaire(request):
    """Dashboard spécifique au Gestionnaire"""
    user = request.user
    
    try:
        gestionnaire = Gestionnaire.objects.get(user=user)
    except Gestionnaire.DoesNotExist:
        messages.error(request, 'Profil Gestionnaire non trouvé.')
        return redirect('connexion_unifiee')
    
    context = {
        'user': user,
        'role': 'Gestionnaire',
        'profile': gestionnaire,
        'fonctionnalites': [
            'Gestion des ressources',
            'Maintenance des équipements',
            'Gestion des locaux',
            'Gestion du budget',
            'Gestion des fournitures',
            'Planification des travaux',
            'Inventaire'
        ]
    }
    
    return render(request, 'dashboards/dashboard_gestionnaire.html', context)

@login_required
def dashboard_comptable(request):
    """Dashboard spécifique au Comptable"""
    user = request.user
    
    try:
        comptable = Comptable.objects.get(user=user)
    except Comptable.DoesNotExist:
        messages.error(request, 'Profil Comptable non trouvé.')
        return redirect('connexion_unifiee')
    
    # Calculer les statistiques financières
    from django.db.models import Sum
    from application.models import Budget, Depense
    
    # Budget total (recettes prévues)
    budget_total = Budget.objects.filter(
        type_budget='recette'
    ).aggregate(total=Sum('montant'))['total'] or 0
    
    # Total des dépenses
    total_depenses = Depense.objects.aggregate(total=Sum('montant'))['total'] or 0
    
    # Total des recettes (budgets de type recette réalisés)
    total_recettes = Budget.objects.filter(
        type_budget='recette',
        realise=True
    ).aggregate(total=Sum('montant'))['total'] or 0
    
    # Bénéfice (recettes - dépenses)
    benefice = total_recettes - total_depenses
    
    context = {
        'user': user,
        'role': 'Comptable',
        'profile': comptable,
        'budget_total': budget_total,
        'total_depenses': total_depenses,
        'total_recettes': total_recettes,
        'benefice': benefice,
        'fonctionnalites': [
            'Gestion des budgets',
            'Suivi des dépenses',
            'Rapports financiers',
            'Planification financière',
            'Gestion des documents',
            'Administration des rôles'
        ]
    }
    
    return render(request, 'dashboards/dashboard_comptable.html', context)





# Vues pour la gestion des notifications du proviseur
@login_required
def notifications_proviseur(request):
    """Vue pour afficher les notifications du proviseur"""
    try:
        proviseur = Proviseur.objects.get(user=request.user)
        notifications = Notification.objects.filter(destinataire=proviseur).order_by('-date_creation')
        
        context = {
            'notifications': notifications,
            'notifications_non_lues': notifications.filter(lue=False).count(),
            'user': request.user,
            'role': 'Proviseur'
        }
        
        return render(request, 'notifications_proviseur.html', context)
    except Proviseur.DoesNotExist:
        messages.error(request, 'Accès non autorisé.')
        return redirect('connexion_unifiee')

@login_required
def marquer_notification_lue(request, notification_id):
    """Marque une notification comme lue"""
    try:
        notification = Notification.objects.get(id=notification_id, destinataire__user=request.user)
        notification.marquer_comme_lue()
        return JsonResponse({'success': True})
    except Notification.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Notification non trouvée'})

@login_required
def marquer_toutes_notifications_lues(request):
    """Marque toutes les notifications comme lues"""
    try:
        proviseur = Proviseur.objects.get(user=request.user)
        Notification.objects.filter(destinataire=proviseur, lue=False).update(
            lue=True, 
            date_lecture=timezone.now()
        )
        return JsonResponse({'success': True})
    except Proviseur.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Proviseur non trouvé'})

@login_required
def api_notifications_proviseur(request):
    """API pour récupérer les notifications du proviseur"""
    try:
        proviseur = Proviseur.objects.get(user=request.user)
        notifications = Notification.objects.filter(destinataire=proviseur).order_by('-date_creation')[:10]
        
        notifications_data = []
        for notif in notifications:
            notifications_data.append({
                'id': notif.id,
                'type': notif.get_type_display(),
                'titre': notif.titre,
                'message': notif.message,
                'date_creation': notif.date_creation.strftime('%d/%m/%Y %H:%M'),
                'lue': notif.lue,
                'lien_objet': notif.lien_objet,
                'expediteur': notif.expediteur.get_full_name() or notif.expediteur.username
            })
        
        return JsonResponse({
            'success': True,
            'notifications': notifications_data,
            'total_non_lues': Notification.objects.filter(destinataire=proviseur, lue=False).count()
        })
    except Proviseur.DoesNotExist:
        return JsonResponse({'success': False, 'error': 'Proviseur non trouvé'})
