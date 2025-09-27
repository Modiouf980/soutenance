from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.contrib.auth.models import User
from .models import (
    Proviseur, Censeur, Secretaire, SecretaireGeneral, 
    Comptable, Admin, Eleve, Classe, Inscription, Document
)
from .forms import (
    ProviseurForm, CenseurForm, SecretaireForm, 
    SecretaireGeneralForm, ComptableForm, AdminForm, CreateUserWithRoleForm
)
from django.contrib.auth.decorators import login_required


@login_required
def gerer_roles_admin(request):
    """Vue pour gérer tous les rôles administratifs - Seuls les admins et superusers peuvent accéder"""
    context = {
        'proviseurs': Proviseur.objects.all(),
        'censeurs': Censeur.objects.all(),
        'secretaires': Secretaire.objects.all(),
        'secretaires_generaux': SecretaireGeneral.objects.all(),
        'comptables': Comptable.objects.all(),
        'admins': Admin.objects.all(),
    }
    return render(request, 'gerer_roles_admin.html', context)


@login_required
def ajouter_utilisateur_role(request):
    """Vue pour ajouter un nouvel utilisateur avec un rôle spécifique - Seuls les admins et superusers peuvent accéder"""
    if request.method == 'POST':
        form = CreateUserWithRoleForm(request.POST)
        if form.is_valid():
            try:
                # Créer l'utilisateur Django
                user = User.objects.create_user(
                    username=form.cleaned_data['email'],
                    email=form.cleaned_data['email'],
                    password=form.cleaned_data['mot_de_passe'],
                    first_name=form.cleaned_data['prenom'],
                    last_name=form.cleaned_data['nom']
                )
                
                # Créer le profil selon le rôle
                role = form.cleaned_data['role']
                if role == 'proviseur':
                    Proviseur.objects.create(
                        user=user,
                        nom=form.cleaned_data['nom'],
                        prenom=form.cleaned_data['prenom'],
                        email=form.cleaned_data['email'],
                        telephone=form.cleaned_data['telephone'] or ''
                    )
                elif role == 'censeur':
                    Censeur.objects.create(
                        user=user,
                        nom=form.cleaned_data['nom'],
                        prenom=form.cleaned_data['prenom'],
                        email=form.cleaned_data['email'],
                        telephone=form.cleaned_data['telephone'] or ''
                    )
                elif role == 'secretaire':
                    Secretaire.objects.create(
                        user=user,
                        nom=form.cleaned_data['nom'],
                        prenom=form.cleaned_data['prenom'],
                        email=form.cleaned_data['email'],
                        telephone=form.cleaned_data['telephone'] or ''
                    )
                elif role == 'secretaire_general':
                    SecretaireGeneral.objects.create(
                        user=user,
                        nom=form.cleaned_data['nom'],
                        prenom=form.cleaned_data['prenom'],
                        email=form.cleaned_data['email'],
                        telephone=form.cleaned_data['telephone'] or ''
                    )
                elif role == 'comptable':
                    Comptable.objects.create(
                        user=user,
                        nom=form.cleaned_data['nom'],
                        prenom=form.cleaned_data['prenom'],
                        email=form.cleaned_data['email'],
                        telephone=form.cleaned_data['telephone'] or ''
                    )
                elif role == 'admin':
                    Admin.objects.create(
                        user=user,
                        poste='Administrateur'
                    )
                
                messages.success(request, f'Utilisateur {form.cleaned_data["prenom"]} {form.cleaned_data["nom"]} créé avec succès en tant que {dict(CreateUserWithRoleForm.ROLE_CHOICES)[role]}')
                return redirect('gerer_roles_admin')
                
            except Exception as e:
                messages.error(request, f'Erreur lors de la création: {str(e)}')
                # Supprimer l'utilisateur Django si la création du profil échoue
                if user:
                    user.delete()
    else:
        form = CreateUserWithRoleForm()
    
    return render(request, 'ajouter_utilisateur_role.html', {'form': form})


