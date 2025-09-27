from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.utils import timezone
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from .models import Inscription, Filiere
import json
from django.db import models
from django.db.models import Count
from django.db.models.functions import TruncMonth


@login_required
def gerer_inscriptions(request):
    """
    Vue principale pour la gestion des inscriptions
    Gère l'affichage, l'ajout et les actions sur les inscriptions
    """
    if request.method == 'POST':
        # Traitement du formulaire d'ajout d'inscription
        nom = request.POST.get('nom')
        prenom = request.POST.get('prenom', '')
        email = request.POST.get('email')
        telephone = request.POST.get('telephone', '')
        niveau_souhaite = request.POST.get('niveau_souhaite')
        filiere_souhaitee = request.POST.get('filiere_souhaitee', '')
        commentaire = request.POST.get('commentaire', '')
        
        try:
            # Traiter la filière si elle est fournie
            filiere_obj = None
            if filiere_souhaitee:
                try:
                    filiere_obj = Filiere.objects.get(id=filiere_souhaitee)
                except Filiere.DoesNotExist:
                    filiere_obj = None
            
            # Créer une nouvelle inscription
            inscription = Inscription.objects.create(
                nom=nom,
                prenom=prenom,
                email=email,
                telephone=telephone,
                niveau_souhaite=niveau_souhaite,
                filiere_souhaitee=filiere_obj,
                commentaire=commentaire,
                validee=False,  # Non validée par défaut
                date_inscription=timezone.now()
            )
            
            messages.success(request, f'Inscription de {nom} {prenom} ajoutée avec succès!')
            
        except Exception as e:
            messages.error(request, f'Erreur lors de l\'ajout: {str(e)}')
        
        return redirect('gerer_inscriptions')
    
    # Récupérer toutes les inscriptions
    inscriptions = Inscription.objects.all().order_by('-date_inscription')
    
    # Récupérer toutes les filières pour le formulaire
    filieres = Filiere.objects.filter(active=True).order_by('nom')
    
    # Calculer les statistiques
    today = timezone.now().date()
    inscriptions_en_attente = Inscription.objects.filter(validee=False).count()
    inscriptions_validees = Inscription.objects.filter(validee=True).count()
    total_inscriptions = Inscription.objects.count()
    inscriptions_aujourd_hui = Inscription.objects.filter(
        date_inscription__date=today
    ).count()
    
    context = {
        'inscriptions': inscriptions,
        'filieres': filieres,
        'inscriptions_en_attente': inscriptions_en_attente,
        'inscriptions_validees': inscriptions_validees,
        'total_inscriptions': total_inscriptions,
        'inscriptions_aujourd_hui': inscriptions_aujourd_hui,
    }
    
    return render(request, 'gerer_inscriptions.html', context)


@login_required
def valider_inscription(request, inscription_id):
    """
    Valider une inscription
    """
    try:
        inscription = get_object_or_404(Inscription, id=inscription_id)
        inscription.validee = True
        inscription.validee_par = request.user if hasattr(request.user, 'admin') else None
        inscription.date_validation = timezone.now()
        inscription.save()
        
        messages.success(request, f'Inscription de {inscription.nom} validée avec succès!')
        
    except Exception as e:
        messages.error(request, f'Erreur lors de la validation: {str(e)}')
    
    return redirect('gerer_inscriptions')


@login_required
def rejeter_inscription(request, inscription_id):
    """
    Rejeter une inscription
    """
    try:
        inscription = get_object_or_404(Inscription, id=inscription_id)
        inscription.delete()
        
        messages.success(request, f'Inscription de {inscription.nom} rejetée et supprimée.')
        
    except Exception as e:
        messages.error(request, f'Erreur lors du rejet: {str(e)}')
    
    return redirect('gerer_inscriptions')


@login_required
def modifier_inscription(request, inscription_id):
    """
    Modifier une inscription existante
    """
    inscription = get_object_or_404(Inscription, id=inscription_id)
    
    if request.method == 'POST':
        try:
            # Récupération des données du formulaire
            nom = request.POST.get('nom')
            prenom = request.POST.get('prenom', '')
            email = request.POST.get('email')
            telephone = request.POST.get('telephone', '')
            niveau_souhaite = request.POST.get('niveau_souhaite')
            filiere_souhaitee = request.POST.get('filiere_souhaitee', '')
            commentaire = request.POST.get('commentaire', '')
            
            # Validation des données
            if not nom or not email or not niveau_souhaite:
                messages.error(request, 'Les champs Nom, Email et Niveau sont obligatoires.')
                context = {
                    'inscription': inscription,
                    'filieres': Filiere.objects.all(),
                    'error': 'Veuillez remplir tous les champs obligatoires.'
                }
                return render(request, 'modifier_inscription.html', context)
            
            # Mise à jour de l'inscription
            inscription.nom = nom
            inscription.prenom = prenom
            inscription.email = email
            inscription.telephone = telephone
            inscription.niveau_souhaite = niveau_souhaite
            inscription.filiere_souhaitee = filiere_souhaitee if filiere_souhaitee else None
            inscription.commentaire = commentaire
            
            # Sauvegarde
            inscription.save()
            
            messages.success(request, f'Inscription de {inscription.nom} {inscription.prenom} modifiée avec succès!')
            return redirect('gerer_inscriptions')
            
        except Exception as e:
            messages.error(request, f'Erreur lors de la modification: {str(e)}')
            # En cas d'erreur, on garde les données du formulaire
            context = {
                'inscription': inscription,
                'filieres': Filiere.objects.all(),
                'error': f'Erreur lors de la sauvegarde: {str(e)}'
            }
            return render(request, 'modifier_inscription.html', context)
    
    context = {
        'inscription': inscription,
        'filieres': Filiere.objects.all()
    }
    
    return render(request, 'modifier_inscription.html', context)


