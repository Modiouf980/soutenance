from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.http import JsonResponse, HttpResponse
from django.utils import timezone
from django.db.models import Q
from django.core.paginator import Paginator
from .models import Professeur, Matiere, Bibliothecaire

# Modèles temporaires pour les ressources (à remplacer par les vrais modèles)
class CategorieRessource:
    def __init__(self, nom, description="", couleur="#00853E", icone="bi-folder"):
        self.nom = nom
        self.description = description
        self.couleur = couleur
        self.icone = icone
        self.id = hash(nom) % 1000

class RessourcePedagogique:
    def __init__(self, titre, description, fichier, categorie, professeur, matiere=None, niveau="tous"):
        self.titre = titre
        self.description = description
        self.fichier = fichier
        self.categorie = categorie
        self.professeur = professeur
        self.matiere = matiere
        self.niveau = niveau
        self.mots_cles = ""
        self.version = "1.0"
        self.partage_public = False
        self.telechargements = 0
        self.taille_fichier = 1024 * 1024  # 1MB par défaut
        self.type_fichier = "pdf"
        self.date_creation = timezone.now()
        self.date_modification = timezone.now()
        self.id = hash(titre) % 1000

@login_required(login_url='connexion_unifiee')
def bibliotheque_ressources(request):
    """Vue pour la bibliothèque de ressources pédagogiques"""
    try:
        professeur = Professeur.objects.get(user=request.user)
        
        # Récupérer les matières
        matieres = Matiere.objects.all()
        
        # Catégories simulées
        categories = [
            CategorieRessource("Cours", "Cours et leçons", "#00853E", "bi-book"),
            CategorieRessource("Exercices", "Exercices et devoirs", "#FF6B35", "bi-pencil-square"),
            CategorieRessource("Évaluations", "Contrôles et examens", "#FFC107", "bi-clipboard-check"),
            CategorieRessource("Ressources", "Documents et supports", "#17A2B8", "bi-file-earmark"),
        ]
        
        # Ressources simulées
        ressources = [
            RessourcePedagogique(
                "Cours de Mathématiques - Algèbre",
                "Cours complet sur l'algèbre pour la 3ème",
                "cours_algebre.pdf",
                categories[0],
                professeur,
                matieres.first() if matieres.exists() else None,
                "3eme"
            ),
            RessourcePedagogique(
                "Exercices de Français - Grammaire",
                "Série d'exercices sur la grammaire française",
                "exercices_grammaire.pdf",
                categories[1],
                professeur,
                matieres.first() if matieres.exists() else None,
                "tous"
            ),
        ]
        
        # Filtres
        recherche = request.GET.get('recherche', '')
        categorie_id = request.GET.get('categorie', '')
        matiere_id = request.GET.get('matiere', '')
        niveau = request.GET.get('niveau', '')
        
        # Appliquer les filtres
        if recherche:
            ressources = [r for r in ressources if recherche.lower() in r.titre.lower() or recherche.lower() in r.description.lower()]
        
        if categorie_id:
            try:
                categorie_selectionnee = categories[int(categorie_id)]
                ressources = [r for r in ressources if r.categorie.nom == categorie_selectionnee.nom]
            except (ValueError, IndexError):
                pass
        
        if niveau and niveau != 'tous':
            ressources = [r for r in ressources if r.niveau == niveau]
        
        # Pagination
        paginator = Paginator(ressources, 12)
        page_number = request.GET.get('page')
        page_obj = paginator.get_page(page_number)
        
        context = {
            'professeur': professeur,
            'categories': categories,
            'matieres': matieres,
            'page_obj': page_obj,
            'recherche': recherche,
            'categorie_selectionnee': categorie_id,
            'matiere_selectionnee': matiere_id,
            'niveau_selectionne': niveau,
        }
        return render(request, 'ressources/bibliotheque_ressources.html', context)
        
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')

@login_required(login_url='connexion_unifiee')
def ajouter_ressource(request):
    """Vue pour ajouter une ressource pédagogique"""
    try:
        professeur = Professeur.objects.get(user=request.user)
        
        if request.method == 'POST':
            titre = request.POST.get('titre')
            description = request.POST.get('description')
            categorie_id = request.POST.get('categorie')
            matiere_id = request.POST.get('matiere')
            niveau = request.POST.get('niveau', 'tous')
            mots_cles = request.POST.get('mots_cles', '')
            partage_public = request.POST.get('partage_public') == 'on'
            
            if titre and description:
                # Ici, vous devriez sauvegarder dans la vraie base de données
                messages.success(request, f"Ressource '{titre}' ajoutée avec succès!")
                return redirect('bibliotheque_ressources')
            else:
                messages.error(request, "Veuillez remplir tous les champs obligatoires.")
        
        # Récupérer les données pour le formulaire
        matieres = Matiere.objects.all()
        categories = [
            CategorieRessource("Cours", "Cours et leçons", "#00853E", "bi-book"),
            CategorieRessource("Exercices", "Exercices et devoirs", "#FF6B35", "bi-pencil-square"),
            CategorieRessource("Évaluations", "Contrôles et examens", "#FFC107", "bi-clipboard-check"),
            CategorieRessource("Ressources", "Documents et supports", "#17A2B8", "bi-file-earmark"),
        ]
        
        context = {
            'professeur': professeur,
            'matieres': matieres,
            'categories': categories,
        }
        return render(request, 'ressources/ajouter_ressource.html', context)
        
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')

