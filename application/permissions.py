"""
Système de permissions pour les rôles administratifs
"""

# Définition des permissions pour chaque rôle
ROLE_PERMISSIONS = {
    'proviseur': {
        'name': 'Proviseur',
        'description': 'Chef d\'établissement - Accès complet à toutes les fonctionnalités',
        'permissions': {
            'dashboard_complet': True,
            'dashboard_admin_complet': True,  # Accès complet au dashboard admin
            'gestion_utilisateurs': True,
            'gestion_financiere': True,
            'gestion_pedagogique': True,
            'gestion_administrative': True,
            'rapports_complets': True,
            'parametres_systeme': True,
            'gestion_inscriptions': True,
            'gestion_evaluations': True,
            'gestion_budget': True,
            'gestion_emplois_temps': True,
            'gestion_bibliotheque': True,
            'gestion_maintenance': True,
            'gestion_securite': True,
            'voir_tous_dashboards': True,  # Peut voir tous les dashboards
        }
    },
    'censeur': {
        'name': 'Censeur',
        'description': 'Adjoint au proviseur - Accès aux fonctionnalités pédagogiques et administratives',
        'permissions': {
            'dashboard_complet': False,
            'dashboard_admin_complet': False,  # Pas d'accès au dashboard admin complet
            'gestion_utilisateurs': False,
            'gestion_financiere': False,
            'gestion_pedagogique': True,
            'gestion_administrative': True,
            'rapports_complets': False,
            'parametres_systeme': False,
            'gestion_inscriptions': True,
            'gestion_evaluations': True,
            'gestion_budget': False,
            'gestion_emplois_temps': True,
            'gestion_bibliotheque': False,
            'gestion_maintenance': False,
            'gestion_securite': False,
            'voir_tous_dashboards': False,  # Ne peut voir que son dashboard
        }
    },
    'secretaire_general': {
        'name': 'Secrétaire Général',
        'description': 'Coordination administrative - Accès aux fonctionnalités administratives',
        'permissions': {
            'dashboard_complet': False,
            'dashboard_admin_complet': False,
            'gestion_utilisateurs': False,
            'gestion_financiere': False,
            'gestion_pedagogique': False,
            'gestion_administrative': True,
            'rapports_complets': False,
            'parametres_systeme': False,
            'gestion_inscriptions': True,
            'gestion_evaluations': False,
            'gestion_budget': False,
            'gestion_emplois_temps': False,
            'gestion_bibliotheque': False,
            'gestion_maintenance': False,
            'gestion_securite': False,
            'voir_tous_dashboards': False,
        }
    },
    'comptable': {
        'name': 'Comptable',
        'description': 'Gestion financière - Accès aux fonctionnalités financières uniquement',
        'permissions': {
            'dashboard_complet': False,
            'dashboard_admin_complet': False,
            'gestion_utilisateurs': False,
            'gestion_financiere': True,
            'gestion_pedagogique': False,
            'gestion_administrative': False,
            'rapports_complets': False,
            'parametres_systeme': False,
            'gestion_inscriptions': False,
            'gestion_evaluations': False,
            'gestion_budget': True,
            'gestion_emplois_temps': False,
            'gestion_bibliotheque': False,
            'gestion_maintenance': False,
            'gestion_securite': False,
            'voir_tous_dashboards': False,
        }
    },
    'gestionnaire': {
        'name': 'Gestionnaire',
        'description': 'Gestion administrative et logistique - Accès limité aux fonctionnalités de gestion',
        'permissions': {
            'dashboard_complet': False,
            'dashboard_admin_complet': False,
            'gestion_utilisateurs': False,
            'gestion_financiere': False,
            'gestion_pedagogique': False,
            'gestion_administrative': True,
            'rapports_complets': False,
            'parametres_systeme': False,
            'gestion_inscriptions': False,
            'gestion_evaluations': False,
            'gestion_budget': False,
            'gestion_emplois_temps': False,
            'gestion_bibliotheque': False,
            'gestion_maintenance': True,
            'gestion_securite': False,
            'voir_tous_dashboards': False,
        }
    },
    'bibliothecaire': {
        'name': 'Bibliothécaire',
        'description': 'Gestion de la bibliothèque - Accès aux fonctionnalités de bibliothèque uniquement',
        'permissions': {
            'dashboard_complet': False,
            'dashboard_admin_complet': False,
            'gestion_utilisateurs': False,
            'gestion_financiere': False,
            'gestion_pedagogique': False,
            'gestion_administrative': False,
            'rapports_complets': False,
            'parametres_systeme': False,
            'gestion_inscriptions': False,
            'gestion_evaluations': False,
            'gestion_budget': False,
            'gestion_emplois_temps': False,
            'gestion_bibliotheque': True,
            'gestion_maintenance': False,
            'gestion_securite': False,
            'voir_tous_dashboards': False,
        }
    },
    'admin': {
        'name': 'Administrateur',
        'description': 'Administrateur système - Accès complet à toutes les fonctionnalités',
        'permissions': {
            'dashboard_complet': True,
            'dashboard_admin_complet': True,
            'gestion_utilisateurs': True,
            'gestion_financiere': True,
            'gestion_pedagogique': True,
            'gestion_administrative': True,
            'rapports_complets': True,
            'parametres_systeme': True,
            'gestion_inscriptions': True,
            'gestion_evaluations': True,
            'gestion_budget': True,
            'gestion_emplois_temps': True,
            'gestion_bibliotheque': True,
            'gestion_maintenance': True,
            'gestion_securite': True,
            'voir_tous_dashboards': True,
        }
    },

}