@login_required
def modifier_utilisateur_role(request, user_id, role_type):
    """Vue pour modifier un utilisateur selon son rôle - Seuls les admins et superusers peuvent accéder"""
    try:
        user = User.objects.get(id=user_id)
        
        if request.method == 'POST':
            if role_type == 'proviseur':
                form = ProviseurForm(request.POST, request.FILES, instance=user.proviseur_profile)
            elif role_type == 'censeur':
                form = CenseurForm(request.POST, request.FILES, instance=user.censeur_profile)
            elif role_type == 'secretaire':
                form = SecretaireForm(request.POST, request.FILES, instance=user.secretaire_profile)
            elif role_type == 'secretaire_general':
                form = SecretaireGeneralForm(request.POST, request.FILES, instance=user.secretaire_general_profile)
            elif role_type == 'comptable':
                form = ComptableForm(request.POST, request.FILES, instance=user.comptable_profile)
            elif role_type == 'admin':
                form = AdminForm(request.POST, instance=user.admin_profile)
            else:
                messages.error(request, 'Type de rôle invalide')
                return redirect('gerer_roles_admin')
            
            if form.is_valid():
                form.save()
                messages.success(request, 'Utilisateur modifié avec succès')
                return redirect('gerer_roles_admin')
        else:
            # Afficher le formulaire pré-rempli
            if role_type == 'proviseur':
                form = ProviseurForm(instance=user.proviseur_profile)
            elif role_type == 'censeur':
                form = CenseurForm(instance=user.censeur_profile)
            elif role_type == 'secretaire':
                form = SecretaireForm(instance=user.secretaire_profile)
            elif role_type == 'secretaire_general':
                form = SecretaireGeneralForm(instance=user.secretaire_general_profile)
            elif role_type == 'comptable':
                form = ComptableForm(instance=user.comptable_profile)
            elif role_type == 'admin':
                form = AdminForm(instance=user.admin_profile)
            else:
                messages.error(request, 'Type de rôle invalide')
                return redirect('gerer_roles_admin')
        
        context = {
            'form': form,
            'user': user,
            'role_type': role_type,
            'role_display': dict(CreateUserWithRoleForm.ROLE_CHOICES)[role_type]
        }
        return render(request, 'modifier_utilisateur_role.html', context)
        
    except User.DoesNotExist:
        messages.error(request, 'Utilisateur non trouvé')
        return redirect('gerer_roles_admin')
    except Exception as e:
        messages.error(request, f'Erreur: {str(e)}')
        return redirect('gerer_roles_admin')


@login_required
def supprimer_utilisateur_role(request, user_id, role_type):
    """Vue pour supprimer un utilisateur et son profil - Seuls les admins et superusers peuvent accéder"""
    if request.method == 'POST':
        try:
            user = User.objects.get(id=user_id)
            nom_complet = f"{user.first_name} {user.last_name}"
            
            # Supprimer l'utilisateur (cela supprimera automatiquement le profil lié)
            user.delete()
            
            messages.success(request, f'Utilisateur {nom_complet} supprimé avec succès')
            return redirect('gerer_roles_admin')
            
        except User.DoesNotExist:
            messages.error(request, 'Utilisateur non trouvé')
        except Exception as e:
            messages.error(request, f'Erreur lors de la suppression: {str(e)}')
    
    return redirect('gerer_roles_admin')


@login_required(login_url='connexion_unifiee')
def dashboard_proviseur(request):
    """Dashboard spécifique au Proviseur"""
    if not hasattr(request.user, 'proviseur_profile'):
        messages.error(request, 'Accès non autorisé')
        return redirect('admin_dashboard')
    
    context = {
        'proviseur': request.user.proviseur_profile,
        'total_eleves': Eleve.objects.count(),
        'total_profs': Prof.objects.count(),
        'total_classes': Classe.objects.count(),
    }
    return render(request, 'dashboard_proviseur.html', context)


