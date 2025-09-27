from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.models import User
from .models import (
    Proviseur, Censeur, Secretaire, SecretaireGeneral, 
    Comptable, Admin, Gestionnaire, Bibliothecaire, Professeur
)


def connexion_unifiee(request):
    """Vue de connexion unifiée pour tous les rôles administratifs"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        print(f"🔍 Tentative de connexion unifiée - Email: {email}")
        
        # Authentifier par email en récupérant d'abord le username
        try:
            user_obj = User.objects.get(email=email)
            username = user_obj.username
            print(f"🔍 Username trouvé: {username}")
        except User.DoesNotExist:
            print(f"❌ Aucun utilisateur trouvé avec l'email: {email}")
            messages.error(request, "Aucun compte trouvé avec cet email.")
            return render(request, 'connexion_unifiee.html')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            print(f"✅ Utilisateur authentifié: {user.username}")
            
            # Vérifier le rôle de l'utilisateur et rediriger vers le bon dashboard
            try:
                # Vérifier Proviseur
                proviseur_profile = Proviseur.objects.get(user=user)
                print(f"✅ Profil Proviseur trouvé")
                login(request, user)
                request.session['user_role'] = 'proviseur'
                request.session['user_id'] = proviseur_profile.id
                return redirect('admin_dashboard')
            except Proviseur.DoesNotExist:
                pass
            
            try:
                # Vérifier Censeur
                censeur_profile = Censeur.objects.get(user=user)
                print(f"✅ Profil Censeur trouvé")
                login(request, user)
                request.session['user_role'] = 'censeur'
                request.session['user_id'] = censeur_profile.id
                return redirect('dashboard_censeur')
            except Censeur.DoesNotExist:
                pass
            
            try:
                # Vérifier Secrétaire
                secretaire_profile = Secretaire.objects.get(user=user)
                print(f"✅ Profil Secrétaire trouvé")
                login(request, user)
                request.session['user_role'] = 'secretaire'
                request.session['user_id'] = secretaire_profile.id
                return redirect('dashboard_secretaire')
            except Secretaire.DoesNotExist:
                pass
            
            try:
                # Vérifier Secrétaire Général
                secretaire_general_profile = SecretaireGeneral.objects.get(user=user)
                print(f"✅ Profil Secrétaire Général trouvé")
                login(request, user)
                request.session['user_role'] = 'secretaire_general'
                request.session['user_id'] = secretaire_general_profile.id
                return redirect('dashboard_secretaire_general')
            except SecretaireGeneral.DoesNotExist:
                pass
            
            try:
                # Vérifier Comptable
                comptable_profile = Comptable.objects.get(user=user)
                print(f"✅ Profil Comptable trouvé")
                login(request, user)
                request.session['user_role'] = 'comptable'
                request.session['user_id'] = comptable_profile.id
                return redirect('dashboard_comptable')
            except Comptable.DoesNotExist:
                pass
            
            try:
                # Vérifier Gestionnaire
                gestionnaire_profile = Gestionnaire.objects.get(user=user)
                print(f"✅ Profil Gestionnaire trouvé")
                login(request, user)
                request.session['user_role'] = 'gestionnaire'
                request.session['user_id'] = gestionnaire_profile.id
                return redirect('dashboard_gestionnaire')
            except Gestionnaire.DoesNotExist:
                pass
            
            try:
                # Vérifier Bibliothécaire
                bibliothecaire_profile = Bibliothecaire.objects.get(user=user)
                print(f"✅ Profil Bibliothécaire trouvé")
                login(request, user)
                request.session['user_role'] = 'bibliothecaire'
                request.session['user_id'] = bibliothecaire_profile.id
                return redirect('dashboard_bibliothecaire')
            except Bibliothecaire.DoesNotExist:
                pass
            
            try:
                # Vérifier Professeur
                professeur_profile = Professeur.objects.get(user=user)
                print(f"✅ Profil Professeur trouvé")
                login(request, user)
                request.session['user_role'] = 'professeur'
                request.session['user_id'] = professeur_profile.id
                return redirect('prof_dashboard')
            except Professeur.DoesNotExist:
                pass
            
            try:
                # Vérifier Admin
                admin_profile = Admin.objects.get(user=user)
                print(f"✅ Profil Admin trouvé")
                login(request, user)
                request.session['user_role'] = 'admin'
                request.session['user_id'] = admin_profile.id
                return redirect('admin_dashboard')
            except Admin.DoesNotExist:
                pass
            
            # Si aucun profil n'est trouvé
            print("❌ Aucun profil administratif trouvé")
            messages.error(request, "Vous n'avez pas les droits d'accès au système administratif.")
        else:
            print("❌ Échec de l'authentification")
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
    
    return render(request, 'connexion_unifiee.html')


def connexion_unifiee_avec_role(request):
    """Vue de connexion unifiée avec sélection de rôle"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        role = request.POST.get('role')
        
        print(f"🔍 Tentative de connexion unifiée avec rôle - Email: {email}, Rôle: {role}")
        
        if not role:
            messages.error(request, "Veuillez sélectionner un rôle avant de vous connecter.")
            return render(request, 'connexion_unifiee.html')
        
        # Authentifier par email en récupérant d'abord le username
        try:
            user_obj = User.objects.get(email=email)
            username = user_obj.username
            print(f"🔍 Username trouvé: {username}")
        except User.DoesNotExist:
            print(f"❌ Aucun utilisateur trouvé avec l'email: {email}")
            messages.error(request, "Aucun compte trouvé avec cet email.")
            return render(request, 'connexion_unifiee.html')
        
        user = authenticate(request, username=username, password=password)
        if user is not None:
            print(f"✅ Utilisateur authentifié: {user.username}")
            
            # Vérifier le rôle spécifique sélectionné
            try:
                if role == 'proviseur':
                    proviseur_profile = Proviseur.objects.get(user=user)
                    print(f"✅ Profil Proviseur trouvé")
                    login(request, user)
                    request.session['user_role'] = 'proviseur'
                    request.session['user_id'] = proviseur_profile.id
                    return redirect('admin_dashboard')
                elif role == 'censeur':
                    censeur_profile = Censeur.objects.get(user=user)
                    print(f"✅ Profil Censeur trouvé")
                    login(request, user)
                    request.session['user_role'] = 'censeur'
                    request.session['user_id'] = censeur_profile.id
                    return redirect('dashboard_censeur')
                elif role == 'secretaire_general':
                    secretaire_general_profile = SecretaireGeneral.objects.get(user=user)
                    print(f"✅ Profil Secrétaire Général trouvé")
                    login(request, user)
                    request.session['user_role'] = 'secretaire_general'
                    request.session['user_id'] = secretaire_general_profile.id
                    return redirect('dashboard_secretaire_general')
                elif role == 'comptable':
                    comptable_profile = Comptable.objects.get(user=user)
                    print(f"✅ Profil Comptable trouvé")
                    login(request, user)
                    request.session['user_role'] = 'comptable'
                    request.session['user_id'] = comptable_profile.id
                    return redirect('dashboard_comptable')
                elif role == 'gestionnaire':
                    gestionnaire_profile = Gestionnaire.objects.get(user=user)
                    print(f"✅ Profil Gestionnaire trouvé")
                    login(request, user)
                    request.session['user_role'] = 'gestionnaire'
                    request.session['user_id'] = gestionnaire_profile.id
                    return redirect('dashboard_gestionnaire')

                elif role == 'bibliothecaire':
                    try:
                        bibliothecaire_profile = Bibliothecaire.objects.get(user=user)
                        print(f"✅ Profil Bibliothécaire trouvé")
                        login(request, user)
                        request.session['user_role'] = 'bibliothecaire'
                        request.session['user_id'] = bibliothecaire_profile.id
                        return redirect('dashboard_bibliothecaire')
                    except Bibliothecaire.DoesNotExist:
                        messages.error(request, "Vous n'avez pas les droits d'accès en tant que bibliothécaire.")
                        return render(request, 'connexion_unifiee.html')
                elif role == 'professeur':
                    try:
                        professeur_profile = Professeur.objects.get(user=user)
                        print(f"✅ Profil Professeur trouvé")
                        login(request, user)
                        request.session['user_role'] = 'professeur'
                        request.session['user_id'] = professeur_profile.id
                        return redirect('prof_dashboard')
                    except Professeur.DoesNotExist:
                        messages.error(request, "Vous n'avez pas les droits d'accès en tant que professeur.")
                        return render(request, 'connexion_unifiee.html')
                else:
                    messages.error(request, "Rôle non reconnu.")
                    return render(request, 'connexion_unifiee.html')
                    
            except Exception as e:
                print(f"❌ Erreur lors de la vérification du rôle {role}: {e}")
                messages.error(request, f"Erreur lors de la vérification de votre rôle ({role}). Veuillez contacter l'administrateur.")
                return render(request, 'connexion_unifiee.html')
        else:
            print("❌ Échec de l'authentification")
            messages.error(request, "Nom d'utilisateur ou mot de passe incorrect.")
    
    return render(request, 'connexion_unifiee.html')
