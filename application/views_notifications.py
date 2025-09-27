from django.shortcuts import render, get_object_or_404
from django.http import JsonResponse
from django.contrib.auth.decorators import login_required
from django.views.decorators.http import require_http_methods
from django.views.decorators.csrf import csrf_exempt
from django.utils import timezone
from django.db.models import Q
import json

from .models import Notification


@login_required
def notifications_list(request):
    """Vue pour afficher la liste des notifications"""
    notifications = Notification.get_notifications_recentes(request.user, 50)
    notifications_non_lues = Notification.get_notifications_non_lues(request.user)
    
    context = {
        'notifications': notifications,
        'notifications_non_lues': notifications_non_lues,
        'total_non_lues': notifications_non_lues.count(),
    }
    
    return render(request, 'notifications/liste.html', context)


@login_required
def notifications_api(request):
    """API pour récupérer les notifications en AJAX"""
    if request.method == 'GET':
        # Récupérer les paramètres
        limite = int(request.GET.get('limite', 10))
        non_lues_seulement = request.GET.get('non_lues', 'false').lower() == 'true'
        
        # Construire la requête
        queryset = Notification.objects.filter(destinataire=request.user)
        
        if non_lues_seulement:
            queryset = queryset.filter(lue=False)
        
        notifications = queryset.order_by('-date_creation')[:limite]
        
        # Convertir en JSON
        data = []
        for notif in notifications:
            data.append({
                'id': notif.id,
                'titre': notif.titre,
                'message': notif.message,
                'type': notif.type_notification,
                'role_source': notif.role_source,
                'module': notif.module,
                'action': notif.action,
                'priorite': notif.priorite,
                'lue': notif.lue,
                'date_creation': notif.date_creation.isoformat(),
                'utilisateur_source': notif.utilisateur_source.username,
            })
        
        return JsonResponse({
            'notifications': data,
            'total_non_lues': Notification.get_notifications_non_lues(request.user).count(),
        })
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)


@login_required
@require_http_methods(["POST"])
def marquer_comme_lue(request, notification_id):
    """Marquer une notification comme lue"""
    try:
        notification = get_object_or_404(Notification, id=notification_id, destinataire=request.user)
        notification.marquer_comme_lue()
        
        return JsonResponse({
            'success': True,
            'message': 'Notification marquée comme lue'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
@require_http_methods(["POST"])
def marquer_toutes_comme_lues(request):
    """Marquer toutes les notifications comme lues"""
    try:
        notifications = Notification.objects.filter(destinataire=request.user, lue=False)
        count = notifications.count()
        
        notifications.update(
            lue=True,
            date_lecture=timezone.now()
        )
        
        return JsonResponse({
            'success': True,
            'message': f'{count} notifications marquées comme lues'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@login_required
@require_http_methods(["POST"])
def supprimer_notification(request, notification_id):
    """Supprimer une notification"""
    try:
        notification = get_object_or_404(Notification, id=notification_id, destinataire=request.user)
        notification.delete()
        
        return JsonResponse({
            'success': True,
            'message': 'Notification supprimée'
        })
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


@csrf_exempt
@require_http_methods(["POST"])
def creer_notification_api(request):
    """API pour créer une notification (utilisée par les autres dashboards)"""
    try:
        data = json.loads(request.body)
        
        # Récupérer les données
        utilisateur_source_id = data.get('utilisateur_source_id')
        role_source = data.get('role_source')
        module = data.get('module')
        action = data.get('action')
        titre = data.get('titre')
        message = data.get('message')
        objet_id = data.get('objet_id')
        priorite = data.get('priorite', 'normale')
        
        # Validation des données requises
        if not all([utilisateur_source_id, role_source, module, action, titre, message]):
            return JsonResponse({
                'success': False,
                'error': 'Données manquantes'
            }, status=400)
        
        # Récupérer l'utilisateur source
        from django.contrib.auth.models import User
        utilisateur_source = get_object_or_404(User, id=utilisateur_source_id)
        
        # Créer la notification
        notification = Notification.creer_notification(
            utilisateur_source=utilisateur_source,
            role_source=role_source,
            module=module,
            action=action,
            titre=titre,
            message=message,
            objet_id=objet_id,
            priorite=priorite
        )
        
        if notification:
            return JsonResponse({
                'success': True,
                'message': 'Notification créée avec succès',
                'notification_id': notification.id
            })
        else:
            return JsonResponse({
                'success': False,
                'error': 'Impossible de créer la notification'
            }, status=500)
            
    except json.JSONDecodeError:
        return JsonResponse({
            'success': False,
            'error': 'Données JSON invalides'
        }, status=400)
    except Exception as e:
        return JsonResponse({
            'success': False,
            'error': str(e)
        }, status=500)


def get_notifications_count(request):
    """Récupérer le nombre de notifications non lues"""
    if request.user.is_authenticated:
        count = Notification.get_notifications_non_lues(request.user).count()
        return JsonResponse({'count': count})
    return JsonResponse({'count': 0})