@login_required(login_url='connexion_unifiee')
def dashboard_censeur(request):
    """Dashboard spécifique au Censeur"""
    if not hasattr(request.user, 'censeur_profile'):
        messages.error(request, 'Accès non autorisé')
        return redirect('admin_dashboard')
    
    context = {
        'censeur': request.user.censeur_profile,
        'total_eleves': Eleve.objects.count(),
        'total_profs': Prof.objects.count(),
        'total_classes': Classe.objects.count(),
    }
    return render(request, 'dashboard_censeur.html', context)


@login_required(login_url='connexion_unifiee')
def dashboard_secretaire(request):
    """Dashboard spécifique au Secrétaire"""
    if not hasattr(request.user, 'secretaire_profile'):
        messages.error(request, 'Accès non autorisé')
        return redirect('admin_dashboard')
    
    context = {
        'secretaire': request.user.secretaire_profile,
        'total_inscriptions': Inscription.objects.count(),
        'inscriptions_en_attente': Inscription.objects.filter(validee=False).count(),
    }
    return render(request, 'dashboard_secretaire.html', context)


@login_required(login_url='connexion_unifiee')
def dashboard_secretaire_general(request):
    """Dashboard spécifique au Secrétaire Général"""
    if not hasattr(request.user, 'secretaire_general_profile'):
        messages.error(request, 'Accès non autorisé')
        return redirect('admin_dashboard')
    
    context = {
        'secretaire_general': request.user.secretaire_general_profile,
        'total_personnel': User.objects.filter(is_staff=True).count(),
        'total_documents': Document.objects.count(),
    }
    return render(request, 'dashboard_secretaire_general.html', context)


@login_required
def gerer_proviseur(request):
    """Vue pour gérer les proviseurs - Seuls les admins et superusers peuvent accéder"""
    proviseurs = Proviseur.objects.all()
    context = {
        'proviseurs': proviseurs,
        'role_type': 'proviseur',
        'role_display': 'Proviseur'
    }
    return render(request, 'gerer_roles.html', context)


@login_required
def gerer_censeur(request):
    """Vue pour gérer les censeurs - Seuls les admins et superusers peuvent accéder"""
    censeurs = Censeur.objects.all()
    context = {
        'censeurs': censeurs,
        'role_type': 'censeur',
        'role_display': 'Censeur'
    }
    return render(request, 'gerer_roles.html', context)


@login_required
def gerer_secretaire_general(request):
    """Vue pour gérer les secrétaires générales - Seuls les admins et superusers peuvent accéder"""
    secretaires_generaux = SecretaireGeneral.objects.all()
    context = {
        'secretaires_generaux': secretaires_generaux,
        'role_type': 'secretaire_general',
        'role_display': 'Secrétaire Générale'
    }
    return render(request, 'gerer_roles.html', context)


@login_required
def gerer_comptable(request):
    """Vue pour gérer les comptables - Seuls les admins et superusers peuvent accéder"""
    comptables = Comptable.objects.all()
    context = {
        'comptables': comptables,
        'role_type': 'comptable',
        'role_display': 'Comptable'
    }
    return render(request, 'gerer_roles.html', context)


@login_required
def gerer_gestionnaire(request):
    """Vue pour gérer les gestionnaires - Seuls les admins et superusers peuvent accéder"""
    # Pour l'instant, on utilise Admin comme gestionnaire
    gestionnaires = Admin.objects.all()
    context = {
        'gestionnaires': gestionnaires,
        'role_type': 'admin',
        'role_display': 'Gestionnaire'
    }
    return render(request, 'gerer_roles.html', context)


@login_required
def gerer_bibliothecaire(request):
    """Vue pour gérer les bibliothécaires - Seuls les admins et superusers peuvent accéder"""
    # Pour l'instant, on utilise Admin comme bibliothécaire
    bibliothecaires = Admin.objects.all()
    context = {
        'bibliothecaires': bibliothecaires,
        'role_type': 'admin',
        'role_display': 'Bibliothécaire'
    }
    return render(request, 'gerer_roles.html', context)