@login_required
def supprimer_inscription(request, inscription_id):
    """
    Supprimer une inscription
    """
    try:
        inscription = get_object_or_404(Inscription, id=inscription_id)
        nom = inscription.nom
        inscription.delete()
        
        messages.success(request, f'Inscription de {nom} supprimée avec succès!')
        
    except Exception as e:
        messages.error(request, f'Erreur lors de la suppression: {str(e)}')
    
    return redirect('gerer_inscriptions')


# API endpoints pour les actions AJAX
@csrf_exempt
def api_inscription_detail(request, inscription_id):
    """
    API pour récupérer les détails d'une inscription
    """
    try:
        inscription = get_object_or_404(Inscription, id=inscription_id)
        data = {
            'id': inscription.id,
            'nom': inscription.nom,
            'prenom': inscription.prenom,
            'email': inscription.email,
            'telephone': inscription.telephone,
            'niveau_souhaite': inscription.niveau_souhaite,
            'filiere_souhaitee': str(inscription.filiere_souhaitee) if inscription.filiere_souhaitee else None,
            'commentaire': inscription.commentaire,
            'date_inscription': inscription.date_inscription.isoformat(),
            'validee': inscription.validee,
        }
        return JsonResponse(data)
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)


@csrf_exempt
def api_valider_inscription(request, inscription_id):
    """
    API pour valider une inscription
    """
    if request.method == 'POST':
        try:
            inscription = get_object_or_404(Inscription, id=inscription_id)
            inscription.validee = True
            inscription.validee_par = request.user if hasattr(request.user, 'admin') else None
            inscription.date_validation = timezone.now()
            inscription.save()
            
            return JsonResponse({'success': True, 'message': 'Inscription validée'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)


@csrf_exempt
def api_supprimer_inscription(request, inscription_id):
    """
    API pour supprimer une inscription
    """
    if request.method == 'DELETE':
        try:
            inscription = get_object_or_404(Inscription, id=inscription_id)
            inscription.delete()
            
            return JsonResponse({'success': True, 'message': 'Inscription supprimée'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)}, status=400)
    
    return JsonResponse({'error': 'Méthode non autorisée'}, status=405)


@login_required
def exporter_inscriptions(request):
    """
    Exporter les inscriptions en CSV ou Excel
    """
    from django.http import HttpResponse
    import csv
    
    response = HttpResponse(content_type='text/csv')
    response['Content-Disposition'] = 'attachment; filename="inscriptions.csv"'
    
    writer = csv.writer(response)
    writer.writerow([
        'Nom', 'Prénom', 'Email', 'Téléphone', 'Niveau souhaité', 
        'Filière souhaitée', 'Commentaire', 'Date d\'inscription', 'Statut'
    ])
    
    inscriptions = Inscription.objects.all().order_by('-date_inscription')
    
    for inscription in inscriptions:
        writer.writerow([
            inscription.nom,
            inscription.prenom,
            inscription.email,
            inscription.telephone,
            inscription.niveau_souhaite,
            inscription.filiere_souhaitee,
            inscription.commentaire,
            inscription.date_inscription.strftime('%d/%m/%Y %H:%M'),
            'Validée' if inscription.validee else 'En attente'
        ])
    
    return response


@login_required
def statistiques_inscriptions(request):
    """
    Vue pour afficher des statistiques détaillées sur les inscriptions
    """
    # Statistiques par mois
    inscriptions_par_mois = Inscription.objects.annotate(
        mois=TruncMonth('date_inscription')
    ).values('mois').annotate(
        total=Count('id'),
        validees=Count('id', filter=models.Q(validee=True)),
        en_attente=Count('id', filter=models.Q(validee=False))
    ).order_by('mois')
    
    # Statistiques par niveau
    inscriptions_par_niveau = Inscription.objects.values('niveau_souhaite').annotate(
        total=Count('id')
    ).order_by('niveau_souhaite')
    
    # Statistiques par filière
    inscriptions_par_filiere = Inscription.objects.values('filiere_souhaitee').annotate(
        total=Count('id')
    ).order_by('filiere_souhaitee')
    
    context = {
        'inscriptions_par_mois': inscriptions_par_mois,
        'inscriptions_par_niveau': inscriptions_par_niveau,
        'inscriptions_par_filiere': inscriptions_par_filiere,
    }
    
    return render(request, 'statistiques_inscriptions.html', context)