@login_required(login_url='connexion_unifiee')
def partager_ressource(request, ressource_id):
    """Vue pour partager une ressource avec d'autres professeurs"""
    try:
        professeur = Professeur.objects.get(user=request.user)
        
        if request.method == 'POST':
            professeur_destinataire_id = request.POST.get('professeur_destinataire')
            message = request.POST.get('message', '')
            
            if professeur_destinataire_id:
                # Ici, vous devriez sauvegarder le partage dans la vraie base de données
                messages.success(request, "Ressource partagée avec succès!")
                return redirect('bibliotheque_ressources')
            else:
                messages.error(request, "Veuillez sélectionner un professeur.")
        
        # Récupérer tous les professeurs (sauf l'utilisateur actuel)
        professeurs = Professeur.objects.exclude(id=professeur.id)
        
        context = {
            'professeur': professeur,
            'professeurs': professeurs,
            'ressource_id': ressource_id,
        }
        return render(request, 'ressources/partager_ressource.html', context)
        
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')

@login_required(login_url='connexion_unifiee')
def mes_ressources(request):
    """Vue pour afficher les ressources de l'utilisateur"""
    try:
        professeur = Professeur.objects.get(user=request.user)
        
        # Ressources simulées de l'utilisateur
        ressources = [
            RessourcePedagogique(
                "Mon Cours de Mathématiques",
                "Cours personnel sur les équations",
                "mon_cours_maths.pdf",
                CategorieRessource("Cours", "", "#00853E", "bi-book"),
                professeur,
                Matiere.objects.first() if Matiere.objects.exists() else None,
                "3eme"
            ),
        ]
        
        context = {
            'professeur': professeur,
            'ressources': ressources,
        }
        return render(request, 'ressources/mes_ressources.html', context)
        
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')

@login_required(login_url='connexion_unifiee')
def telecharger_ressource(request, ressource_id):
    """Vue pour télécharger une ressource"""
    try:
        professeur = Professeur.objects.get(user=request.user)
        
        # Ici, vous devriez récupérer la vraie ressource et incrémenter le compteur
        # Pour l'instant, on simule juste
        messages.success(request, "Téléchargement démarré!")
        return redirect('bibliotheque_ressources')
        
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')

def rechercher_ressources(request):
    """API pour rechercher des ressources"""
    try:
        query = request.GET.get('q', '')
        if len(query) < 2:
            return JsonResponse({'ressources': []})
        
        # Simulation de recherche
        ressources = [
            {
                'id': 1,
                'titre': f"Résultat pour '{query}'",
                'description': "Description de la ressource",
                'categorie': "Cours",
                'niveau': "3ème",
                'professeur': "Prof. Test",
                'date_creation': timezone.now().strftime("%d/%m/%Y"),
            }
        ]
        
        return JsonResponse({'ressources': ressources})
    except Exception as e:
        return JsonResponse({'error': str(e)}, status=400)

# Nouvelles vues pour la gestion bibliothèque
def emprunts_bibliotheque(request):
    """Vue pour la gestion des emprunts"""
    try:
        # Vérifier si l'utilisateur est connecté et est un bibliothécaire
        if request.user.is_authenticated:
            try:
                bibliothecaire = Bibliothecaire.objects.get(user=request.user)
            except Bibliothecaire.DoesNotExist:
                bibliothecaire = None
        else:
            bibliothecaire = None
        
        context = {
            'bibliothecaire': bibliothecaire,
            'today': timezone.now().date(),
        }
        
        return render(request, 'bibliotheque/emprunts.html', context)
    except Exception as e:
        messages.error(request, f"Erreur: {str(e)}")
        return redirect('dashboard_bibliothecaire')

def statistiques_bibliotheque(request):
    """Vue pour les statistiques de la bibliothèque"""
    try:
        # Vérifier si l'utilisateur est connecté et est un bibliothécaire
        if request.user.is_authenticated:
            try:
                bibliothecaire = Bibliothecaire.objects.get(user=request.user)
            except Bibliothecaire.DoesNotExist:
                bibliothecaire = None
        else:
            bibliothecaire = None
        
        context = {
            'bibliothecaire': bibliothecaire,
        }
        
        return render(request, 'bibliotheque/statistiques.html', context)
    except Exception as e:
        messages.error(request, f"Erreur: {str(e)}")
        return redirect('dashboard_bibliothecaire')

def configuration_bibliotheque(request):
    """Vue pour la configuration de la bibliothèque"""
    try:
        # Vérifier si l'utilisateur est connecté et est un bibliothécaire
        if request.user.is_authenticated:
            try:
                bibliothecaire = Bibliothecaire.objects.get(user=request.user)
            except Bibliothecaire.DoesNotExist:
                bibliothecaire = None
        else:
            bibliothecaire = None
        
        context = {
            'bibliothecaire': bibliothecaire,
        }
        
        return render(request, 'bibliotheque/configuration.html', context)
    except Exception as e:
        messages.error(request, f"Erreur: {str(e)}")
        return redirect('dashboard_bibliothecaire')

def utilisateurs_bibliotheque(request):
    """Vue pour la gestion des utilisateurs de la bibliothèque"""
    try:
        # Vérifier si l'utilisateur est connecté et est un bibliothécaire
        if request.user.is_authenticated:
            try:
                bibliothecaire = Bibliothecaire.objects.get(user=request.user)
            except Bibliothecaire.DoesNotExist:
                bibliothecaire = None
        else:
            bibliothecaire = None
        
        context = {
            'bibliothecaire': bibliothecaire,
        }
        
        return render(request, 'bibliotheque/utilisateurs.html', context)
    except Exception as e:
        messages.error(request, f"Erreur: {str(e)}")
        return redirect('dashboard_bibliothecaire')