def get_user_role(user):
    """
    Détermine le rôle de l'utilisateur en vérifiant ses profils
    """
    if hasattr(user, 'proviseur_profile'):
        return 'proviseur'
    elif hasattr(user, 'censeur_profile'):
        return 'censeur'
    elif hasattr(user, 'secretaire_general_profile'):
        return 'secretaire_general'
    elif hasattr(user, 'comptable_profile'):
        return 'comptable'
    elif hasattr(user, 'gestionnaire_profile'):
        return 'gestionnaire'
    elif hasattr(user, 'bibliothecaire_profile'):
        return 'bibliothecaire'
    elif hasattr(user, 'admin_profile'):
        return 'admin'

    else:
        return None

def get_user_permissions(user):
    """
    Récupère les permissions de l'utilisateur basées sur son rôle
    """
    role = get_user_role(user)
    if role and role in ROLE_PERMISSIONS:
        return ROLE_PERMISSIONS[role]['permissions']
    return {}

def has_permission(user, permission_name):
    """
    Vérifie si l'utilisateur a une permission spécifique
    """
    permissions = get_user_permissions(user)
    return permissions.get(permission_name, False)

def get_role_info(user):
    """
    Récupère les informations du rôle de l'utilisateur
    """
    role = get_user_role(user)
    if role and role in ROLE_PERMISSIONS:
        return {
            'role': role,
            'name': ROLE_PERMISSIONS[role]['name'],
            'description': ROLE_PERMISSIONS[role]['description'],
            'permissions': ROLE_PERMISSIONS[role]['permissions']
        }
    return None

def get_available_sections(user):
    """
    Retourne la liste des sections disponibles pour l'utilisateur
    """
    permissions = get_user_permissions(user)
    available_sections = []
    
    # Sections principales
    if permissions.get('gestion_utilisateurs', False):
        available_sections.append('gestion_utilisateurs')
    
    if permissions.get('gestion_financiere', False):
        available_sections.append('gestion_financiere')
    
    if permissions.get('gestion_pedagogique', False):
        available_sections.append('gestion_pedagogique')
    
    if permissions.get('gestion_administrative', False):
        available_sections.append('gestion_administrative')
    
    if permissions.get('gestion_inscriptions', False):
        available_sections.append('gestion_inscriptions')
    
    if permissions.get('gestion_evaluations', False):
        available_sections.append('gestion_evaluations')
    
    if permissions.get('gestion_budget', False):
        available_sections.append('gestion_budget')
    
    if permissions.get('gestion_emplois_temps', False):
        available_sections.append('gestion_emplois_temps')
    
    if permissions.get('gestion_bibliotheque', False):
        available_sections.append('gestion_bibliotheque')
    
    if permissions.get('gestion_maintenance', False):
        available_sections.append('gestion_maintenance')
    
    if permissions.get('gestion_securite', False):
        available_sections.append('gestion_securite')
    
    if permissions.get('rapports_complets', False):
        available_sections.append('rapports_complets')
    
    if permissions.get('parametres_systeme', False):
        available_sections.append('parametres_systeme')
    
    return available_sections
