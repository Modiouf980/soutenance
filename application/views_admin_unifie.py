from django.shortcuts import render, redirect
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .permissions import get_user_role, get_user_permissions, get_role_info, get_available_sections, has_permission

@login_required
def admin_dashboard_unifie(request):
    """Vue pour le dashboard admin unifié avec permissions basées sur les rôles"""
    
    # Vérifier si l'utilisateur a un rôle administratif
    user_role = get_user_role(request.user)
    
    if not user_role:
        messages.error(request, "Vous n'avez pas les droits d'accès au système administratif.")
        return redirect('connexion_unifiee')
    
    # Récupérer les informations du rôle
    role_info = get_role_info(request.user)
    user_permissions = get_user_permissions(request.user)
    available_sections = get_available_sections(request.user)
    
    # Vérifier si l'utilisateur est proviseur ou admin (accès complet)
    is_proviseur_or_admin = user_role in ['proviseur', 'admin']
    has_admin_access = user_permissions.get('dashboard_admin_complet', False)
    can_see_all_dashboards = user_permissions.get('voir_tous_dashboards', False)
    
    # Si l'utilisateur n'est pas proviseur/admin, rediriger vers le dashboard spécifique
    if not is_proviseur_or_admin and not has_admin_access:
        # Rediriger vers le dashboard spécifique au rôle
        return redirect('role_specific_dashboard')
    
    # Récupérer les notifications si l'utilisateur est proviseur
    notifications_non_lues = 0
    dernieres_notifications = []
    
    if user_role == 'proviseur':
        try:
            from application.models import Proviseur, Notification
            proviseur = Proviseur.objects.get(user=request.user)
            notifications_non_lues = Notification.objects.filter(destinataire=proviseur, lue=False).count()
            dernieres_notifications = Notification.objects.filter(destinataire=proviseur).order_by('-date_creation')[:5]
        except:
            pass
    
    # Préparer le contexte pour le template
    context = {
        'user': request.user,
        'role_info': role_info,
        'user_permissions': user_permissions,
        'available_sections': available_sections,
        'has_full_access': user_permissions.get('dashboard_complet', False),
        'has_admin_access': has_admin_access,
        'can_see_all_dashboards': can_see_all_dashboards,
        'is_proviseur_or_admin': is_proviseur_or_admin,
        'can_manage_users': user_permissions.get('gestion_utilisateurs', False),
        'can_manage_finance': user_permissions.get('gestion_financiere', False),
        'can_manage_pedagogy': user_permissions.get('gestion_pedagogique', False),
        'can_manage_admin': user_permissions.get('gestion_administrative', False),
        'can_manage_inscriptions': user_permissions.get('gestion_inscriptions', False),
        'can_manage_evaluations': user_permissions.get('gestion_evaluations', False),
        'can_manage_budget': user_permissions.get('gestion_budget', False),
        'can_manage_schedule': user_permissions.get('gestion_emplois_temps', False),
        'can_manage_library': user_permissions.get('gestion_bibliotheque', False),
        'can_manage_maintenance': user_permissions.get('gestion_maintenance', False),
        'can_manage_security': user_permissions.get('gestion_securite', False),
        'can_view_reports': user_permissions.get('rapports_complets', False),
        'can_manage_system': user_permissions.get('parametres_systeme', False),
        'notifications_non_lues': notifications_non_lues,
        'dernieres_notifications': dernieres_notifications,
    }
    
    return render(request, 'admin_dashboard.html', context)

@login_required
def role_specific_dashboard(request):
    """Vue pour afficher le dashboard spécifique selon le rôle de l'utilisateur"""
    
    user_role = get_user_role(request.user)
    
    if not user_role:
        messages.error(request, "Vous n'avez pas les droits d'accès au système.")
        return redirect('connexion_unifiee')
    
    # Récupérer les informations du rôle
    role_info = get_role_info(request.user)
    user_permissions = get_user_permissions(request.user)
    
    # Vérifier si l'utilisateur a accès au dashboard admin complet
    has_admin_access = user_permissions.get('dashboard_admin_complet', False)
    
    # Si l'utilisateur a accès au dashboard admin complet, rediriger
    if has_admin_access:
        return redirect('admin_dashboard_unifie')
    
    # Préparer le contexte avec seulement les permissions du rôle
    context = {
        'user': request.user,
        'role_info': role_info,
        'user_permissions': user_permissions,
        'user_role': user_role,
        'can_manage_users': user_permissions.get('gestion_utilisateurs', False),
        'can_manage_finance': user_permissions.get('gestion_financiere', False),
        'can_manage_pedagogy': user_permissions.get('gestion_pedagogique', False),
        'can_manage_admin': user_permissions.get('gestion_administrative', False),
        'can_manage_inscriptions': user_permissions.get('gestion_inscriptions', False),
        'can_manage_evaluations': user_permissions.get('gestion_evaluations', False),
        'can_manage_budget': user_permissions.get('gestion_budget', False),
        'can_manage_schedule': user_permissions.get('gestion_emplois_temps', False),
        'can_manage_library': user_permissions.get('gestion_bibliotheque', False),
        'can_manage_maintenance': user_permissions.get('gestion_maintenance', False),
        'can_manage_security': user_permissions.get('gestion_securite', False),
        'can_view_reports': user_permissions.get('rapports_complets', False),
        'can_manage_system': user_permissions.get('parametres_systeme', False),
    }
    
    return render(request, 'role_specific_dashboard.html', context)

def admin_stats(request):
    """Vue pour afficher les statistiques du système admin"""
    # Ici vous pouvez ajouter la logique pour récupérer les vraies statistiques
    stats = {
        'total_users': 150,
        'active_sessions': 25,
        'system_health': 'Excellent',
        'last_backup': '2024-12-27 10:30:00'
    }
    return render(request, 'admin_stats.html', {'stats': stats})
