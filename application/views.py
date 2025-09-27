from django.utils import timezone
from multiprocessing import context
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.models import User
from django.contrib import messages
from .models import Comptable, Eleve, EmploiDuTemps, Budget, Document, Reunion, Candidature, Programme, Evaluation, Livre, CertificatDiplome, Cours, Reglement, Depense, Maintenance, Devoir, Note, Ressource, Empechement, Reclamation, Classe, Filiere, Administrateur, Absence, CarnetCorrespondance, Bulletin, ConseilClasse, Sanction, ActiviteExtraScolaire, SortiePedagogique, Association, AnneeScolaire, Trimestre, Matiere, Professeur, Fournisseur, FactureFournisseur, Client, Paiement, Rapport, MaterielInformatique, EquipementLaboratoire, EquipementSportif, EquipementSecurite, Fourniture, Local, Travail, SystemeSecurite, ControleAcces, ControleHygiene
from .models_extension import CarnetNote, HistoriqueScolaire, Examen, Activite, Sortie
from .forms import  ConnexionAdminForm, EmploiDuTempsForm, BudgetForm, DocumentForm, ReunionForm, CandidatureForm, ProgrammeForm, EvaluationForm, LivreForm, CertificatForm, CoursForm, ReglementForm, DepenseForm, MaintenanceForm, DevoirForm, NoteForm, RessourceForm, EmpechementForm, ReclamationForm, ClasseForm, FiliereForm, ReglementArticleForm, AdminForm, AbsenceForm, CarnetCorrespondanceForm, MatiereForm, EleveForm, FournisseurForm, FactureFournisseurForm, ClientForm, PaiementForm, RapportForm, MaterielInformatiqueForm, EquipementLaboratoireForm, EquipementSportifForm, EquipementSecuriteForm
from .forms_gestion import FournitureForm, LocalForm, TravailForm, SystemeSecuriteForm, ControleAccesForm, ControleHygieneForm
from django.contrib.auth.decorators import login_required
from django.template.loader import get_template
from django.template import TemplateDoesNotExist
from django.contrib.auth import get_user
from django.http import HttpResponseRedirect, HttpResponse
from django.shortcuts import get_object_or_404
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment
from django.db import models
from PIL import Image
from pyzbar.pyzbar import decode
import qrcode
from io import BytesIO
import base64
from django.http import FileResponse
from django.urls import reverse
from .models import Devoir
from .forms import DevoirForm
from .models import Ressource
from .forms import RessourceForm
from .models import Note
from .forms import NoteForm
from .models import Inscription, Livre
from .forms import LivreForm, BulletinForm, ConseilClasseForm, ExamenForm, SanctionForm, ActiviteExtraScolaireForm, SortiePedagogiqueForm, AssociationForm
from django.contrib.auth.hashers import check_password, make_password
from .models import Admin
import secrets
import pyotp
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json
from django.db import models
from django.core.paginator import Paginator
from django.db.models import Q

# Create your views here.

@login_required(login_url='connexion_admin')
def back_to_previous(request):
    """
    View to handle back navigation using HTTP_REFERER
    Falls back to admin dashboard if no referrer
    """
    referer = request.META.get('HTTP_REFERER')
    if referer and referer != request.build_absolute_uri():
        return HttpResponseRedirect(referer)
    else:
        return redirect('admin_dashboard')

@login_required(login_url='connexion_admin')
  # ← vérifie que ce fichier existe

def admin_dashboard(request):
    print(f"Session keys: {list(request.session.keys())}")
    print(f"admin_id in session: {'admin_id' in request.session}")
    print(f"User authenticated: {request.user.is_authenticated}")
    
    # Vérifier si l'utilisateur est connecté via Django
    if not request.user.is_authenticated:
        print("❌ Utilisateur non authentifié, redirection vers connexion")
        return redirect('connexion_admin')
    
    # Vérifier aussi la session personnalisée pour compatibilité
    if 'admin_id' not in request.session:
        print("⚠️ Pas d'admin_id dans la session, mais utilisateur authentifié")
        # On peut continuer car l'utilisateur est authentifié
    
    print("✅ Session admin valide, affichage du dashboard")
    
    # Récupérer les notifications pour le proviseur
    from .models import Notification
    notifications = Notification.get_notifications_recentes(request.user, 10)
    notifications_non_lues = Notification.get_notifications_non_lues(request.user)
    
    context = {
        'notifications': notifications,
        'notifications_non_lues': notifications_non_lues,
        'total_notifications_non_lues': notifications_non_lues.count(),
    }
    
    return render(request, 'dashboards/admin_dashboard.html', context)

def home(request):
    return render(request, 'home.html')



@login_required(login_url='connexion_admin')
def gerer_emplois_temps(request):
    emplois = EmploiDuTemps.objects.all()
    return render(request, 'gerer_emplois_temps.html', {'emplois': emplois})

@login_required(login_url='connexion_admin')
def ajouter_emploi(request):
    if request.method == "POST":
        classe_id = request.POST.get("classe")
        jour = request.POST.get("jour")
        heure_debut = request.POST.get("heure_debut")
        heure_fin = request.POST.get("heure_fin")
        matiere_id = request.POST.get("matiere")
        professeur_id = request.POST.get("professeur")
        salle = request.POST.get("salle", "")
        type_cours = request.POST.get("type_cours", "Cours")
        description = request.POST.get("description", "")

        if classe_id and jour and heure_debut and heure_fin and matiere_id:
            try:
                classe = Classe.objects.get(id=classe_id)
                matiere = Matiere.objects.get(id=matiere_id)
                professeur = Professeur.objects.get(id=professeur_id) if professeur_id else None
                
                EmploiDuTemps.objects.create(
                    classe=classe,
                    jour=jour,
                    heure_debut=heure_debut,
                    heure_fin=heure_fin,
                    matiere=matiere,
                    professeur=professeur,
                    salle=salle,
                    type_cours=type_cours,
                    description=description
                )
                return redirect("gerer_emplois_temps")
            except (Classe.DoesNotExist, Matiere.DoesNotExist, Professeur.DoesNotExist):
                pass

    # Récupérer les données pour le formulaire
    classes = Classe.objects.all()
    matieres = Matiere.objects.all()
    professeurs = Professeur.objects.all()
    emplois = EmploiDuTemps.objects.all().order_by("classe", "jour", "heure_debut")
    
    return render(request, "ajouter_emploi.html", {
        "emplois": emplois,
        "classes": classes,
        "matieres": matieres,
        "professeurs": professeurs
    })

@login_required(login_url='connexion_admin')
def modifier_emploi_temps(request, id):
    emploi = get_object_or_404(EmploiDuTemps, id=id)
    if request.method == 'POST':
        form = EmploiDuTempsForm(request.POST, instance=emploi)
        if form.is_valid():
            form.save()
            return redirect('gerer_emplois_temps')
    else:
        form = EmploiDuTempsForm(instance=emploi)
    return render(request, 'ajouter_emploi_temps.html', {'form': form, 'modifier': True, 'emploi': emploi})

@login_required(login_url='connexion_admin')
def supprimer_emploi_temps(request, id):
    emploi = get_object_or_404(EmploiDuTemps, id=id)
    if request.method == 'POST':
        emploi.delete()
        return redirect('gerer_emplois_temps')
    return render(request, 'confirmer_suppression_emploi_temps.html', {'emploi': emploi})

@login_required(login_url='connexion_comptable')
def gerer_budget(request):
    budgets = Budget.objects.all()
    return render(request, 'gerer_budget.html', {'budgets': budgets})

@login_required(login_url='connexion_comptable')
def ajouter_budget(request):
    if request.method == 'POST':
        form = BudgetForm(request.POST)
        if form.is_valid():
            budget = form.save()
            # Créer une notification pour le proviseur
            from .notifications import NotificationService
            NotificationService.notifier_budget_ajoute(budget, request.user)
            return redirect('gerer_budget')
    else:
        form = BudgetForm()
    return render(request, 'ajouter_budget.html', {'form': form})

@login_required(login_url='connexion_comptable')
def modifier_budget(request, id):
    budget = get_object_or_404(Budget, id=id)
    if request.method == 'POST':
        form = BudgetForm(request.POST, instance=budget)
        if form.is_valid():
            budget = form.save()
            # Créer une notification pour le proviseur
            from .notifications import NotificationService
            NotificationService.notifier_budget_modifie(budget, request.user)
            return redirect('gerer_budget')
    else:
        form = BudgetForm(instance=budget)
    return render(request, 'ajouter_budget.html', {'form': form, 'modifier': True, 'budget': budget})

@login_required(login_url='connexion_comptable')
def supprimer_budget(request, id):
    budget = get_object_or_404(Budget, id=id)
    if request.method == 'POST':
        # Sauvegarder les informations avant suppression pour la notification
        budget_libelle = budget.libelle
        budget_montant = budget.montant
        budget_annee = budget.annee_scolaire.libelle
        budget.delete()
        # Créer une notification pour le proviseur
        from .notifications import NotificationService
        NotificationService.notifier_budget_supprime(budget_libelle, budget_montant, budget_annee, request.user)
        return redirect('gerer_budget')
    return render(request, 'confirmer_suppression_budget.html', {'budget': budget})

@login_required(login_url='connexion_comptable')
def gerer_documents(request):
    documents = Document.objects.all()
    return render(request, 'gerer_documents.html', {'documents': documents})

@login_required(login_url='connexion_comptable')
def ajouter_document(request):
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save()
            # Créer une notification pour le proviseur
            from .notifications import NotificationService
            NotificationService.notifier_document_ajoute(document, request.user)
            return redirect('gerer_documents')
    else:
        form = DocumentForm()
    return render(request, 'ajouter_document.html', {'form': form})

@login_required(login_url='connexion_comptable')
def modifier_document(request, id):
    document = get_object_or_404(Document, id=id)
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES, instance=document)
        if form.is_valid():
            document = form.save()
            # Créer une notification pour le proviseur
            from .notifications import NotificationService
            NotificationService.notifier_document_modifie(document, request.user)
            return redirect('gerer_documents')
    else:
        form = DocumentForm(instance=document)
    return render(request, 'ajouter_document.html', {'form': form, 'modifier': True, 'document': document})

@login_required(login_url='connexion_comptable')
def supprimer_document(request, id):
    document = get_object_or_404(Document, id=id)
    if request.method == 'POST':
        # Sauvegarder les informations avant suppression pour la notification
        document_titre = document.titre
        document_type = document.type_document
        document.delete()
        # Créer une notification pour le proviseur
        from .notifications import NotificationService
        NotificationService.notifier_document_supprime(document_titre, document_type, request.user)
        return redirect('gerer_documents')
    return render(request, 'confirmer_suppression_document.html', {'document': document})

@login_required(login_url='connexion_admin')
def gerer_reunions(request):
    reunions = Reunion.objects.all()
    return render(request, 'gerer_reunions.html', {'reunions': reunions})

@login_required(login_url='connexion_admin')
def ajouter_reunion(request):
    if request.method == 'POST':
        form = ReunionForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_reunions')
    else:
        form = ReunionForm()
    return render(request, 'ajouter_reunion.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_reunion(request, id):
    reunion = get_object_or_404(Reunion, id=id)
    if request.method == 'POST':
        form = ReunionForm(request.POST, instance=reunion)
        if form.is_valid():
            form.save()
            return redirect('gerer_reunions')
    else:
        form = ReunionForm(instance=reunion)
    return render(request, 'ajouter_reunion.html', {'form': form, 'modifier': True, 'reunion': reunion})

@login_required(login_url='connexion_admin')
def supprimer_reunion(request, id):
    reunion = get_object_or_404(Reunion, id=id)
    if request.method == 'POST':
        reunion.delete()
        return redirect('gerer_reunions')
    return render(request, 'confirmer_suppression_reunion.html', {'reunion': reunion})

@login_required(login_url='connexion_admin')
def gerer_candidatures(request):
    candidatures = Candidature.objects.all()
    return render(request, 'gerer_candidatures.html', {'candidatures': candidatures})

@login_required(login_url='connexion_admin')
def ajouter_candidature(request):
    if request.method == 'POST':
        form = CandidatureForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_candidatures')
    else:
        form = CandidatureForm()
    return render(request, 'ajouter_candidature.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_candidature(request, id):
    candidature = get_object_or_404(Candidature, id=id)
    if request.method == 'POST':
        form = CandidatureForm(request.POST, instance=candidature)
        if form.is_valid():
            form.save()
            return redirect('gerer_candidatures')
    else:
        form = CandidatureForm(instance=candidature)
    return render(request, 'ajouter_candidature.html', {'form': form, 'modifier': True, 'candidature': candidature})

@login_required(login_url='connexion_admin')
def supprimer_candidature(request, id):
    candidature = get_object_or_404(Candidature, id=id)
    if request.method == 'POST':
        candidature.delete()
        return redirect('gerer_candidatures')
    return render(request, 'confirmer_suppression_candidature.html', {'candidature': candidature})

@login_required(login_url='connexion_admin')
def gerer_programmes(request):
    programmes = Programme.objects.all().order_by('-date_debut')
    
    # Calculer les statistiques
    context = {
        'programmes': programmes,
        'niveaux_couverts': programmes.values('nom').distinct().count(),
        'matieres_couvertes': programmes.values('description').distinct().count(),
        'programmes_actifs': programmes.filter(actif=True).count(),
    }
    
    return render(request, 'gerer_programmes.html', context)

@login_required(login_url='connexion_admin')
def ajouter_programme(request):
    if request.method == 'POST':
        form = ProgrammeForm(request.POST)
        if form.is_valid():
            try:
                programme = form.save()
                messages.success(request, f'Programme "{programme.nom}" ajouté avec succès!')
                return redirect('gerer_programmes')
            except Exception as e:
                messages.error(request, f'Erreur lors de la sauvegarde: {str(e)}')
        else:
            messages.error(request, 'Erreur dans le formulaire. Veuillez corriger les champs.')
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = ProgrammeForm()
    
    return render(request, 'ajouter_programme.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_programme(request, id):
    programme = get_object_or_404(Programme, id=id)
    if request.method == 'POST':
        form = ProgrammeForm(request.POST, instance=programme)
        if form.is_valid():
            try:
                programme = form.save()
                messages.success(request, f'Programme "{programme.nom}" modifié avec succès!')
                return redirect('gerer_programmes')
            except Exception as e:
                messages.error(request, f'Erreur lors de la modification: {str(e)}')
        else:
            messages.error(request, 'Erreur dans le formulaire. Veuillez corriger les champs.')
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = ProgrammeForm(instance=programme)
    
    return render(request, 'ajouter_programme.html', {'form': form, 'modifier': True, 'programme': programme})

@login_required(login_url='connexion_admin')
def supprimer_programme(request, id):
    programme = get_object_or_404(Programme, id=id)
    if request.method == 'POST':
        programme.delete()
        return redirect('gerer_programmes')
    return render(request, 'confirmer_suppression_programme.html', {'programme': programme})

@login_required(login_url='connexion_admin')
def gerer_evaluations(request):
    evaluations = Evaluation.objects.all()
    return render(request, 'gerer_evaluations.html', {'evaluations': evaluations})

@login_required(login_url='connexion_admin')
def ajouter_evaluation(request):
    if request.method == 'POST':
        form = EvaluationForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_evaluations')
    else:
        form = EvaluationForm()
    return render(request, 'ajouter_evaluation.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_evaluation(request, id):
    evaluation = get_object_or_404(Evaluation, id=id)
    if request.method == 'POST':
        form = EvaluationForm(request.POST, instance=evaluation)
        if form.is_valid():
            form.save()
            return redirect('gerer_evaluations')
    else:
        form = EvaluationForm(instance=evaluation)
    return render(request, 'ajouter_evaluation.html', {'form': form, 'modifier': True, 'evaluation': evaluation})

@login_required(login_url='connexion_admin')
def supprimer_evaluation(request, id):
    evaluation = get_object_or_404(Evaluation, id=id)
    if request.method == 'POST':
        evaluation.delete()
        return redirect('gerer_evaluations')
    return render(request, 'confirmer_suppression_evaluation.html', {'evaluation': evaluation})

@login_required(login_url='connexion_admin')
def gerer_livres(request):
    livres = Livre.objects.all()
    return render(request, 'gerer_livres.html', {'livres': livres})

@login_required(login_url='connexion_admin')
def ajouter_livre(request):
    if request.method == 'POST':
        print(f"🔍 POST reçu: {request.POST}")
        
        # Ajouter des valeurs par défaut si les champs sont vides
        post_data = request.POST.copy()
        if not post_data.get('nombre_exemplaires'):
            post_data['nombre_exemplaires'] = '1'
        if not post_data.get('exemplaires_disponibles'):
            post_data['exemplaires_disponibles'] = '1'
        
        form = LivreForm(post_data)
        print(f"🔍 Formulaire créé: {form}")
        print(f"🔍 Formulaire valide: {form.is_valid()}")
        
        if form.is_valid():
            try:
                livre = form.save()
                print(f"✅ Livre sauvegardé: {livre}")
                messages.success(request, f'Livre "{livre.titre}" ajouté avec succès!')
                return redirect('gerer_livres')
            except Exception as e:
                print(f"❌ Erreur lors de la sauvegarde: {e}")
                messages.error(request, f'Erreur lors de la sauvegarde: {str(e)}')
        else:
            print(f"❌ Erreurs du formulaire: {form.errors}")
            messages.error(request, 'Erreur dans le formulaire. Veuillez corriger les champs.')
            for field, errors in form.errors.items():
                for error in errors:
                    messages.error(request, f'{field}: {error}')
    else:
        form = LivreForm()
    
    return render(request, 'ajouter_livre.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_livre(request, id):
    livre = get_object_or_404(Livre, id=id)
    if request.method == 'POST':
        form = LivreForm(request.POST, instance=livre)
        if form.is_valid():
            form.save()
            return redirect('gerer_livres')
    else:
        form = LivreForm(instance=livre)
    return render(request, 'ajouter_livre.html', {'form': form, 'modifier': True, 'livre': livre})

@login_required(login_url='connexion_admin')
def supprimer_livre(request, id):
    livre = get_object_or_404(Livre, id=id)
    if request.method == 'POST':
        livre.delete()
        return redirect('gerer_livres')
    return render(request, 'confirmer_suppression_livre.html', {'livre': livre})

@login_required(login_url='connexion_admin')
def gerer_certificats(request):
    certificats = CertificatDiplome.objects.all()
    return render(request, 'gerer_certificats.html', {'certificats': certificats})

@login_required(login_url='connexion_admin')
def ajouter_certificat(request):
    if request.method == 'POST':
        form = CertificatForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_certificats')
    else:
        form = CertificatForm()
    return render(request, 'ajouter_certificat.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_certificat(request, id):
    certificat = get_object_or_404(CertificatDiplome, id=id)
    if request.method == 'POST':
        form = CertificatForm(request.POST, instance=certificat)
        if form.is_valid():
            form.save()
            return redirect('gerer_certificats')
    else:
        form = CertificatForm(instance=certificat)
    return render(request, 'ajouter_certificat.html', {'form': form, 'modifier': True, 'certificat': certificat})

@login_required(login_url='connexion_admin')
def supprimer_certificat(request, id):
    certificat = get_object_or_404(CertificatDiplome, id=id)
    if request.method == 'POST':
        certificat.delete()
        return redirect('gerer_certificats')
    return render(request, 'confirmer_suppression_certificat.html', {'certificat': certificat})

@login_required(login_url='connexion_admin')
def gerer_cours(request):
    cours = Cours.objects.all()
    return render(request, 'gerer_cours.html', {'cours': cours})

@login_required(login_url='connexion_admin')
def ajouter_cours(request):
    if request.method == 'POST':
        form = CoursForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_cours')
    else:
        form = CoursForm()
    return render(request, 'ajouter_cours.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_cours(request, id):
    cours = get_object_or_404(Cours, id=id)
    if request.method == 'POST':
        form = CoursForm(request.POST, instance=cours)
        if form.is_valid():
            form.save()
            return redirect('gerer_cours')
    else:
        form = CoursForm(instance=cours)
    return render(request, 'ajouter_cours.html', {'form': form, 'modifier': True, 'cours': cours})

@login_required(login_url='connexion_admin')
def supprimer_cours(request, id):
    cours = get_object_or_404(Cours, id=id)
    if request.method == 'POST':
        cours.delete()
        return redirect('gerer_cours')
    return render(request, 'confirmer_suppression_cours.html', {'cours': cours})

@login_required(login_url='connexion_comptable')
def gerer_reglements(request):
    reglements = Reglement.objects.all()
    return render(request, 'gerer_reglements.html', {'reglements': reglements})

@login_required(login_url='connexion_comptable')
def ajouter_reglement(request):
    if request.method == 'POST':
        form = ReglementForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_reglements')
    else:
        form = ReglementForm()
    return render(request, 'ajouter_reglement.html', {'form': form})

@login_required(login_url='connexion_comptable')
def modifier_reglement(request, id):
    reglement = get_object_or_404(Reglement, id=id)
    if request.method == 'POST':
        form = ReglementForm(request.POST, instance=reglement)
        if form.is_valid():
            form.save()
            return redirect('gerer_reglements')
    else:
        form = ReglementForm(instance=reglement)
    return render(request, 'ajouter_reglement.html', {'form': form, 'modifier': True, 'reglement': reglement})

@login_required(login_url='connexion_comptable')
def supprimer_reglement(request, id):
    reglement = get_object_or_404(Reglement, id=id)
    if request.method == 'POST':
        reglement.delete()
        return redirect('gerer_reglements')
    return render(request, 'confirmer_suppression_reglement.html', {'reglement': reglement})

@login_required(login_url='connexion_comptable')
def gerer_depenses(request):
    depenses = Depense.objects.all()
    return render(request, 'gerer_depenses.html', {'depenses': depenses})

@login_required(login_url='connexion_comptable')
def ajouter_depense(request):
    if request.method == 'POST':
        form = DepenseForm(request.POST)
        if form.is_valid():
            depense = form.save()
            # Créer une notification pour le proviseur
            from .notifications import NotificationService
            NotificationService.notifier_depense_ajoutee(depense, request.user)
            return redirect('gerer_depenses')
    else:
        form = DepenseForm()
    return render(request, 'ajouter_depense.html', {'form': form})

@login_required(login_url='connexion_comptable')
def modifier_depense(request, id):
    depense = get_object_or_404(Depense, id=id)
    if request.method == 'POST':
        form = DepenseForm(request.POST, instance=depense)
        if form.is_valid():
            depense = form.save()
            # Créer une notification pour le proviseur
            from .notifications import NotificationService
            NotificationService.notifier_depense_modifiee(depense, request.user)
            return redirect('gerer_depenses')
    else:
        form = DepenseForm(instance=depense)
    return render(request, 'ajouter_depense.html', {'form': form, 'modifier': True, 'depense': depense})

@login_required(login_url='connexion_comptable')
def supprimer_depense(request, id):
    depense = get_object_or_404(Depense, id=id)
    if request.method == 'POST':
        # Sauvegarder les informations avant suppression pour la notification
        depense_libelle = depense.libelle
        depense_montant = depense.montant
        depense_date = depense.date
        depense.delete()
        # Créer une notification pour le proviseur
        from .notifications import NotificationService
        NotificationService.notifier_depense_supprimee(depense_libelle, depense_montant, depense_date, request.user)
        return redirect('gerer_depenses')
    return render(request, 'confirmer_suppression_depense.html', {'depense': depense})

@login_required(login_url='connexion_comptable')
def gerer_maintenances(request):
    # Récupérer les tickets de maintenance
    tickets = Maintenance.objects.all().order_by('-date_debut')
    
    # Calculer les statistiques basées sur le champ 'actif'
    tickets_en_cours = tickets.filter(actif=True).count()
    tickets_termines = tickets.filter(actif=False).count()
    tickets_total = tickets.count()
    
    context = {
        'tickets': tickets,
        'tickets_en_attente': 0,  # Pas de statut dans le modèle actuel
        'tickets_en_cours': tickets_en_cours,
        'tickets_termines': tickets_termines,
    }
    
    return render(request, 'gerer_maintenances.html', context)

@login_required(login_url='connexion_comptable')
def ajouter_maintenance(request):
    if request.method == 'POST':
        form = MaintenanceForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_maintenances')
    else:
        form = MaintenanceForm()
    return render(request, 'ajouter_maintenance.html', {'form': form})

@login_required(login_url='connexion_comptable')
def modifier_maintenance(request, id):
    maintenance = get_object_or_404(Maintenance, id=id)
    if request.method == 'POST':
        form = MaintenanceForm(request.POST, instance=maintenance)
        if form.is_valid():
            form.save()
            return redirect('gerer_maintenances')
    else:
        form = MaintenanceForm(instance=maintenance)
    return render(request, 'ajouter_maintenance.html', {'form': form, 'modifier': True, 'maintenance': maintenance})

@login_required(login_url='connexion_comptable')
def supprimer_maintenance(request, id):
    maintenance = get_object_or_404(Maintenance, id=id)
    if request.method == 'POST':
        maintenance.delete()
        return redirect('gerer_maintenances')
    return render(request, 'confirmer_suppression_maintenance.html', {'maintenance': maintenance})

def gerer_inscriptions(request):
    eleves = Eleve.objects.all()
    return render(request, 'gerer_inscriptions.html', {'eleves': eleves})

def inscrire_eleve(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        prenom = request.POST.get('prenom')
        email = request.POST.get('email')
        classe_id = request.POST.get('classe')  # ID de la classe

        classe_obj = get_object_or_404(Classe, id=classe_id)

        Eleve.objects.create(
            nom=nom,
            prenom=prenom,
            email=email,
            classe=classe_obj
        )

        return redirect('gerer_inscriptions')

@login_required(login_url='connexion_admin')
def valider_inscription(request, id):
    inscription = get_object_or_404(Inscription, id=id)
    inscription.validee = True
    inscription.save()
    return redirect('gerer_inscriptions')

@login_required(login_url='connexion_admin')
def refuser_inscription(request, id):
    inscription = get_object_or_404(Inscription, id=id)
    inscription.delete()
    return redirect('gerer_inscriptions')

@login_required(login_url='connexion_admin')
def organiser_horaires(request):
    return render(request, 'organiser_horaires.html')
@login_required(login_url='connexion_admin')
def analyser_resultats(request):
    return render(request, 'analyser_resultats.html')
@login_required(login_url='connexion_admin')
def produire_docs_archiver(request):
    return render(request, 'produire_docs_archiver.html')
@login_required(login_url='connexion_admin')
def planifier_reunions(request):
    return render(request, 'planifier_reunions.html')
@login_required(login_url='connexion_admin')
def recruter_enseignants(request):
    return render(request, 'recruter_enseignants.html')
@login_required(login_url='connexion_admin')

# views.py

def ajouter_candidature_recrutement(request):
    return render(request, 'ajouter_candidature.html')

def creer_admin(request):
    if request.method == 'POST':
        form = AdminForm(request.POST)
        if form.is_valid():
            admin = form.save(commit=False)
            # Si vous avez un champ password dans le formulaire
            password = form.cleaned_data.get('password')
            if password:
                admin.set_password(password)  # Hash le mot de passe
            admin.save()
            messages.success(request, "Administrateur créé avec succès.")
            return redirect('connexion_admin')
    else:
        form = AdminForm()
    return render(request, 'creer_admin.html', {'form': form})

# Vue pour connecter un admin

def deconnexion_admin(request):
    try:
        del request.session['admin_id']
    except KeyError:
        pass
    return redirect('connexion_admin')
@login_required(login_url='connexion_admin')
def gerer_bibliotheque(request):
    return render(request, 'gerer_bibliotheque.html')

from django.contrib.auth.hashers import make_password
from .models import Admin

def inscription_admin(request):
    if request.method == 'POST':
        username = request.POST.get('username')  # Changé de 'nom' à 'username'
        email = request.POST.get('email')
        mot_de_passe = request.POST.get('mot_de_passe')
        poste = request.POST.get('poste', '')  # Optionnel
        
        if not username or not email or not mot_de_passe:
            messages.error(request, "Tous les champs sont obligatoires.")
            return render(request, 'inscription_admin.html')
        
        if Admin.objects.filter(email=email).exists():
            messages.error(request, "Un admin avec cet email existe déjà.")
            return render(request, 'inscription_admin.html')
        
        if Admin.objects.filter(username=username).exists():
            messages.error(request, "Un admin avec ce nom d'utilisateur existe déjà.")
            return render(request, 'inscription_admin.html')
        
        # Création avec les bons champs
        admin = Admin.objects.create_user(  # Utilisez create_user pour AbstractUser
            username=username,
            email=email,
            password=mot_de_passe,  # create_user hash automatiquement
            poste=poste
        )
        
        messages.success(request, "Inscription réussie. Vous pouvez vous connecter.")
        return redirect('connexion_admin')
    
    return render(request, 'inscription_admin.html')
from django.contrib.auth.hashers import check_password
from django.shortcuts import render, redirect
from django.contrib.auth import authenticate, login
from django.contrib import messages
from django.contrib.auth.models import User


def deconnexion_eleve(request):
    logout(request)
    return redirect('connexion_eleve')

def deconnexion_unifiee(request):
    """Vue de déconnexion unifiée pour tous les rôles"""
    logout(request)
    # Nettoyer les sessions spécifiques aux rôles
    if 'user_role' in request.session:
        del request.session['user_role']
    if 'user_id' in request.session:
        del request.session['user_id']
    if 'admin_id' in request.session:
        del request.session['admin_id']
    
    return redirect('connexion_unifiee')








def gerer_documents(request):
    # ton code ici
    return render(request, 'gerer_documents.html')

@login_required(login_url='connexion_admin')
def gerer_prof(request):
    """Vue pour la gestion des professeurs"""
    # Pour l'instant, rediriger vers la gestion des rôles admin
    # car il n'y a pas encore de modèle Professeur spécifique
    return redirect('gerer_roles_admin')

def ajouter_prof(request):
    """Vue pour ajouter un professeur"""
    # Pour l'instant, rediriger vers la gestion des rôles admin
    # car il n'y a pas encore de modèle Professeur spécifique
    return redirect('ajouter_utilisateur_role')

def prof_dashboard(request):
    """Dashboard pour les professeurs"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        from .models import Professeur, Classe, Eleve, AnneeScolaire, Note, Devoir, Empechement
        from django.utils import timezone
        from datetime import timedelta
        from django.db import models
        
        professeur = Professeur.objects.get(user=request.user)
        
        # Récupérer l'année scolaire active
        annee_active = AnneeScolaire.objects.filter(active=True).first()
        
        # Récupérer les classes du professeur
        classes = Classe.objects.filter(
            professeurs=professeur,
            annee_scolaire=annee_active
        ).prefetch_related('eleves')
        
        # Calculer les statistiques réelles
        total_eleves = sum(classe.effectif_actuel for classe in classes)
        total_classes = classes.count()
        
        # Statistiques des notes
        notes_professeur = Note.objects.filter(
            eleve__classe__in=classes
        )
        total_notes = notes_professeur.count()
        moyenne_generale = notes_professeur.aggregate(
            avg=models.Avg('note')
        )['avg'] or 0
        
        # Devoirs programmés cette semaine
        debut_semaine = timezone.now().date()
        fin_semaine = debut_semaine + timedelta(days=7)
        noms_classes = [classe.nom for classe in classes]
        devoirs_semaine = Devoir.objects.filter(
            classe__in=noms_classes,
            date_remise__range=[debut_semaine, fin_semaine]
        ).count()
        
        # Empêchements récents
        empachements_recents = Empechement.objects.filter(
            utilisateur=request.user
        ).order_by('-date_debut')[:3]
        
        # Activités récentes (notes ajoutées récemment)
        activites_recentes = notes_professeur.order_by('-date_evaluation')[:5]
        
        # Prochaines échéances (devoirs)
        prochaines_echeances = Devoir.objects.filter(
            classe__in=noms_classes,
            date_remise__gte=timezone.now().date()
        ).order_by('date_remise')[:5]
        
        # Données pour les graphiques
        classes_data = []
        eleves_data = []
        labels = []
        
        for classe in classes:
            labels.append(classe.nom)
            classes_data.append(1)
            eleves_data.append(classe.effectif_actuel)
        
        # Si pas de classes, ajouter des données par défaut
        if not classes_data:
            labels = ['Aucune classe assignée']
            classes_data = [0]
            eleves_data = [0]
        
        # Répartition des notes
        notes_excellent = notes_professeur.filter(note__gte=16).count()
        notes_bien = notes_professeur.filter(note__gte=14, note__lt=16).count()
        notes_moyen = notes_professeur.filter(note__gte=10, note__lt=14).count()
        notes_insuffisant = notes_professeur.filter(note__lt=10).count()
        
        context = {
            'professeur': professeur,
            'user': request.user,
            'classes': classes,
            'total_eleves': total_eleves,
            'total_classes': total_classes,
            'total_notes': total_notes,
            'moyenne_generale': round(moyenne_generale, 2) if moyenne_generale else 0,
            'devoirs_semaine': devoirs_semaine,
            'classes_data': classes_data,
            'eleves_data': eleves_data,
            'labels': labels,
            'annee_active': annee_active,
            'empachements_recents': empachements_recents,
            'activites_recentes': activites_recentes,
            'prochaines_echeances': prochaines_echeances,
            'notes_repartition': {
                'excellent': notes_excellent,
                'bien': notes_bien,
                'moyen': notes_moyen,
                'insuffisant': notes_insuffisant
            }
        }
        return render(request, 'prof_dashboard.html', context)
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès au dashboard professeur.")
        return redirect('connexion_unifiee')


def ajouter_classe(request):
    """Vue pour ajouter une classe"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        from .models import Professeur, AnneeScolaire, Classe
        professeur = Professeur.objects.get(user=request.user)
        
        from .forms import ProfesseurClasseForm
        
        if request.method == 'POST':
            form = ProfesseurClasseForm(request.POST)
            if form.is_valid():
                classe = form.save(commit=False)
                classe.professeur_principal = professeur
                annee_active = AnneeScolaire.objects.filter(active=True).first()
                if annee_active:
                    classe.annee_scolaire = annee_active
                classe.save()
                classe.professeurs.add(professeur)
                messages.success(request, f"Classe '{classe.nom}' créée avec succès!")
                return redirect('prof_dashboard')
            else:
                messages.error(request, "Veuillez corriger les erreurs dans le formulaire.")
        else:
            form = ProfesseurClasseForm()
        
        context = {
            'professeur': professeur,
            'form': form,
            'niveaux': Classe.NIVEAUX_CHOICES
        }
        return render(request, 'ajouter_classe.html', context)
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')


def gerer_classe(request):
    """Vue pour gérer les classes"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        from .models import Professeur, Classe, AnneeScolaire
        professeur = Professeur.objects.get(user=request.user)
        
        annee_active = AnneeScolaire.objects.filter(active=True).first()
        classes = Classe.objects.filter(
            professeurs=professeur,
            annee_scolaire=annee_active
        ).prefetch_related('eleves')
        
        # Filtrage par recherche
        search = request.GET.get('search', '')
        niveau_filter = request.GET.get('niveau', '')
        
        if search:
            classes = classes.filter(nom__icontains=search)
        
        if niveau_filter:
            classes = classes.filter(niveau=niveau_filter)
        
        context = {
            'professeur': professeur,
            'classes': classes,
            'search': search,
            'niveau_filter': niveau_filter,
            'niveaux': Classe.NIVEAUX_CHOICES
        }
        return render(request, 'gerer_classe.html', context)
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')


def programmer_devoir(request):
    """Vue pour programmer un devoir"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        from .models import Professeur, Classe
        from .forms import ProfesseurDevoirForm
        professeur = Professeur.objects.get(user=request.user)
        
        if request.method == 'POST':
            form = ProfesseurDevoirForm(request.POST)
            if form.is_valid():
                devoir = form.save()
                messages.success(request, f"Devoir '{devoir.titre}' programmé avec succès!")
                return redirect('prof_dashboard')
            else:
                messages.error(request, "Veuillez corriger les erreurs dans le formulaire.")
        else:
            form = ProfesseurDevoirForm()
        
        # Récupérer les devoirs existants du professeur
        noms_classes = [classe.nom for classe in professeur.classes.all()]
        devoirs = Devoir.objects.filter(classe__in=noms_classes).order_by('-date_remise')
        
        context = {
            'professeur': professeur,
            'form': form,
            'devoirs': devoirs
        }
        return render(request, 'programmer_devoir.html', context)
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')


def inserer_notes(request):
    """Vue pour insérer des notes avec saisie libre"""
    from django.http import HttpResponse
    
    message = ""
    
    if request.method == 'POST':
        eleve_nom = request.POST.get('eleve_nom', '').strip()
        classe_nom = request.POST.get('classe_nom', '').strip()
        matiere_nom = request.POST.get('matiere_nom', '').strip()
        note = request.POST.get('note', '').strip()
        bareme = request.POST.get('bareme', '').strip()
        coefficient = request.POST.get('coefficient', '').strip()
        commentaire = request.POST.get('commentaire', '').strip()
        
        # Validation des champs requis
        if not eleve_nom or not classe_nom or not matiere_nom or not note or not bareme:
            message = "❌ Veuillez remplir tous les champs obligatoires."
        else:
            try:
                from .models import Professeur, Eleve, Matiere, Note, Classe, Trimestre
                from datetime import date
                
                # Récupérer le premier professeur
                professeur = Professeur.objects.first()
                
                # Créer ou récupérer la classe
                classe, created = Classe.objects.get_or_create(
                    nom=classe_nom,
                    defaults={
                        'niveau': '6ème',
                        'effectif_max': 35,
                        'professeur_principal': professeur,
                        'description': f"Classe: {classe_nom}"
                    }
                )
                
                # Créer ou récupérer l'élève
                eleve, created = Eleve.objects.get_or_create(
                    nom=eleve_nom,
                    defaults={
                        'prenom': eleve_nom.split()[0] if eleve_nom.split() else eleve_nom,
                        'nom': eleve_nom,
                        'email': f"{eleve_nom.lower().replace(' ', '.')}@ecole.com",
                        'classe': classe
                    }
                )
                
                # Créer ou récupérer la matière
                matiere, created = Matiere.objects.get_or_create(
                    nom=matiere_nom,
                    defaults={
                        'code': matiere_nom[:3].upper(),
                        'description': f"Matière: {matiere_nom}"
                    }
                )
                
                # Créer la note
                note_obj = Note.objects.create(
                    eleve=eleve,
                    matiere=matiere,
                    note=float(note),
                    bareme=float(bareme),
                    coefficient=float(coefficient) if coefficient else 1.0,
                    commentaire=commentaire,
                    date_evaluation=date.today(),
                    trimestre=Trimestre.objects.filter(actif=True).first() or Trimestre.objects.first()
                )
                
                message = f"✅ Note de {eleve_nom} enregistrée avec succès dans la classe {classe_nom}!"
                    
            except Exception as e:
                message = f"❌ Erreur lors de l'enregistrement: {str(e)}"
    
    # Récupérer les notes récentes
    try:
        from .models import Note
        notes_recentes = Note.objects.all().order_by('-date_evaluation')[:20]
    except:
        notes_recentes = []
    
    # Créer une réponse HTML simple et fonctionnelle
    html = f"""
    <!DOCTYPE html>
    <html>
    <head>
        <title>Insérer des Notes - SEN'ÉCOLE</title>
        <link href="https://cdn.jsdelivr.net/npm/bootstrap@5.3.2/dist/css/bootstrap.min.css" rel="stylesheet">
        <style>
            body {{ background: linear-gradient(135deg, #667eea 0%, #764ba2 100%); min-height: 100vh; }}
            .form-container {{ background: rgba(255, 255, 255, 0.95); border-radius: 20px; padding: 2rem; box-shadow: 0 8px 32px rgba(0, 0, 0, 0.1); }}
            .btn-modern {{ background: linear-gradient(45deg, #667eea, #764ba2); border: none; color: white; padding: 12px 30px; border-radius: 25px; font-weight: 600; }}
        </style>
    </head>
    <body>
        <div class="container py-5">
            <div class="row">
                <div class="col-md-6">
                    <div class="form-container">
                        <h2 class="text-primary mb-3">Insérer des Notes</h2>
                        <p class="text-muted">Enregistrer les notes de vos élèves</p>
                        
                        {f'<div class="alert alert-success">{message}</div>' if message and '✅' in message else ''}
                        {f'<div class="alert alert-danger">{message}</div>' if message and '❌' in message else ''}
                        
                        <form method="post">
                            <div class="mb-3">
                                <label for="eleve_nom" class="form-label">Nom de l'élève</label>
                                <input type="text" class="form-control" id="eleve_nom" name="eleve_nom" 
                                       placeholder="Ex: Mariama Sow" required>
                            </div>
                            <div class="mb-3">
                                <label for="classe_nom" class="form-label">Classe</label>
                                <input type="text" class="form-control" id="classe_nom" name="classe_nom" 
                                       placeholder="Ex: 6ème A" required>
                            </div>
                            <div class="mb-3">
                                <label for="matiere_nom" class="form-label">Matière</label>
                                <input type="text" class="form-control" id="matiere_nom" name="matiere_nom" 
                                       placeholder="Ex: Mathématiques" required>
                            </div>
                            <div class="mb-3">
                                <label for="note" class="form-label">Note</label>
                                <input type="number" class="form-control" id="note" name="note" 
                                       step="0.01" min="0" max="20" placeholder="Ex: 15.5" required>
                            </div>
                            <div class="mb-3">
                                <label for="bareme" class="form-label">Barème</label>
                                <input type="number" class="form-control" id="bareme" name="bareme" 
                                       step="0.01" min="1" value="20" required>
                            </div>
                            <div class="mb-3">
                                <label for="coefficient" class="form-label">Coefficient</label>
                                <input type="number" class="form-control" id="coefficient" name="coefficient" 
                                       step="0.1" min="0.1" value="1.0">
                            </div>
                            <div class="mb-3">
                                <label for="commentaire" class="form-label">Commentaire</label>
                                <textarea class="form-control" id="commentaire" name="commentaire" 
                                          rows="3" placeholder="Commentaire sur la note..."></textarea>
                            </div>
                            
                            <div class="d-flex justify-content-between">
                                <a href="/prof_dashboard/" class="btn btn-outline-secondary">Retour</a>
                                <button type="submit" class="btn btn-modern">Enregistrer la Note</button>
                            </div>
                        </form>
                    </div>
                </div>
                
                <div class="col-md-6">
                    <div class="form-container">
                        <h4 class="text-primary mb-3">Notes Enregistrées ({len(notes_recentes)})</h4>
                        
                        {f'''
                        <div class="table-responsive">
                            <table class="table table-hover">
                                <thead class="table-primary">
                                    <tr>
                                        <th>Élève</th>
                                        <th>Classe</th>
                                        <th>Matière</th>
                                        <th>Note</th>
                                        <th>Date</th>
                                    </tr>
                                </thead>
                                <tbody>
                                    {''.join([f'''
                                    <tr>
                                        <td><strong>{note.eleve.nom}</strong></td>
                                        <td><span class="badge bg-info">{note.eleve.classe.nom}</span></td>
                                        <td>{note.matiere.nom}</td>
                                        <td><span class="badge bg-success">{note.note}/{note.bareme}</span></td>
                                        <td>{note.date_evaluation.strftime('%d/%m/%Y')}</td>
                                    </tr>
                                    ''' for note in notes_recentes])}
                                </tbody>
                            </table>
                        </div>
                        ''' if notes_recentes else '''
                        <div class="text-center text-muted py-4">
                            <p>Aucune note enregistrée</p>
                            <small>Les notes apparaîtront ici après enregistrement</small>
                        </div>
                        '''}
                    </div>
                </div>
            </div>
        </div>
    </body>
    </html>
    """
    
    return HttpResponse(html)


def telecharger_notes_csv(request):
    """Vue pour télécharger les notes en CSV"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        from .models import Professeur, Note
        import csv
        from django.http import HttpResponse
        
        professeur = Professeur.objects.get(user=request.user)
        notes = Note.objects.filter(
            eleve__classe__professeur_principal=professeur
        ).order_by('-date_evaluation')
        
        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="notes_professeur.csv"'
        
        writer = csv.writer(response)
        writer.writerow(['Élève', 'Classe', 'Matière', 'Note', 'Barème', 'Coefficient', 'Date', 'Commentaire'])
        
        for note in notes:
            writer.writerow([
                note.eleve.nom,
                note.eleve.classe.nom if note.eleve.classe else 'N/A',
                note.matiere.nom,
                note.note,
                note.bareme,
                note.coefficient,
                note.date_evaluation.strftime('%d/%m/%Y'),
                note.commentaire or ''
            ])
        
        return response
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')


def telecharger_notes_excel(request):
    """Vue pour télécharger les notes en Excel"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    try:
        from .models import Professeur, Note
        import openpyxl
        from django.http import HttpResponse
        
        professeur = Professeur.objects.get(user=request.user)
        notes = Note.objects.filter(
            eleve__classe__professeur_principal=professeur
        ).order_by('-date_evaluation')
        
        # Créer un nouveau classeur Excel
        wb = openpyxl.Workbook()
        ws = wb.active
        ws.title = "Notes Professeur"
        
        # En-têtes
        headers = ['Élève', 'Classe', 'Matière', 'Note', 'Barème', 'Coefficient', 'Date', 'Commentaire']
        for col, header in enumerate(headers, 1):
            ws.cell(row=1, column=col, value=header)
        
        # Données
        for row, note in enumerate(notes, 2):
            ws.cell(row=row, column=1, value=note.eleve.nom)
            ws.cell(row=row, column=2, value=note.eleve.classe.nom if note.eleve.classe else 'N/A')
            ws.cell(row=row, column=3, value=note.matiere.nom)
            ws.cell(row=row, column=4, value=note.note)
            ws.cell(row=row, column=5, value=note.bareme)
            ws.cell(row=row, column=6, value=note.coefficient)
            ws.cell(row=row, column=7, value=note.date_evaluation.strftime('%d/%m/%Y'))
            ws.cell(row=row, column=8, value=note.commentaire or '')
        
        response = HttpResponse(content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
        response['Content-Disposition'] = 'attachment; filename="notes_professeur.xlsx"'
        
        wb.save(response)
        return response
    except Professeur.DoesNotExist:
        messages.error(request, "Vous n'avez pas les droits d'accès.")
        return redirect('connexion_unifiee')
    except ImportError:
        messages.error(request, "openpyxl n'est pas installé. Installez-le avec: pip install openpyxl")
        return redirect('inserer_notes')


def signaler_empechement(request):
    """Vue pour signaler un empêchement"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    from .models import Empechement
    from .forms import ProfesseurEmpechementForm
        
    if request.method == 'POST':
        form = ProfesseurEmpechementForm(request.POST)
        if form.is_valid():
            empechement = form.save(commit=False)
            empechement.utilisateur = request.user
            empechement.save()
            messages.success(request, "Empêchement signalé avec succès!")
            return redirect('signaler_empechement')
        else:
            messages.error(request, "Veuillez corriger les erreurs dans le formulaire.")
    else:
        form = ProfesseurEmpechementForm()
    
    # Récupérer les empêchements de l'utilisateur
    empechements = Empechement.objects.filter(utilisateur=request.user).order_by('-date_debut')
        
    context = {
        'form': form,
        'empechements': empechements
    }
    return render(request, 'signaler_empechement.html', context)

def ajouter_empechement_form(request):
    """Vue pour afficher le formulaire d'ajout d'empêchement"""
    if not request.user.is_authenticated:
        return redirect('connexion_unifiee')
    
    from .forms import ProfesseurEmpechementForm
    
    if request.method == 'POST':
        form = ProfesseurEmpechementForm(request.POST)
        if form.is_valid():
            empechement = form.save(commit=False)
            empechement.utilisateur = request.user
            empechement.save()
            messages.success(request, "Empêchement signalé avec succès!")
            return redirect('signaler_empechement')
        else:
            messages.error(request, "Veuillez corriger les erreurs dans le formulaire.")
    else:
        form = ProfesseurEmpechementForm()
    
    context = {
        'form': form,
    }
    return render(request, 'ajouter_empechement_form.html', context)

def inscription_comptable(request):
    if request.method == 'POST':
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        if password != password2:
            messages.error(request, "Les mots de passe ne correspondent pas.")
            return render(request, 'inscription_comptable.html')
        if User.objects.filter(username=email).exists():
            messages.error(request, "Un compte existe déjà avec cet email.")
            return render(request, 'inscription_comptable.html')
        from django.contrib.auth.hashers import make_password
        comptable = Comptable.objects.create(nom=nom, email=email, mot_de_passe=make_password(password))
        comptable.save()
        user = User.objects.create_user(username=email, email=email, password=password, first_name=nom)
        user.save()
        messages.success(request, "Inscription réussie. Vous pouvez vous connecter.")
        return redirect('connexion_comptable')
    return render(request, 'inscription_comptable.html')

def connexion_comptable(request):
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        
        # Essayer d'abord avec l'email comme nom d'utilisateur
        user = authenticate(request, username=email, password=password)
        
        # Si ça ne marche pas, essayer de trouver l'utilisateur par email
        if user is None:
            try:
                user_obj = User.objects.get(email=email)
                user = authenticate(request, username=user_obj.username, password=password)
            except User.DoesNotExist:
                pass
        
        if user is not None:
            login(request, user)
            return redirect('dashboard_comptable')
        else:
            messages.error(request, "Email ou mot de passe incorrect.")
    return render(request, 'connexion_comptable.html')

def inscription_eleve(request):
    qr_code_url = None
    eleve_verifie = None
    qr_code_error = None
    if request.method == 'POST' and 'qr_code' in request.FILES:
        # Vérification d'un élève par QR code
        qr_file = request.FILES['qr_code']
        try:
            img = Image.open(qr_file)
            decoded = decode(img)
            if decoded:
                qr_token = decoded[0].data.decode('utf-8')
                try:
                    eleve_verifie = Eleve.objects.get(qr_token=qr_token)
                except Eleve.DoesNotExist:
                    qr_code_error = "Aucun élève trouvé avec ce QR code."
            else:
                qr_code_error = "QR code invalide ou non reconnu."
        except Exception as e:
            qr_code_error = f"Erreur lors du décodage du QR code : {e}"
        return render(request, 'inscription_eleve.html', {
            'eleve_verifie': eleve_verifie,
            'qr_code_error': qr_code_error,
        })
    if request.method == 'POST' and 'qr_code' not in request.FILES:
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        classe = request.POST.get('classe')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        if password != password2:
            messages.error(request, "Les mots de passe ne correspondent pas.")
            return render(request, 'inscription_eleve.html')
        if User.objects.filter(username=email).exists():
            messages.error(request, "Un compte existe déjà avec cet email.")
            return render(request, 'inscription_eleve.html')
        
        # Générer un token QR unique
        qr_token = secrets.token_urlsafe(32)
        
        from django.contrib.auth.hashers import make_password
        eleve = Eleve.objects.create(
            nom=nom, 
            email=email, 
            classe_id=classe if classe else None, 
            mot_de_passe=make_password(password),
            qr_token=qr_token
        )
        eleve.save()
        
        # Générer le QR code à partir du qr_token
        qr = qrcode.make(eleve.qr_token)
        buffer = BytesIO()
        qr.save(buffer, format="PNG")
        qr_code_data = buffer.getvalue()
        qr_code_url = "data:image/png;base64," + base64.b64encode(qr_code_data).decode()
        messages.success(request, "Inscription réussie. Voici votre QR code unique.")
        return render(request, 'inscription_eleve.html', {'qr_code_url': qr_code_url})
    return render(request, 'inscription_eleve.html')



@login_required(login_url='connexion_admin')
def gerer_classe(request):
    classes = Classe.objects.all()
    return render(request, 'gerer_classe.html', {'classes': classes})

@login_required(login_url='connexion_admin')
def ajouter_classe(request):
    if request.method == 'POST':
        form = ClasseForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_classe')
    else:
        form = ClasseForm()
    return render(request, 'ajouter_classe.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_classe(request, id):
    classe = get_object_or_404(Classe, id=id)
    if request.method == 'POST':
        form = ClasseForm(request.POST, instance=classe)
        if form.is_valid():
            form.save()
            return redirect('gerer_classe')
    else:
        form = ClasseForm(instance=classe)
    return render(request, 'ajouter_classe.html', {'form': form, 'modifier': True, 'classe': classe})

@login_required(login_url='connexion_admin')
def supprimer_classe(request, id):
    classe = get_object_or_404(Classe, id=id)
    if request.method == 'POST':
        classe.delete()
        return redirect('gerer_classe')
    return render(request, 'confirmer_suppression_classe.html', {'classe': classe})

@login_required(login_url='connexion_admin')

def programmer_devoir(request):
    if request.method == "POST":
        form = DevoirForm(request.POST)
        if form.is_valid():
            form.save()  # Enregistre le devoir en base
            return redirect('liste_devoirs')  # Redirection après ajout
    else:
        form = DevoirForm()

    # Correction : on trie par 'date_remise' au lieu de 'date'
    devoirs = Devoir.objects.all().order_by('-date_remise')
    classes = Classe.objects.all()
    return render(request, 'programmer_devoir.html', {'form': form, 'devoirs': devoirs, 'classes': classes})

@login_required(login_url='connexion_admin')
def inserer_notes(request):
    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('inserer_notes')
    else:
        form = NoteForm()
    # Afficher la liste des notes déjà saisies
    from .models import Note
    notes = Note.objects.all()
    return render(request, 'inserer_notes.html', {'form': form, 'notes': notes})

@login_required(login_url='connexion_admin')
def signaler_empechement(request):
    return render(request, 'signaler_empechement.html')

@login_required(login_url='connexion_admin')
def cours_en_ligne(request):
    return render(request, 'cours_en_ligne.html')

@login_required(login_url='connexion_admin')
def inserer_ressources(request):
    if request.method == 'POST':
        form = RessourceForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('inserer_ressources')
    else:
        form = RessourceForm()
    from .models import Ressource
    ressources = Ressource.objects.all()
    return render(request, 'inserer_ressources.html', {'form': form, 'ressources': ressources})

@login_required(login_url='connexion_admin')
def ajouter_docs_exercices(request):
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('ajouter_docs_exercices')
    else:
        form = DocumentForm()
    from .models import Document
    documents = Document.objects.all()
    return render(request, 'ajouter_docs_exercices.html', {'form': form, 'documents': documents})

@login_required(login_url='connexion_admin')
def supprimer_cours(request):
    return render(request, 'supprimer_cours.html')

def dashboard_comptable(request):
    return render(request, 'dashboard_comptable.html')

@login_required(login_url='connexion_eleve')
def dashboard_eleve(request):
    print("Fonction dashboard_eleve appelée")
    print(f"Utilisateur authentifié: {request.user.is_authenticated}")
    print(f"Nom d'utilisateur: {request.user.username}")
    return render(request, 'dashboard_eleve.html')

@login_required(login_url='connexion_eleve')
def liste_cours(request):
    cours = Cours.objects.all()
    return render(request, 'liste_cours.html', {'cours': cours})

@login_required(login_url='connexion_eleve')
def telecharger_cours(request, id):
    cours = get_object_or_404(Cours, id=id)
    # Supposons que le cours a un champ fichier (à adapter si besoin)
    return FileResponse(cours.fichier.open(), as_attachment=True, filename=cours.fichier.name)

@login_required(login_url='connexion_eleve')
def liste_notes(request):
    notes = Note.objects.filter(eleve=request.user.username)
    return render(request, 'liste_notes.html', {'notes': notes})

@login_required(login_url='connexion_eleve')
def telecharger_note(request, id):
    note = get_object_or_404(Note, id=id, eleve=request.user.username)
    # À adapter selon la structure réelle (ex : PDF, etc.)
    return FileResponse(note.fichier.open(), as_attachment=True, filename=note.fichier.name)

@login_required(login_url='connexion_eleve')
def faire_reclamation(request):
    if request.method == 'POST':
        form = ReclamationForm(request.POST)
        if form.is_valid():
            reclamation = form.save(commit=False)
            reclamation.eleve = request.user.username
            reclamation.save()
            return redirect('faire_reclamation')
    else:
        form = ReclamationForm()
    reclamations = Reclamation.objects.filter(eleve=request.user.username)
    return render(request, 'faire_reclamation.html', {'form': form, 'reclamations': reclamations})

@login_required(login_url='connexion_eleve')
def infos_eleve(request):
    eleve = get_object_or_404(Eleve, email=request.user.username)
    return render(request, 'infos_eleve.html', {'eleve': eleve})


# D'abord, créez l'utilisateur

def creer_user_pour_eleve():
    eleve = Eleve.objects.get(email='mohamed123@gmail.com')
    user = User.objects.create_user(
        username=eleve.email,  # Utilisez l'email comme username
        email=eleve.email,
        password='motdepasse123'  # Le mot de passe souhaité
    )
    print(f"User créé pour {eleve.nom}")

def gerer_emplois_temps(request):
    return render(request, 'gerer_emplois_temps.html')

def gerer_inscriptions(request):
    return render(request, 'gerer_inscriptions.html')

@login_required(login_url='connexion_comptable')
def suivre_depenses(request):
    return redirect('gerer_depenses')

@login_required(login_url='connexion_comptable')
def produire_docs_archiver(request):
    return redirect('gerer_documents')

@login_required(login_url='connexion_comptable')
def organiser_maintenance(request):
    return redirect('gerer_maintenances')

@login_required(login_url='connexion_comptable')
def proposer_ajustements(request):
    return render(request, 'proposer_ajustements.html')

@login_required(login_url='connexion_comptable')
def calculer_salaires(request):
    return render(request, 'calculer_salaires.html')

@login_required(login_url='connexion_comptable')
def rapports_financiers(request):
    return render(request, 'rapports_financiers.html')

@login_required(login_url='connexion_comptable')
def planification_financiere(request):
    return render(request, 'planification_financiere.html')

# Devoir CRUD
@login_required(login_url='connexion_admin')
def gerer_devoirs(request):
    devoirs = Devoir.objects.all()
    return render(request, 'gerer_devoirs.html', {'devoirs': devoirs})

@login_required(login_url='connexion_admin')
def ajouter_devoir(request):
    if request.method == 'POST':
        form = DevoirForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_devoirs')
    else:
        form = DevoirForm()
    return render(request, 'ajouter_devoir.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_devoir(request, id):
    devoir = get_object_or_404(Devoir, id=id)
    if request.method == 'POST':
        form = DevoirForm(request.POST, instance=devoir)
        if form.is_valid():
            form.save()
            return redirect('gerer_devoirs')
    else:
        form = DevoirForm(instance=devoir)
    return render(request, 'ajouter_devoir.html', {'form': form, 'modifier': True, 'devoir': devoir})

@login_required(login_url='connexion_admin')
def supprimer_devoir(request, id):
    devoir = get_object_or_404(Devoir, id=id)
    if request.method == 'POST':
        devoir.delete()
        return redirect('gerer_devoirs')
    return render(request, 'confirmer_suppression_devoir.html', {'devoir': devoir})

# Note CRUD
@login_required(login_url='connexion_admin')
def gerer_notes(request):
    notes = Note.objects.all()
    return render(request, 'gerer_notes.html', {'notes': notes})

@login_required(login_url='connexion_admin')
def ajouter_note(request):
    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_notes')
    else:
        form = NoteForm()
    return render(request, 'ajouter_note.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_note(request, id):
    note = get_object_or_404(Note, id=id)
    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            return redirect('gerer_notes')
    else:
        form = NoteForm(instance=note)
    return render(request, 'ajouter_note.html', {'form': form, 'modifier': True, 'note': note})

@login_required(login_url='connexion_admin')
def supprimer_note(request, id):
    note = get_object_or_404(Note, id=id)
    if request.method == 'POST':
        note.delete()
        return redirect('gerer_notes')
    return render(request, 'confirmer_suppression_note.html', {'note': note})

# Ressource CRUD
@login_required(login_url='connexion_admin')
def gerer_ressources(request):
    ressources = Ressource.objects.all()
    return render(request, 'gerer_ressources.html', {'ressources': ressources})

@login_required(login_url='connexion_admin')
def ajouter_ressource(request):
    if request.method == 'POST':
        form = RessourceForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('gerer_ressources')
    else:
        form = RessourceForm()
    return render(request, 'ajouter_ressource.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_ressource(request, id):
    ressource = get_object_or_404(Ressource, id=id)
    if request.method == 'POST':
        form = RessourceForm(request.POST, request.FILES, instance=ressource)
        if form.is_valid():
            form.save()
            return redirect('gerer_ressources')
    else:
        form = RessourceForm(instance=ressource)
    return render(request, 'ajouter_ressource.html', {'form': form, 'modifier': True, 'ressource': ressource})

@login_required(login_url='connexion_admin')
def supprimer_ressource(request, id):
    ressource = get_object_or_404(Ressource, id=id)
    if request.method == 'POST':
        ressource.delete()
        return redirect('gerer_ressources')
    return render(request, 'confirmer_suppression_ressource.html', {'ressource': ressource})

# Empechement CRUD
@login_required(login_url='connexion_admin')
def gerer_empechements(request):
    empechements = Empechement.objects.all()
    return render(request, 'gerer_empechements.html', {'empechements': empechements})

@login_required(login_url='connexion_admin')
def ajouter_empechement(request):
    if request.method == 'POST':
        form = EmpechementForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_empechements')
    else:
        form = EmpechementForm()
    return render(request, 'ajouter_empechement.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_empechement(request, id):
    empechement = get_object_or_404(Empechement, id=id)
    if request.method == 'POST':
        form = EmpechementForm(request.POST, instance=empechement)
        if form.is_valid():
            form.save()
            return redirect('gerer_empechements')
    else:
        form = EmpechementForm(instance=empechement)
    return render(request, 'ajouter_empechement.html', {'form': form, 'modifier': True, 'empechement': empechement})

@login_required(login_url='connexion_admin')
def supprimer_empechement(request, id):
    empechement = get_object_or_404(Empechement, id=id)
    if request.method == 'POST':
        empechement.delete()
        return redirect('gerer_empechements')
    return render(request, 'confirmer_suppression_empechement.html', {'empechement': empechement})

@login_required(login_url='connexion_eleve')
def ajouter_note(request):
    if request.method == 'POST':
        form = NoteForm(request.POST)
        if form.is_valid():
            note = form.save(commit=False)
            note.eleve = request.user.username
            note.save()
            return redirect('liste_notes')
    else:
        form = NoteForm()
    return render(request, 'ajouter_note.html', {'form': form})

@login_required(login_url='connexion_eleve')
def modifier_note(request, id):
    note = get_object_or_404(Note, id=id, eleve=request.user.username)
    if request.method == 'POST':
        form = NoteForm(request.POST, instance=note)
        if form.is_valid():
            form.save()
            return redirect('liste_notes')
    else:
        form = NoteForm(instance=note)
    return render(request, 'ajouter_note.html', {'form': form, 'modifier': True, 'note': note})

@login_required(login_url='connexion_eleve')
def supprimer_note(request, id):
    note = get_object_or_404(Note, id=id, eleve=request.user.username)
    if request.method == 'POST':
        note.delete()
        return redirect('liste_notes')
    return render(request, 'confirmer_suppression_note.html', {'note': note})

@login_required(login_url='connexion_eleve')
def modifier_infos_eleve(request):
    eleve = get_object_or_404(Eleve, email=request.user.username)
    from .forms import EleveForm
    if request.method == 'POST':
        form = EleveForm(request.POST, instance=eleve)
        if form.is_valid():
            form.save()
            return redirect('infos_eleve')
    else:
        form = EleveForm(instance=eleve)
    return render(request, 'modifier_infos_eleve.html', {'form': form})

@login_required(login_url='connexion_eleve')
def modifier_reclamation(request, id):
    reclamation = get_object_or_404(Reclamation, id=id, eleve=request.user.username)
    if request.method == 'POST':
        form = ReclamationForm(request.POST, instance=reclamation)
        if form.is_valid():
            form.save()
            return redirect('faire_reclamation')
    else:
        form = ReclamationForm(instance=reclamation)
    reclamations = Reclamation.objects.filter(eleve=request.user.username)
    return render(request, 'faire_reclamation.html', {'form': form, 'modifier': True, 'reclamation': reclamation, 'reclamations': reclamations})

@login_required(login_url='connexion_eleve')
def supprimer_reclamation(request, id):
    reclamation = get_object_or_404(Reclamation, id=id, eleve=request.user.username)
    if request.method == 'POST':
        reclamation.delete()
        return redirect('faire_reclamation')
    return render(request, 'confirmer_suppression_reclamation.html', {'reclamation': reclamation})



@login_required(login_url='connexion_admin')
def gerer_filieres(request):
    filieres = Filiere.objects.all()
    return render(request, 'gerer_filieres.html', {'filieres': filieres})

@login_required(login_url='connexion_admin')
def ajouter_filiere(request):
    if request.method == 'POST':
        form = FiliereForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_filieres')
    else:
        form = FiliereForm()
    return render(request, 'ajouter_filiere.html', {'form': form})

@login_required(login_url='connexion_admin')
def modifier_filiere(request, id):
    filiere = get_object_or_404(Filiere, id=id)
    if request.method == 'POST':
        form = FiliereForm(request.POST, instance=filiere)
        if form.is_valid():
            form.save()
            return redirect('gerer_filieres')
    else:
        form = FiliereForm(instance=filiere)
    return render(request, 'ajouter_filiere.html', {'form': form, 'modifier': True, 'filiere': filiere})

@login_required(login_url='connexion_admin')
def supprimer_filiere(request, id):
    filiere = get_object_or_404(Filiere, id=id)
    if request.method == 'POST':
        filiere.delete()
        return redirect('gerer_filieres')
    return render(request, 'confirmer_suppression_filiere.html', {'filiere': filiere})

from .forms import CoursForm

def programmer_cours(request):
    if request.method == 'POST':
        form = CoursForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('programmer_cours')  # ou vers une autre page
    else:
        form = CoursForm()

    return render(request, 'programmer_cours.html', {'form': form})

def suivre_programme(request):
    # Votre logique ici
    context = {}
    return render(request, 'suivre_programme.html', context)

def veiller_reglement(request):
    # ton code ici
    return render(request, 'veiller_reglement.html')

from django.shortcuts import render, get_object_or_404, redirect
from .models import ReglementArticle
from .forms import ReglementArticleForm

def veiller_reglement(request):
    # ✅ Récupérer les articles de règlement
    articles = ReglementArticle.objects.all().order_by('ordre')
    
    context = {'articles': articles}
    return render(request, 'veiller_reglement.html', context)

def ajouter_reglement(request):
    if request.method == 'POST':
        form = ReglementArticleForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('veiller_reglement')
    else:
        form = ReglementArticleForm()
    return render(request, 'ajouter_reglement.html', {'form': form})

def modifier_reglement(request, pk):
    article = get_object_or_404(ReglementArticle, pk=pk)
    if request.method == 'POST':
        form = ReglementArticleForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            return redirect('veiller_reglement')
    else:
        form = ReglementArticleForm(instance=article)
    return render(request, 'modifier_reglement.html', {'form': form})

def supprimer_reglement(request, pk):
    article = get_object_or_404(ReglementArticle, pk=pk)
    if request.method == 'POST':
        article.delete()
        return redirect('veiller_reglement')
    return render(request, 'supprimer_reglement.html', {'article': article})

from .forms import DepenseForm

def connexion_eleve(request):
    """Vue de connexion pour les élèves avec authentification à double facteur"""
    if request.method == 'POST':
        email = request.POST.get('email')
        password = request.POST.get('password')
        qr_code = request.POST.get('qr_code')
        
        try:
            eleve = Eleve.objects.get(email=email)
            
            # Vérifier le mot de passe
            if check_password(password, eleve.mot_de_passe):
                # Si QR code fourni, vérifier le token
                if qr_code:
                    if eleve.qr_token and eleve.qr_token == qr_code:
                        # Authentification réussie avec QR code
                        request.session['eleve_id'] = eleve.id
                        request.session['eleve_nom'] = eleve.nom
                        request.session['eleve_email'] = eleve.email
                        request.session['user_type'] = 'eleve'
                    if eleve.classe:
                        request.session['eleve_classe'] = eleve.classe.nom
                        messages.success(request, f'Connexion réussie, bienvenue {eleve.nom}!')
                        return redirect('dashboard_eleve')
                    else:
                        messages.error(request, "QR code invalide.")
                        return render(request, 'connexion_eleve.html', {'email': email, 'step': 'qr'})
                else:
                    # Première étape : mot de passe correct, demander QR code
                    return render(request, 'connexion_eleve.html', {'email': email, 'step': 'qr'})
            else:
                messages.error(request, "Email ou mot de passe incorrect.")
        except Eleve.DoesNotExist:
            messages.error(request, "Email ou mot de passe incorrect.")
        except Exception as e:
            messages.error(request, "Une erreur s'est produite lors de la connexion.")
    
    return render(request, 'connexion_eleve.html')

def generate_qr_code(request):
    """Générer un QR code pour un élève"""
    if request.method == 'POST':
        email = request.POST.get('email')
        try:
            eleve = Eleve.objects.get(email=email)
            
            # Générer un nouveau token QR si nécessaire
            if not eleve.qr_token:
                eleve.qr_token = secrets.token_urlsafe(32)
                eleve.save()
            
            # Générer le QR code
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(eleve.qr_token)
            qr.make(fit=True)
            
            # Créer l'image QR
            img = qr.make_image(fill_color="black", back_color="white")
            
            # Convertir en base64
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            qr_code_data = base64.b64encode(buffer.getvalue()).decode()
            
            return JsonResponse({
                'success': True,
                'qr_code': f"data:image/png;base64,{qr_code_data}",
                'token': eleve.qr_token
            })
        except Eleve.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Élève non trouvé'})
        except Exception as e:
            return JsonResponse({'success': False, 'error': str(e)})
    
    return JsonResponse({'success': False, 'error': 'Méthode non autorisée'})

from django.shortcuts import redirect

def verify_qr_code(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        email = data.get('email')
        qr_token = data.get('qr_token')

        try:
            eleve = Eleve.objects.get(email=email)
            if eleve.qr_token == qr_token:
                # Redirection vers le tableau de bord élève
                return redirect('dashboard_eleve')
            else:
                return redirect('erreur_qr')
        except Eleve.DoesNotExist:
            return redirect('erreur_qr')
    
    return redirect('erreur_qr')

    # ... ta logique de vérification QR ...
    # 'dashboard_eleve' est le name= de l'URL dans urls.py

def inscription_eleve(request):
    qr_code_url = None
    eleve_verifie = None
    qr_code_error = None
    if request.method == 'POST' and 'qr_code' in request.FILES:
        # Vérification d'un élève par QR code
        qr_file = request.FILES['qr_code']
        try:
            img = Image.open(qr_file)
            decoded = decode(img)
            if decoded:
                qr_token = decoded[0].data.decode('utf-8')
                try:
                    eleve_verifie = Eleve.objects.get(qr_token=qr_token)
                except Eleve.DoesNotExist:
                    qr_code_error = "Aucun élève trouvé avec ce QR code."
            else:
                qr_code_error = "QR code invalide ou non reconnu."
        except Exception as e:
            qr_code_error = f"Erreur lors du décodage du QR code : {e}"
        return render(request, 'inscription_eleve.html', {
            'eleve_verifie': eleve_verifie,
            'qr_code_error': qr_code_error,
        })
    if request.method == 'POST' and 'qr_code' not in request.FILES:
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        classe = request.POST.get('classe')
        password = request.POST.get('password')
        password2 = request.POST.get('password2')
        if password != password2:
            messages.error(request, "Les mots de passe ne correspondent pas.")
            return render(request, 'inscription_eleve.html')
        if User.objects.filter(username=email).exists():
            messages.error(request, "Un compte existe déjà avec cet email.")
            return render(request, 'inscription_eleve.html')
        
        # Générer un token QR unique
        qr_token = secrets.token_urlsafe(32)
        
        from django.contrib.auth.hashers import make_password
        eleve = Eleve.objects.create(
            nom=nom, 
            email=email, 
            classe_id=classe if classe else None, 
            mot_de_passe=make_password(password),
            qr_token=qr_token
        )
        eleve.save()
        
        # Générer le QR code à partir du qr_token
        qr = qrcode.make(eleve.qr_token)
        buffer = BytesIO()
        qr.save(buffer, format="PNG")
        qr_code_data = buffer.getvalue()
        qr_code_url = "data:image/png;base64," + base64.b64encode(qr_code_data).decode()
        messages.success(request, "Inscription réussie. Voici votre QR code unique.")
        return render(request, 'inscription_eleve.html', {'qr_code_url': qr_code_url})
    return render(request, 'inscription_eleve.html')

@login_required(login_url='connexion_admin')
def ajouter_information(request):
    if request.method == 'POST':
        # Traiter les données du formulaire
        titre = request.POST.get('titre')
        description = request.POST.get('description')
        # ... autres champs
        
        # Sauvegarder en base
        # Information.objects.create(...)
        
        return redirect('gerer_inscriptions')
    
    return render(request, 'ajouter_info.html')

from django.contrib.auth.decorators import login_required
from .models import Inscription  # Remplacez par votre modèle

# Dans votre views.py
from django.shortcuts import render, redirect
from django.contrib import messages
@login_required
def gerer_inscriptions(request):
    if request.method == 'POST':
        # Traitement du formulaire d'ajout d'inscription
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        telephone = request.POST.get('telephone')
        niveau = request.POST.get('niveau')
        commentaire = request.POST.get('commentaire')
        
        try:
            # Créer une nouvelle inscription
            inscription = Inscription.objects.create(
                nom=nom,
                email=email,
                telephone=telephone,
                niveau=niveau,
                commentaire=commentaire,
                statut='en_attente',  # statut par défaut
                date_inscription=timezone.now()
            )
            
            messages.success(request, f'Inscription de {nom} ajoutée avec succès!')
            
        except Exception as e:
            messages.error(request, f'Erreur lors de l\'ajout: {str(e)}')
        
        return redirect('gerer_inscriptions')
    
    # Récupérer toutes les inscriptions en attente
    inscriptions = Inscription.objects.filter(statut='en_attente').order_by('-date_inscription')
    
    context = {
        'inscriptions': inscriptions
    }
    
    return render(request, 'gerer_inscriptions.html', context)

# Vue alternative si vous préférez une page séparée
@login_required
def ajouter_inscription(request):
    if request.method == 'POST':
        # Même logique que ci-dessus
        pass
    
    return render(request, 'ajouter_inscription.html')

from django.contrib.auth.decorators import login_required
from .models import Inscription  # Remplacez par votre modèle

@login_required
def gerer_inscriptions(request):
    if request.method == 'POST':
        # Traitement du formulaire d'ajout d'inscription
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        telephone = request.POST.get('telephone')
        niveau = request.POST.get('niveau')
        commentaire = request.POST.get('commentaire')
        
        try:
            # Créer une nouvelle inscription
            inscription = Inscription.objects.create(
                nom=nom,
                email=email,
                validee=False,  # Non validée par défaut
                date_inscription=timezone.now()
            )
            
            messages.success(request, f'Inscription de {nom} ajoutée avec succès!')
            
        except Exception as e:
            messages.error(request, f'Erreur lors de l\'ajout: {str(e)}')
        
        return redirect('gerer_inscriptions')
    
    # Récupérer toutes les inscriptions non validées (en attente)
    inscriptions = Inscription.objects.filter(validee=False).order_by('-date_inscription')
    
    context = {
        'inscriptions': inscriptions
    }
    
    return render(request, 'gerer_inscriptions.html', context)

# Vue alternative si vous préférez une page séparée
@login_required
def ajouter_inscription(request):
    if request.method == 'POST':
        # Même logique que ci-dessus
        pass
    
    return render(request, 'ajouter_inscription.html')

from django.contrib.auth.decorators import login_required
from .models import Inscription  # Remplacez par votre modèle

@login_required
def gerer_inscriptions(request):
    if request.method == 'POST':
        # Traitement du formulaire d'ajout d'inscription
        nom = request.POST.get('nom')
        email = request.POST.get('email')
        telephone = request.POST.get('telephone')
        niveau = request.POST.get('niveau')
        commentaire = request.POST.get('commentaire')
        
        try:
            # Créer une nouvelle inscription
            inscription = Inscription.objects.create(
                nom=nom,
                email=email,
                validee=False,  # Non validée par défaut
                date_inscription=timezone.now()
            )
            
            messages.success(request, f'Inscription de {nom} ajoutée avec succès!')
            
        except Exception as e:
            messages.error(request, f'Erreur lors de l\'ajout: {str(e)}')
        
        return redirect('gerer_inscriptions')
    
    # Récupérer toutes les inscriptions non validées (en attente)
    inscriptions = Inscription.objects.filter(validee=False).order_by('-date_inscription')
    
    context = {
        'inscriptions': inscriptions
    }
    
    return render(request, 'gerer_inscriptions.html', context)

# Vue alternative si vous préférez une page séparée
@login_required
def ajouter_inscription(request):
    if request.method == 'POST':
        # Même logique que ci-dessus
        pass
    
    return render(request, 'ajouter_inscription.html')

def ajouter_document(request):
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            form.save()
            return redirect('gerer_documents')  # <- redirige après enregistrement
    else:
        form = DocumentForm()
        messages.success(request, "Document enregistré avec succès !")
    return render(request, 'ajouter_document.html', {'form': form})

# Fonctions supprimées car les modèles/formulaires correspondants n'existent pas
# def proposer_ajustements(request):
# def calculer_salaires(request):
# def liste_salaires(request):
# def rapports_financiers(request):
# def planification_financiere(request):

def mot_de_passe_oublie(request):
    message = ''
    if request.method == 'POST':
        email = request.POST.get('email')
        # Ici tu pourras envoyer un mail plus tard
        message = "Si cet email existe, un lien de réinitialisation a été envoyé."
    return render(request, 'mot_de_passe_oublie.html', {'message': message})

@login_required(login_url='connexion_admin')
def gerer_qr_codes(request):
    """Vue pour gérer les QR codes de tous les élèves"""
    eleves = Eleve.objects.all().order_by('nom')
    
    # Générer les QR codes en base64 pour l'affichage
    for eleve in eleves:
        if eleve.qr_token:
            qr = qrcode.QRCode(version=1, box_size=10, border=5)
            qr.add_data(eleve.qr_token)
            qr.make(fit=True)
            img = qr.make_image(fill_color="black", back_color="white")
            
            buffer = BytesIO()
            img.save(buffer, format='PNG')
            eleve.qr_code_base64 = base64.b64encode(buffer.getvalue()).decode()
    
    # Statistiques
    total_eleves = eleves.count()
    qr_codes_generes = eleves.filter(qr_token__isnull=False).count()
    sans_qr_code = total_eleves - qr_codes_generes
    
    context = {
        'eleves': eleves,
        'total_eleves': total_eleves,
        'qr_codes_generes': qr_codes_generes,
        'sans_qr_code': sans_qr_code,
    }
    
    return render(request, 'gerer_qr_codes.html', context)

@login_required(login_url='connexion_admin')
def generate_qr_code_eleve(request, eleve_id):
    """Générer un QR code pour un élève spécifique"""
    if request.method == 'POST':
        try:
            eleve = Eleve.objects.get(id=eleve_id)
            
            # Générer un nouveau token QR
            eleve.qr_token = secrets.token_urlsafe(32)
            eleve.save()
            
            return JsonResponse({
                'success': True,
                'message': f'QR code généré pour {eleve.nom}'
            })
        except Eleve.DoesNotExist:
            return JsonResponse({
                'success': False,
                'error': 'Élève non trouvé'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return JsonResponse({
        'success': False,
        'error': 'Méthode non autorisée'
    })

@login_required(login_url='connexion_admin')
def generate_all_qr_codes(request):
    """Générer des QR codes pour tous les élèves qui n'en ont pas"""
    if request.method == 'POST':
        try:
            eleves_sans_qr = Eleve.objects.filter(qr_token__isnull=True)
            count = 0
            
            for eleve in eleves_sans_qr:
                eleve.qr_token = secrets.token_urlsafe(32)
                eleve.save()
                count += 1
            
            return JsonResponse({
                'success': True,
                'count': count,
                'message': f'{count} QR codes générés avec succès'
            })
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return JsonResponse({
        'success': False,
        'error': 'Méthode non autorisée'
    })

@login_required(login_url='connexion_admin')
def reset_qr_code_eleve(request, eleve_id):
    """Réinitialiser le QR code d'un élève"""
    if request.method == 'POST':
        try:
            eleve = Eleve.objects.get(id=eleve_id)
            eleve.qr_token = None
            eleve.save()
            
            messages.success(request, f'QR code réinitialisé pour {eleve.nom}')
            return redirect('gerer_qr_codes')
        except Eleve.DoesNotExist:
            messages.error(request, 'Élève non trouvé')
        except Exception as e:
            messages.error(request, f'Erreur: {str(e)}')
    
    return redirect('gerer_qr_codes')

@login_required(login_url='connexion_admin')
def selectionner_eleve(request):
    """Vue pour sélectionner un élève avec filtres par classe"""
    # Récupérer tous les niveaux disponibles
    niveaux = Classe.objects.values_list('niveau', flat=True).distinct().order_by('niveau')
    
    # Récupérer toutes les filières
    filieres = Filiere.objects.all().order_by('nom')
    
    # Filtres
    niveau_filter = request.GET.get('niveau', '')
    filiere_filter = request.GET.get('filiere', '')
    classe_filter = request.GET.get('classe', '')
    search_query = request.GET.get('search', '')
    
    # Récupérer les classes selon les filtres
    classes = Classe.objects.all()
    if niveau_filter:
        classes = classes.filter(niveau=niveau_filter)
    if filiere_filter:
        classes = classes.filter(filiere_id=filiere_filter)
    if classe_filter:
        classes = classes.filter(id=classe_filter)
    
    # Récupérer les élèves selon les filtres
    eleves = Eleve.objects.all()
    if classe_filter:
        eleves = eleves.filter(classe_id=classe_filter)
    if search_query:
        eleves = eleves.filter(
            models.Q(nom__icontains=search_query) |
            models.Q(email__icontains=search_query)
        )
    
    # Statistiques
    stats = {
        'total_eleves': Eleve.objects.count(),
        'eleves_avec_qr': Eleve.objects.filter(qr_token__isnull=False).count(),
        'eleves_sans_qr': Eleve.objects.filter(qr_token__isnull=True).count(),
        'classes_utilisees': Classe.objects.filter(eleve__isnull=False).distinct().count(),
    }
    
    context = {
        'eleves': eleves,
        'classes': classes,
        'niveaux': niveaux,
        'filieres': filieres,
        'niveau_filter': niveau_filter,
        'filiere_filter': filiere_filter,
        'classe_filter': classe_filter,
        'search_query': search_query,
        'stats': stats,
    }
    
    return render(request, 'selectionner_eleve.html', context)

from django.shortcuts import render, redirect
from .models import Programme

def liste_programmes(request):
    programmes = Programme.objects.all().order_by('date_cours', 'heure_debut')

    if request.method == 'POST':
        # récupération des données du formulaire (à adapter selon ton formulaire)
        classe = request.POST.get('classe')
        matiere = request.POST.get('matiere')

        date_cours = request.POST.get('date')
        heure_debut = request.POST.get('heure_debut')
        heure_fin = request.POST.get('heure_fin')
        
        # créer un nouveau Programme (ici, il faut récupérer les objets Classe, Matiere associés)
        # Exemples simplifiés, à adapter selon ta logique
        from .models import Classe, Matiere
        classe_obj = Classe.objects.get(nom=classe)
        matiere_obj = Matiere.objects.get(nom=matiere)
        
        Programme.objects.create(
            classe=classe_obj,
            matiere=matiere_obj,
            date_cours=date_cours,
            heure_debut=heure_debut,
            heure_fin=heure_fin,
        )
        return redirect('liste_programmes')  # redirection pour éviter le repost du form

    return render(request, 'ton_template.html', {'programmes': programmes})

from django.shortcuts import render, redirect
from .forms import CandidatureForm

def ajouter_candidature(request):
    if request.method == "POST":
        form = CandidatureForm(request.POST)
        if form.is_valid():
            form.save()
            # Après sauvegarde, on redirige pour éviter la double soumission
            return redirect("liste_candidatures")  
        else:
            # Formulaire invalide : rester sur la page et afficher erreurs
            return render(request, "ajouter_candidature.html", {"form": form})
    
    else:
        form = CandidatureForm()

    return render(request, "ajouter_candidature.html", {"form": form})

from django.shortcuts import render
from .models import Candidature

def liste_candidatures(request):
    candidatures = Candidature.objects.all()
    return render(request, "liste_candidatures.html", {"candidatures": candidatures})

from django.shortcuts import render
from .models import Classe

def liste_classes(request):
    classes = Classe.objects.all()  # récupère toutes les classes
    return render(request, 'liste_classes.html', {'classes': classes})

# views.py
from django.shortcuts import render, redirect
from .models import Devoir
from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
import json

def liste_devoirs(request):
    devoirs = Devoir.objects.all().order_by('date_remise', 'classe')
    return render(request, 'programmer_devoir.html', {'devoirs': devoirs})

@csrf_exempt
def ajouter_devoir(request):
    if request.method == "POST":
        data = json.loads(request.body)
        titre = data.get('titre')
        classe = data.get('classe')
        description = data.get('description', '')
        date_remise = data.get('date_remise')
        heure_remise = data.get('heure_remise', '08:00')

        # Vérifier doublon
        if Devoir.objects.filter(titre=titre, classe=classe, date_remise=date_remise).exists():
            return JsonResponse({'error': 'Devoir déjà existant'}, status=400)

        devoir = Devoir.objects.create(
            titre=titre,
            classe=classe,
            description=description,
            date_remise=date_remise,
            heure_remise=heure_remise
        )
        return JsonResponse({
            'id': devoir.id,
            'titre': devoir.titre,
            'classe': devoir.classe,
            'description': devoir.description,
            'date_remise': str(devoir.date_remise),
            'heure_remise': str(devoir.heure_remise)
        })

# Import des vues d'inscription depuis le module dédié
from .views_inscriptions import (
    gerer_inscriptions,
    valider_inscription,
    rejeter_inscription,
    modifier_inscription,
    supprimer_inscription,
    exporter_inscriptions,
    statistiques_inscriptions,
    api_inscription_detail,
    api_valider_inscription,
    api_supprimer_inscription
)

# Nouvelles vues pour les fonctionnalités ajoutées au menu
@login_required(login_url='connexion_admin')
def gerer_classes(request):
    """Vue pour la gestion des classes et effectifs"""
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'ajouter':
            form = ClasseForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Classe ajoutée avec succès!')
                return redirect('gerer_classes')
        elif action == 'modifier':
            classe_id = request.POST.get('classe_id')
            classe = get_object_or_404(Classe, id=classe_id)
            form = ClasseForm(request.POST, instance=classe)
            if form.is_valid():
                form.save()
                messages.success(request, 'Classe modifiée avec succès!')
                return redirect('gerer_classes')
        elif action == 'supprimer':
            classe_id = request.POST.get('classe_id')
            classe = get_object_or_404(Classe, id=classe_id)
            classe.delete()
            messages.success(request, 'Classe supprimée avec succès!')
            return redirect('gerer_classes')
    
    classes = Classe.objects.all().order_by('niveau', 'nom')
    form = ClasseForm()
    context = {
        'classes': classes,
        'form': form,
        'total_classes': classes.count(),
        'total_eleves': sum(classe.effectif_actuel for classe in classes),
        'moyenne_effectif': classes.aggregate(avg=models.Avg('effectif_actuel'))['avg__effectif_actuel'] or 0
    }
    return render(request, 'gerer_classes.html', context)

# Fonction gerer_absences supprimée - utilisez la version améliorée plus bas

@login_required(login_url='connexion_admin')
def gerer_carnet(request):
    """Vue pour la gestion du carnet de correspondance"""
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'ajouter':
            form = CarnetCorrespondanceForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Message ajouté au carnet avec succès!')
                return redirect('gerer_carnet')
        elif action == 'modifier':
            message_id = request.POST.get('message_id')
            message = get_object_or_404(CarnetCorrespondance, id=message_id)
            form = CarnetCorrespondanceForm(request.POST, instance=message)
            if form.is_valid():
                form.save()
                messages.success(request, 'Message modifié avec succès!')
                return redirect('gerer_carnet')
        elif action == 'supprimer':
            message_id = request.POST.get('message_id')
            message = get_object_or_404(CarnetCorrespondance, id=message_id)
            message.delete()
            messages.success(request, 'Message supprimé avec succès!')
            return redirect('gerer_carnet')
        elif action == 'repondre':
            message_id = request.POST.get('message_id')
            message = get_object_or_404(CarnetCorrespondance, id=message_id)
            reponse = request.POST.get('reponse')
            if reponse:
                message.reponse = reponse
                message.date_reponse = timezone.now()
                message.save()
                messages.success(request, 'Réponse ajoutée avec succès!')
                return redirect('gerer_carnet')
    
    messages_carnet = CarnetCorrespondance.objects.all().order_by('-date_creation')
    form = CarnetCorrespondanceForm()
    context = {
        'messages_carnet': messages_carnet,
        'form': form,
        'total_messages': messages_carnet.count(),
        'messages_non_lus': messages_carnet.filter(lu=False).count(),
        'messages_avec_reponse': messages_carnet.filter(reponse__isnull=False).exclude(reponse='').count(),
        'messages_sans_reponse': messages_carnet.filter(reponse__isnull=True).count()
    }
    return render(request, 'gerer_carnet.html', context)

@login_required(login_url='connexion_admin')
def gerer_historique(request):
    """Vue pour la gestion de l'historique scolaire"""
    if request.method == 'POST':
        eleve_id = request.POST.get('eleve')
        annee_scolaire_id = request.POST.get('annee_scolaire')
        if eleve_id and annee_scolaire_id:
            try:
                eleve = Eleve.objects.get(id=eleve_id)
                annee_scolaire = AnneeScolaire.objects.get(id=annee_scolaire_id)
                # Logique pour récupérer l'historique
                messages.success(request, f'Historique consulté pour {eleve.nom} - {annee_scolaire.nom}')
                return redirect('gerer_historique')
            except (Eleve.DoesNotExist, AnneeScolaire.DoesNotExist):
                messages.error(request, 'Élève ou année scolaire non trouvé')
    
    eleves = Eleve.objects.all().order_by('nom', 'prenom')
    annees_scolaires = AnneeScolaire.objects.all().order_by('-date_debut')
    
    context = {
        'eleves': eleves,
        'annees_scolaires': annees_scolaires,
        'total_eleves': eleves.count(),
        'total_annees': annees_scolaires.count(),
        'annee_actuelle': annees_scolaires.filter(active=True).first()
    }
    return render(request, 'gerer_historique.html', context)

@login_required(login_url='connexion_admin')
def gerer_matieres(request):
    """Vue pour la gestion des matières et coefficients"""
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'ajouter':
            form = MatiereForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Matière ajoutée avec succès!')
                return redirect('gerer_matieres')
        elif action == 'modifier':
            matiere_id = request.POST.get('matiere_id')
            matiere = get_object_or_404(Matiere, id=matiere_id)
            form = MatiereForm(request.POST, instance=matiere)
            if form.is_valid():
                form.save()
                messages.success(request, 'Matière modifiée avec succès!')
                return redirect('gerer_matieres')
        elif action == 'supprimer':
            matiere_id = request.POST.get('matiere_id')
            matiere = get_object_or_404(Matiere, id=matiere_id)
            matiere.delete()
            messages.success(request, 'Matière supprimée avec succès!')
            return redirect('gerer_matieres')
    
    matieres = Matiere.objects.all().order_by('nom')
    form = MatiereForm()
    context = {
        'matieres': matieres,
        'form': form,
        'total_matieres': matieres.count(),
        'matieres_actives': matieres.filter(active=True).count(),
        'moyenne_coefficient': matieres.aggregate(avg=models.Avg('coefficient'))['avg__coefficient'] or 0
    }
    return render(request, 'gerer_matieres.html', context)

@login_required(login_url='connexion_admin')
def gerer_bulletins(request):
    """Vue pour la gestion des bulletins et moyennes"""
    
    # Initialiser l'année scolaire et les trimestres s'ils n'existent pas
    annee_courante = AnneeScolaire.objects.filter(active=True).first()
    if not annee_courante:
        annee_courante = AnneeScolaire.objects.create(
            libelle=f"{timezone.now().year}-{timezone.now().year + 1}",
            date_debut=timezone.now().date(),
            date_fin=timezone.now().date(),
            active=True
        )
    
    # Créer les trimestres s'ils n'existent pas
    for numero in [1, 2, 3]:
        Trimestre.objects.get_or_create(
            annee_scolaire=annee_courante,
            numero=numero,
            defaults={
                'date_debut': timezone.now().date(),
                'date_fin': timezone.now().date()
            }
        )
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'ajouter':
            form = BulletinForm(request.POST)
            if form.is_valid():
                bulletin = form.save(commit=False)
                bulletin.genere = True
                bulletin.date_generation = timezone.now()
                bulletin.save()
                messages.success(request, 'Bulletin généré avec succès!')
                return redirect('gerer_bulletins')
        elif action == 'modifier':
            bulletin_id = request.POST.get('bulletin_id')
            bulletin = get_object_or_404(Bulletin, id=bulletin_id)
            form = BulletinForm(request.POST, instance=bulletin)
            if form.is_valid():
                form.save()
                messages.success(request, 'Bulletin modifié avec succès!')
                return redirect('gerer_bulletins')
        elif action == 'generer':
            trimestre_num = request.POST.get('trimestre')
            classe_id = request.POST.get('classe')
            
            # Vérifier que le trimestre existe, sinon le créer
            try:
                trimestre_obj = Trimestre.objects.get(numero=trimestre_num)
            except Trimestre.DoesNotExist:
                # Créer le trimestre s'il n'existe pas
                annee_courante = AnneeScolaire.objects.filter(active=True).first()
                if not annee_courante:
                    messages.error(request, 'Aucune année scolaire active trouvée.')
                    return redirect('gerer_bulletins')
                
                trimestre_obj = Trimestre.objects.create(
                    annee_scolaire=annee_courante,
                    numero=trimestre_num,
                    date_debut=timezone.now().date(),
                    date_fin=timezone.now().date()
                )
            
            # Logique de génération des bulletins
            eleves_query = Eleve.objects.filter(actif=True)
            if classe_id:
                eleves_query = eleves_query.filter(classe_id=classe_id)
            
            bulletins_crees = 0
            for eleve in eleves_query:
                if eleve.classe:  # Vérifier que l'élève a une classe
                    bulletin, created = Bulletin.objects.get_or_create(
                        eleve=eleve,
                        trimestre=trimestre_obj,
                        defaults={
                            'classe': eleve.classe,
                            'moyenne_generale': 0,
                            'genere': True,
                            'date_generation': timezone.now()
                        }
                    )
                    if created:
                        bulletins_crees += 1
            
            messages.success(request, f'{bulletins_crees} bulletins générés avec succès!')
            return redirect('gerer_bulletins')
        
        elif action == 'generer_tous':
            # Générer tous les bulletins pour tous les élèves actifs
            eleves = Eleve.objects.filter(actif=True)
            bulletins_crees = 0
            
            # S'assurer qu'il y a une année scolaire active
            annee_courante = AnneeScolaire.objects.filter(active=True).first()
            if not annee_courante:
                messages.error(request, 'Aucune année scolaire active trouvée.')
                return redirect('gerer_bulletins')
            
            for eleve in eleves:
                if eleve.classe:  # Vérifier que l'élève a une classe
                    for trimestre_num in [1, 2, 3]:
                        # Vérifier que le trimestre existe, sinon le créer
                        try:
                            trimestre_obj = Trimestre.objects.get(numero=trimestre_num, annee_scolaire=annee_courante)
                        except Trimestre.DoesNotExist:
                            trimestre_obj = Trimestre.objects.create(
                                annee_scolaire=annee_courante,
                                numero=trimestre_num,
                                date_debut=timezone.now().date(),
                                date_fin=timezone.now().date()
                            )
                        
                        bulletin, created = Bulletin.objects.get_or_create(
                            eleve=eleve,
                            trimestre=trimestre_obj,
                            defaults={
                                'classe': eleve.classe,
                                'moyenne_generale': 0,
                                'genere': True,
                                'date_generation': timezone.now()
                            }
                        )
                        if created:
                            bulletins_crees += 1
            
            messages.success(request, f'{bulletins_crees} bulletins générés avec succès!')
            return redirect('gerer_bulletins')
        
        elif action == 'supprimer':
            bulletin_id = request.POST.get('bulletin_id')
            bulletin = get_object_or_404(Bulletin, id=bulletin_id)
            bulletin.delete()
            messages.success(request, 'Bulletin supprimé avec succès!')
            return redirect('gerer_bulletins')
    
    bulletins = Bulletin.objects.all().order_by('-trimestre', 'eleve')
    form = BulletinForm()
    context = {
        'bulletins': bulletins,
        'form': form,
        'total_bulletins': bulletins.count(),
        'bulletins_genere': bulletins.filter(genere=True).count(),
        'moyenne_generale': bulletins.aggregate(avg=models.Avg('moyenne_generale'))['avg'] or 0
    }
    return render(request, 'gerer_bulletins.html', context)

@login_required(login_url='connexion_admin')
def exporter_bulletins_excel(request):
    """Export des bulletins en Excel"""
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    
    workbook = Workbook()
    worksheet = workbook.active
    worksheet.title = "Bulletins"
    
    # En-têtes
    headers = ['ID', 'Élève', 'Classe', 'Trimestre', 'Moyenne Générale', 'Rang', 'Date Génération']
    for col, header in enumerate(headers, 1):
        cell = worksheet.cell(row=1, column=col, value=header)
        cell.font = Font(bold=True)
        cell.fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
        cell.alignment = Alignment(horizontal="center")
    
    # Données
    bulletins = Bulletin.objects.select_related('eleve', 'eleve__classe', 'trimestre').all()
    for row, bulletin in enumerate(bulletins, 2):
        worksheet.cell(row=row, column=1, value=bulletin.id)
        worksheet.cell(row=row, column=2, value=bulletin.eleve.nom_complet)
        worksheet.cell(row=row, column=3, value=bulletin.eleve.classe.nom if bulletin.eleve.classe else '')
        worksheet.cell(row=row, column=4, value=bulletin.trimestre.nom if bulletin.trimestre else '')
        worksheet.cell(row=row, column=5, value=bulletin.moyenne_generale)
        worksheet.cell(row=row, column=6, value=bulletin.rang or '')
        worksheet.cell(row=row, column=7, value=bulletin.date_generation.strftime('%d/%m/%Y') if bulletin.date_generation else '')
    
    # Ajuster la largeur des colonnes
    for column in worksheet.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = (max_length + 2)
        worksheet.column_dimensions[column_letter].width = adjusted_width
    
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = 'attachment; filename=bulletins.xlsx'
    workbook.save(response)
    return response

@login_required(login_url='connexion_admin')
def creer_bulletins(request):
    """Vue pour la création de bulletins par classe avec interface moderne"""
    
    # Initialiser l'année scolaire et les trimestres s'ils n'existent pas
    annee_courante = AnneeScolaire.objects.filter(active=True).first()
    if not annee_courante:
        annee_courante = AnneeScolaire.objects.create(
            libelle=f"{timezone.now().year}-{timezone.now().year + 1}",
            date_debut=timezone.now().date(),
            date_fin=timezone.now().date(),
            active=True
        )
    
    # Créer les trimestres s'ils n'existent pas
    for numero in [1, 2, 3]:
        Trimestre.objects.get_or_create(
            annee_scolaire=annee_courante,
            numero=numero,
            defaults={
                'date_debut': timezone.now().date(),
                'date_fin': timezone.now().date()
            }
        )
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'generer_classes':
            # Génération par classes sélectionnées
            classes_data = request.POST.get('classes')
            trimestre_num = request.POST.get('trimestre')
            annee_id = request.POST.get('annee')
            
            if not trimestre_num:
                messages.error(request, 'Veuillez sélectionner un trimestre.')
                return redirect('creer_bulletins')
            
            try:
                classes_ids = json.loads(classes_data) if classes_data else []
            except json.JSONDecodeError:
                classes_ids = []
            
            if not classes_ids:
                messages.error(request, 'Veuillez sélectionner au moins une classe.')
                return redirect('creer_bulletins')
            
            # Récupérer le trimestre
            try:
                trimestre_obj = Trimestre.objects.get(numero=trimestre_num)
            except Trimestre.DoesNotExist:
                trimestre_obj = Trimestre.objects.create(
                    annee_scolaire=annee_courante,
                    numero=trimestre_num,
                    date_debut=timezone.now().date(),
                    date_fin=timezone.now().date()
                )
            
            # Générer les bulletins pour les classes sélectionnées
            bulletins_crees = 0
            classes_traitees = []
            
            for classe_id in classes_ids:
                try:
                    classe = Classe.objects.get(id=classe_id)
                    eleves = Eleve.objects.filter(classe=classe, actif=True)
                    
                    for eleve in eleves:
                        bulletin, created = Bulletin.objects.get_or_create(
                            eleve=eleve,
                            trimestre=trimestre_obj,
                            defaults={
                                'classe': eleve.classe,
                                'moyenne_generale': 0,
                                'genere': True,
                                'date_generation': timezone.now()
                            }
                        )
                        if created:
                            bulletins_crees += 1
                    
                    classes_traitees.append(classe.nom)
                    
                except Classe.DoesNotExist:
                    continue
            
            messages.success(request, f'{bulletins_crees} bulletins générés avec succès pour {len(classes_traitees)} classe(s) !')
            return redirect('creer_bulletins')
        
        elif action == 'generer_tous':
            # Génération de tous les bulletins
            eleves = Eleve.objects.filter(actif=True)
            bulletins_crees = 0
            
            for eleve in eleves:
                if eleve.classe:
                    for numero in [1, 2, 3]:
                        trimestre_obj = Trimestre.objects.get(
                            annee_scolaire=annee_courante,
                            numero=numero
                        )
                        bulletin, created = Bulletin.objects.get_or_create(
                            eleve=eleve,
                            trimestre=trimestre_obj,
                            defaults={
                                'classe': eleve.classe,
                                'moyenne_generale': 0,
                                'genere': True,
                                'date_generation': timezone.now()
                            }
                        )
                        if created:
                            bulletins_crees += 1
            
            messages.success(request, f'{bulletins_crees} bulletins générés avec succès pour tous les élèves !')
            return redirect('creer_bulletins')
    
    # Récupérer les données pour l'affichage
    classes = Classe.objects.all()
    annees_scolaires = AnneeScolaire.objects.all()
    
    # Statistiques
    total_classes = classes.count()
    total_eleves = Eleve.objects.filter(actif=True).count()
    total_bulletins = Bulletin.objects.count()
    
    context = {
        'classes': classes,
        'annees_scolaires': annees_scolaires,
        'total_classes': total_classes,
        'total_eleves': total_eleves,
        'total_bulletins': total_bulletins,
        'annee_courante': annee_courante,
    }
    
    return render(request, 'creer_bulletins.html', context)

@login_required(login_url='connexion_admin')
def creer_bulletins_secondaire(request):
    """Vue pour la création de bulletins spécifiquement pour les classes secondaires"""
    
    # Initialiser l'année scolaire et les trimestres s'ils n'existent pas
    annee_courante = AnneeScolaire.objects.filter(active=True).first()
    if not annee_courante:
        annee_courante = AnneeScolaire.objects.create(
            libelle=f"{timezone.now().year}-{timezone.now().year + 1}",
            date_debut=timezone.now().date(),
            date_fin=timezone.now().date(),
            active=True
        )
    
    # Créer les trimestres s'ils n'existent pas
    for numero in [1, 2, 3]:
        Trimestre.objects.get_or_create(
            annee_scolaire=annee_courante,
            numero=numero,
            defaults={
                'date_debut': timezone.now().date(),
                'date_fin': timezone.now().date()
            }
        )
    
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'generer_secondaire':
            # Génération par classes secondaires sélectionnées
            classes_data = request.POST.get('classes')
            trimestre_num = request.POST.get('trimestre')
            annee_id = request.POST.get('annee')
            
            if not trimestre_num:
                messages.error(request, 'Veuillez sélectionner un trimestre.')
                return redirect('creer_bulletins_secondaire')
            
            try:
                classes_ids = json.loads(classes_data) if classes_data else []
            except json.JSONDecodeError:
                classes_ids = []
            
            if not classes_ids:
                messages.error(request, 'Veuillez sélectionner au moins une classe secondaire.')
                return redirect('creer_bulletins_secondaire')
            
            # Récupérer le trimestre
            try:
                trimestre_obj = Trimestre.objects.get(numero=trimestre_num)
            except Trimestre.DoesNotExist:
                trimestre_obj = Trimestre.objects.create(
                    annee_scolaire=annee_courante,
                    numero=trimestre_num,
                    date_debut=timezone.now().date(),
                    date_fin=timezone.now().date()
                )
            
            # Générer les bulletins pour les classes secondaires sélectionnées
            bulletins_crees = 0
            classes_traitees = []
            
            for classe_id in classes_ids:
                try:
                    classe = Classe.objects.get(id=classe_id)
                    # Vérifier que c'est bien une classe secondaire
                    if classe.niveau in ['6eme', '5eme', '4eme', '3eme', '2nde', '1ere', 'terminale']:
                        eleves = Eleve.objects.filter(classe=classe, actif=True)
                        
                        for eleve in eleves:
                            bulletin, created = Bulletin.objects.get_or_create(
                                eleve=eleve,
                                trimestre=trimestre_obj,
                                defaults={
                                    'classe': eleve.classe,
                                    'moyenne_generale': 0,
                                    'genere': True,
                                    'date_generation': timezone.now()
                                }
                            )
                            if created:
                                bulletins_crees += 1
                        
                        classes_traitees.append(classe.nom)
                    
                except Classe.DoesNotExist:
                    continue
            
            messages.success(request, f'{bulletins_crees} bulletins générés avec succès pour {len(classes_traitees)} classe(s) secondaire(s) !')
            return redirect('creer_bulletins_secondaire')
        
        elif action == 'generer_tous_secondaire':
            # Génération de tous les bulletins pour toutes les classes secondaires
            classes_secondaires = Classe.objects.filter(
                niveau__in=['6eme', '5eme', '4eme', '3eme', '2nde', '1ere', 'terminale']
            )
            bulletins_crees = 0
            
            for classe in classes_secondaires:
                eleves = Eleve.objects.filter(classe=classe, actif=True)
                
                for eleve in eleves:
                    for numero in [1, 2, 3]:
                        trimestre_obj = Trimestre.objects.get(
                            annee_scolaire=annee_courante,
                            numero=numero
                        )
                        bulletin, created = Bulletin.objects.get_or_create(
                            eleve=eleve,
                            trimestre=trimestre_obj,
                            defaults={
                                'classe': eleve.classe,
                                'moyenne_generale': 0,
                                'genere': True,
                                'date_generation': timezone.now()
                            }
                        )
                        if created:
                            bulletins_crees += 1
            
            messages.success(request, f'{bulletins_crees} bulletins générés avec succès pour toutes les classes secondaires !')
            return redirect('creer_bulletins_secondaire')
    
    # Récupérer les données spécifiques au secondaire
    classes_secondaires = Classe.objects.filter(
        niveau__in=['6eme', '5eme', '4eme', '3eme', '2nde', '1ere', 'terminale']
    )
    
    annees_scolaires = AnneeScolaire.objects.all()
    
    # Statistiques spécifiques au secondaire
    total_classes_secondaire = classes_secondaires.count()
    total_eleves_secondaire = Eleve.objects.filter(
        classe__niveau__in=['6eme', '5eme', '4eme', '3eme', '2nde', '1ere', 'terminale'],
        actif=True
    ).count()
    
    bulletins_secondaires = Bulletin.objects.filter(
        eleve__classe__niveau__in=['6eme', '5eme', '4eme', '3eme', '2nde', '1ere', 'terminale']
    )
    
    # Calcul de la moyenne générale pour le secondaire
    moyenne_secondaire = bulletins_secondaires.aggregate(
        avg=models.Avg('moyenne_generale')
    )['avg'] or 0
    
    context = {
        'classes_secondaires': classes_secondaires,
        'annees_scolaires': annees_scolaires,
        'total_classes_secondaire': total_classes_secondaire,
        'total_eleves_secondaire': total_eleves_secondaire,
        'bulletins_secondaires': bulletins_secondaires,
        'moyenne_secondaire': moyenne_secondaire,
        'annee_courante': annee_courante,
    }
    
    return render(request, 'creer_bulletins_secondaire.html', context)

@login_required(login_url='connexion_admin')
def imprimer_bulletin(request, bulletin_id):
    """Impression d'un bulletin"""
    bulletin = get_object_or_404(Bulletin, id=bulletin_id)
    context = {'bulletin': bulletin}
    return render(request, 'imprimer_bulletin.html', context)

@login_required(login_url='connexion_admin')
def modifier_bulletin(request, bulletin_id):
    """Modification d'un bulletin"""
    bulletin = get_object_or_404(Bulletin, id=bulletin_id)
    
    if request.method == 'POST':
        form = BulletinForm(request.POST, instance=bulletin)
        if form.is_valid():
            form.save()
            messages.success(request, 'Bulletin modifié avec succès!')
            return redirect('gerer_bulletins')
    else:
        form = BulletinForm(instance=bulletin)
    
    context = {'form': form, 'bulletin': bulletin}
    return render(request, 'modifier_bulletin.html', context)

@login_required(login_url='connexion_admin')
def gerer_conseils(request):
    """Vue pour la gestion des conseils de classe"""
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'ajouter':
            form = ConseilClasseForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Conseil de classe ajouté avec succès!')
                return redirect('gerer_conseils')
        elif action == 'modifier':
            conseil_id = request.POST.get('conseil_id')
            conseil = get_object_or_404(ConseilClasse, id=conseil_id)
            form = ConseilClasseForm(request.POST, instance=conseil)
            if form.is_valid():
                form.save()
                messages.success(request, 'Conseil de classe modifié avec succès!')
                return redirect('gerer_conseils')
        elif action == 'supprimer':
            conseil_id = request.POST.get('conseil_id')
            conseil = get_object_or_404(ConseilClasse, id=conseil_id)
            conseil.delete()
            messages.success(request, 'Conseil de classe supprimé avec succès!')
            return redirect('gerer_conseils')
    
    conseils = ConseilClasse.objects.all().order_by('-date_conseil')
    form = ConseilClasseForm()
    context = {
        'conseils': conseils,
        'form': form,
        'total_conseils': conseils.count(),
        'conseils_ce_mois': conseils.filter(date_conseil__month=timezone.now().month).count(),
        'conseils_ce_trimestre': conseils.filter(date_conseil__gte=timezone.now().replace(day=1, month=((timezone.now().month-1)//3)*3+1)).count()
    }
    return render(request, 'gerer_conseils.html', context)

@login_required(login_url='connexion_admin')
def gerer_examens(request):
    """Vue pour la gestion des examens et diplômes"""
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'ajouter':
            form = ExamenForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Examen ajouté avec succès!')
                return redirect('gerer_examens')
        elif action == 'modifier':
            examen_id = request.POST.get('examen_id')
            examen = get_object_or_404(Evaluation, id=examen_id)
            form = ExamenForm(request.POST, instance=examen)
            if form.is_valid():
                form.save()
                messages.success(request, 'Examen modifié avec succès!')
                return redirect('gerer_examens')
        elif action == 'supprimer':
            examen_id = request.POST.get('examen_id')
            examen = get_object_or_404(Evaluation, id=examen_id)
            examen.delete()
            messages.success(request, 'Examen supprimé avec succès!')
            return redirect('gerer_examens')
    
    examens = Evaluation.objects.all().order_by('-date_evaluation')
    form = ExamenForm()
    context = {
        'examens': examens,
        'form': form,
        'total_examens': examens.count(),
        'examens_ce_mois': examens.filter(date_evaluation__month=timezone.now().month).count(),
        'examens_ce_trimestre': examens.filter(date_evaluation__gte=timezone.now().replace(day=1, month=((timezone.now().month-1)//3)*3+1)).count()
    }
    return render(request, 'gerer_examens.html', context)

@login_required(login_url='connexion_admin')
def gerer_discipline(request):
    """Vue pour la gestion de la discipline et sanctions"""
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'ajouter':
            form = SanctionForm(request.POST)
            if form.is_valid():
                sanction = form.save(commit=False)
                sanction.prononcee_par = request.user.admin_profile if hasattr(request.user, 'admin_profile') else None
                sanction.save()
                messages.success(request, 'Sanction ajoutée avec succès!')
                return redirect('gerer_discipline')
        elif action == 'modifier':
            sanction_id = request.POST.get('sanction_id')
            sanction = get_object_or_404(Sanction, id=sanction_id)
            form = SanctionForm(request.POST, instance=sanction)
            if form.is_valid():
                form.save()
                messages.success(request, 'Sanction modifiée avec succès!')
                return redirect('gerer_discipline')
        elif action == 'supprimer':
            sanction_id = request.POST.get('sanction_id')
            sanction = get_object_or_404(Sanction, id=sanction_id)
            sanction.delete()
            messages.success(request, 'Sanction supprimée avec succès!')
            return redirect('gerer_discipline')
    
    sanctions = Sanction.objects.all().order_by('-date_sanction')
    form = SanctionForm()
    context = {
        'sanctions': sanctions,
        'form': form,
        'total_sanctions': sanctions.count(),
        'sanctions_ce_mois': sanctions.filter(date_sanction__month=timezone.now().month).count(),
        'sanctions_executees': sanctions.filter(executee=True).count(),
        'sanctions_non_executees': sanctions.filter(executee=False).count()
    }
    return render(request, 'gerer_discipline.html', context)

@login_required(login_url='connexion_admin')
def gerer_activites(request):
    """Vue pour la gestion des activités extra-scolaires"""
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'ajouter':
            form = ActiviteExtraScolaireForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Activité ajoutée avec succès!')
                return redirect('gerer_activites')
        elif action == 'modifier':
            activite_id = request.POST.get('activite_id')
            activite = get_object_or_404(ActiviteExtraScolaire, id=activite_id)
            form = ActiviteExtraScolaireForm(request.POST, instance=activite)
            if form.is_valid():
                form.save()
                messages.success(request, 'Activité modifiée avec succès!')
                return redirect('gerer_activites')
        elif action == 'supprimer':
            activite_id = request.POST.get('activite_id')
            activite = get_object_or_404(ActiviteExtraScolaire, id=activite_id)
            activite.delete()
            messages.success(request, 'Activité supprimée avec succès!')
            return redirect('gerer_activites')
    
    activites = ActiviteExtraScolaire.objects.all().order_by('-date_debut')
    form = ActiviteExtraScolaireForm()
    context = {
        'activites': activites,
        'form': form,
        'total_activites': activites.count(),
        'activites_actives': activites.filter(active=True).count(),
        'total_participants': sum(activite.nombre_inscrits for activite in activites)
    }
    return render(request, 'gerer_activites.html', context)

@login_required(login_url='connexion_admin')
def gerer_sorties(request):
    """Vue pour la gestion des sorties pédagogiques"""
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'ajouter':
            form = SortiePedagogiqueForm(request.POST)
            if form.is_valid():
                form.save()
                messages.success(request, 'Sortie ajoutée avec succès!')
                return redirect('gerer_sorties')
        elif action == 'modifier':
            sortie_id = request.POST.get('sortie_id')
            sortie = get_object_or_404(SortiePedagogique, id=sortie_id)
            form = SortiePedagogiqueForm(request.POST, instance=sortie)
            if form.is_valid():
                form.save()
                messages.success(request, 'Sortie modifiée avec succès!')
                return redirect('gerer_sorties')
        elif action == 'supprimer':
            sortie_id = request.POST.get('sortie_id')
            sortie = get_object_or_404(SortiePedagogique, id=sortie_id)
            sortie.delete()
            messages.success(request, 'Sortie supprimée avec succès!')
            return redirect('gerer_sorties')
        elif action == 'autoriser':
            sortie_id = request.POST.get('sortie_id')
            sortie = get_object_or_404(SortiePedagogique, id=sortie_id)
            sortie.autorisee = True
            sortie.autorisee_par = request.user.admin_profile if hasattr(request.user, 'admin_profile') else None
            sortie.date_autorisation = timezone.now()
            sortie.save()
            messages.success(request, 'Sortie autorisée avec succès!')
            return redirect('gerer_sorties')
    
    sorties = SortiePedagogique.objects.all().order_by('-date_depart')
    form = SortiePedagogiqueForm()
    context = {
        'sorties': sorties,
        'form': form,
        'total_sorties': sorties.count(),
        'sorties_autorisees': sorties.filter(autorisee=True).count(),
        'sorties_en_attente': sorties.filter(autorisee=False).count(),
        'total_eleves_inscrits': sum(sortie.eleves_inscrits.count() for sortie in sorties)
    }
    return render(request, 'gerer_sorties.html', context)

@login_required(login_url='connexion_admin')
def gerer_associations(request):
    """Vue pour la gestion des associations"""
    if request.method == 'POST':
        action = request.POST.get('action')
        if action == 'ajouter':
            form = AssociationForm(request.POST)
            if form.is_valid():
                association = form.save(commit=False)
                association.save()
                # Ajouter automatiquement le président comme membre
                association.membres.add(association.president)
                messages.success(request, 'Association créée avec succès!')
                return redirect('gerer_associations')
        elif action == 'modifier':
            association_id = request.POST.get('association_id')
            association = get_object_or_404(Association, id=association_id)
            form = AssociationForm(request.POST, instance=association)
            if form.is_valid():
                form.save()
                messages.success(request, 'Association modifiée avec succès!')
                return redirect('gerer_associations')
        elif action == 'supprimer':
            association_id = request.POST.get('association_id')
            association = get_object_or_404(Association, id=association_id)
            association.delete()
            messages.success(request, 'Association supprimée avec succès!')
            return redirect('gerer_associations')
    
    associations = Association.objects.all().order_by('nom')
    form = AssociationForm()
    context = {
        'associations': associations,
        'form': form,
        'total_associations': associations.count(),
        'associations_actives': associations.filter(active=True).count(),
        'total_membres': sum(association.nombre_membres for association in associations)
    }
    return render(request, 'gerer_associations.html', context)


# ===== VUES MANQUANTES POUR LES FONCTIONNALITÉS DU DASHBOARD =====

@login_required(login_url='connexion_admin')
def gerer_classes(request):
    """Gestion des classes d'élèves"""
    classes = Classe.objects.all()
    context = {
        'classes': classes,
        'total_classes': classes.count(),
        'classes_actives': classes.filter(active=True).count()
    }
    return render(request, 'gerer_classes.html', context)

@login_required(login_url='connexion_admin')
def gerer_absences(request):
    """Gestion des absences des élèves pour établissement secondaire"""
    from .models import Classe, Eleve, AnneeScolaire
    
    # Récupérer l'année scolaire active
    annee_active = AnneeScolaire.objects.filter(active=True).first()
    
    # Récupérer toutes les classes de l'établissement
    classes = Classe.objects.filter(annee_scolaire=annee_active).order_by('niveau', 'nom')
    
    # Récupérer toutes les absences
    absences = Absence.objects.select_related('eleve', 'eleve__classe', 'cours').order_by('-date_absence')
    
    # Calculer les statistiques
    total_absences = absences.count()
    absences_aujourd_hui = absences.filter(date_absence=timezone.now().date()).count()
    absences_justifiees = absences.filter(justifiee=True).count()
    
    # Calculer le taux d'absentisme
    total_eleves = Eleve.objects.filter(classe__annee_scolaire=annee_active).count()
    taux_absentisme = round((total_absences / max(total_eleves, 1)) * 100, 1) if total_eleves > 0 else 0
    
    context = {
        'absences': absences,
        'classes': classes,
        'annee_active': annee_active,
        'total_absences': total_absences,
        'absences_aujourd_hui': absences_aujourd_hui,
        'absences_justifiees': absences_justifiees,
        'taux_absentisme': taux_absentisme,
        'total_classes': classes.count(),
        'total_eleves': total_eleves
    }
    return render(request, 'gerer_absences.html', context)

@login_required(login_url='connexion_admin')
def gerer_carnet(request):
    """Gestion du carnet de notes"""
    carnets = CarnetNote.objects.all()
    context = {
        'carnets': carnets,
        'total_carnets': carnets.count(),
        'carnets_complets': carnets.filter(complet=True).count()
    }
    return render(request, 'gerer_carnet.html', context)

@login_required(login_url='connexion_admin')
def gerer_historique(request):
    """Gestion de l'historique scolaire"""
    historique = HistoriqueScolaire.objects.all().order_by('-date_modification')
    context = {
        'historique': historique,
        'total_modifications': historique.count(),
        'modifications_aujourd_hui': historique.filter(date_modification__date=timezone.now().date()).count()
    }
    return render(request, 'gerer_historique.html', context)

@login_required(login_url='connexion_admin')
def gerer_matieres(request):
    """Gestion des matières enseignées"""
    matieres = Matiere.objects.all()
    context = {
        'matieres': matieres,
        'total_matieres': matieres.count(),
        'matieres_actives': matieres.filter(active=True).count()
    }
    return render(request, 'gerer_matieres.html', context)


@login_required(login_url='connexion_admin')
def gerer_eleves(request):
    """Vue pour la gestion des élèves"""
    if request.method == 'POST':
        action = request.POST.get('action')
        
        if action == 'ajouter':
            form = EleveForm(request.POST, request.FILES)
            if form.is_valid():
                eleve = form.save(commit=False)
                eleve.actif = True
                eleve.save()
                messages.success(request, f'Élève {eleve.nom_complet} ajouté avec succès!')
                return redirect('gerer_eleves')
            else:
                messages.error(request, 'Erreur dans le formulaire. Veuillez vérifier les données.')
        
        elif action == 'modifier':
            eleve_id = request.POST.get('eleve_id')
            eleve = get_object_or_404(Eleve, id=eleve_id)
            form = EleveForm(request.POST, request.FILES, instance=eleve)
            if form.is_valid():
                form.save()
                messages.success(request, f'Élève {eleve.nom_complet} modifié avec succès!')
                return redirect('gerer_eleves')
            else:
                messages.error(request, 'Erreur dans le formulaire. Veuillez vérifier les données.')
        
        elif action == 'supprimer':
            eleve_id = request.POST.get('eleve_id')
            eleve = get_object_or_404(Eleve, id=eleve_id)
            eleve.delete()
            messages.success(request, f'Élève {eleve.nom_complet} supprimé avec succès!')
            return redirect('gerer_eleves')
        
        elif action == 'exporter':
            return exporter_eleves_excel()
    
    eleves = Eleve.objects.all().order_by('nom', 'prenom')
    classes = Classe.objects.all()
    filieres = Filiere.objects.all()
    
    # Filtrage par classe si spécifié
    classe_id = request.GET.get('classe')
    if classe_id:
        eleves = eleves.filter(classe_id=classe_id)
    
    # Recherche par nom
    search = request.GET.get('search')
    if search:
        eleves = eleves.filter(
            models.Q(nom__icontains=search) | 
            models.Q(prenom__icontains=search) |
            models.Q(matricule__icontains=search)
        )
    
    # Limiter à 5 élèves maximum
    eleves = eleves[:5]
    
    form = EleveForm()
    context = {
        'eleves': eleves,
        'classes': classes,
        'filieres': filieres,
        'form': form,
        'total_eleves': eleves.count(),
        'eleves_actifs': eleves.filter(actif=True).count(),
        'classe_selectionnee': classe_id,
        'search_term': search
    }
    return render(request, 'gerer_eleves.html', context)

@login_required(login_url='connexion_admin')
def exporter_eleves_excel(request):
    """Export des élèves vers Excel"""
    eleves = Eleve.objects.all().order_by('nom', 'prenom')
    
    # Créer un workbook Excel
    wb = Workbook()
    ws = wb.active
    ws.title = "Liste des Élèves"
    
    # En-têtes
    headers = ['Nom', 'Prénom', 'Email', 'Téléphone', 'Date de Naissance', 'Lieu de Naissance', 
               'Adresse', 'Classe', 'Filière', 'Téléphone Parent', 'Nom Parent', 'Statut']
    
    # Style pour les en-têtes
    header_font = Font(bold=True, color="FFFFFF")
    header_fill = PatternFill(start_color="366092", end_color="366092", fill_type="solid")
    header_alignment = Alignment(horizontal="center", vertical="center")
    
    # Ajouter les en-têtes
    for col, header in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col, value=header)
        cell.font = header_font
        cell.fill = header_fill
        cell.alignment = header_alignment
    
    # Ajouter les données
    for row, eleve in enumerate(eleves, 2):
        ws.cell(row=row, column=1, value=eleve.nom)
        ws.cell(row=row, column=2, value=eleve.prenom)
        ws.cell(row=row, column=3, value=eleve.email or '')
        ws.cell(row=row, column=4, value=eleve.telephone or '')
        ws.cell(row=row, column=5, value=eleve.date_naissance.strftime('%d/%m/%Y') if eleve.date_naissance else '')
        ws.cell(row=row, column=6, value=eleve.lieu_naissance or '')
        ws.cell(row=row, column=7, value=eleve.adresse or '')
        ws.cell(row=row, column=8, value=eleve.classe.nom if eleve.classe else '')
        ws.cell(row=row, column=9, value=eleve.filiere.nom if eleve.filiere else '')
        ws.cell(row=row, column=10, value=eleve.telephone_parent or '')
        ws.cell(row=row, column=11, value=eleve.nom_parent or '')
        ws.cell(row=row, column=12, value='Actif' if eleve.actif else 'Inactif')
    
    # Ajuster la largeur des colonnes
    for column in ws.columns:
        max_length = 0
        column_letter = column[0].column_letter
        for cell in column:
            try:
                if len(str(cell.value)) > max_length:
                    max_length = len(str(cell.value))
            except:
                pass
        adjusted_width = min(max_length + 2, 50)
        ws.column_dimensions[column_letter].width = adjusted_width
    
    # Créer la réponse HTTP
    response = HttpResponse(
        content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
    )
    response['Content-Disposition'] = f'attachment; filename="liste_eleves_{timezone.now().strftime("%Y%m%d_%H%M%S")}.xlsx"'
    
    # Sauvegarder le workbook
    wb.save(response)
    return response

@login_required(login_url='connexion_admin')
def gerer_conseils(request):
    """Gestion des conseils de classe"""
    conseils = ConseilClasse.objects.all().order_by('-date_conseil')
    context = {
        'conseils': conseils,
        'total_conseils': conseils.count(),
        'conseils_ce_mois': conseils.filter(date_conseil__month=timezone.now().month).count()
    }
    return render(request, 'gerer_conseils.html', context)

@login_required(login_url='connexion_admin')
def gerer_examens(request):
    """Gestion des examens"""
    examens = Examen.objects.all().order_by('-date_examen')
    context = {
        'examens': examens,
        'total_examens': examens.count(),
        'examens_a_venir': examens.filter(date_examen__gte=timezone.now().date()).count()
    }
    return render(request, 'gerer_examens.html', context)

@login_required(login_url='connexion_admin')
def gerer_discipline(request):
    """Gestion de la discipline scolaire"""
    sanctions = Sanction.objects.all().order_by('-date_sanction')
    context = {
        'sanctions': sanctions,
        'total_sanctions': sanctions.count(),
        'sanctions_ce_mois': sanctions.filter(date_sanction__month=timezone.now().month).count()
    }
    return render(request, 'gerer_discipline.html', context)

@login_required(login_url='connexion_admin')
def gerer_activites(request):
    """Gestion des activités scolaires"""
    activites = Activite.objects.all().order_by('-date_activite')
    context = {
        'activites': activites,
        'total_activites': activites.count(),
        'activites_actives': activites.filter(active=True).count()
    }
    return render(request, 'gerer_activites.html', context)

@login_required(login_url='connexion_admin')
def gerer_sorties(request):
    """Gestion des sorties scolaires"""
    sorties = Sortie.objects.all().order_by('-date_sortie')
    context = {
        'sorties': sorties,
        'total_sorties': sorties.count(),
        'sorties_a_venir': sorties.filter(date_sortie__gte=timezone.now().date()).count()
    }
    return render(request, 'gerer_sorties.html', context)

@login_required(login_url='connexion_admin')
def gerer_associations(request):
    """Gestion des associations scolaires"""
    associations = Association.objects.all()
    context = {
        'associations': associations,
        'total_associations': associations.count(),
        'associations_actives': associations.filter(active=True).count()
    }
    return render(request, 'gerer_associations.html', context)


# ===== VUES POUR SECRÉTAIRE GÉNÉRAL =====

@login_required(login_url='connexion_admin')
def gerer_documents_secretaire(request):
    """Gestion des documents pour le secrétaire général"""
    documents = Document.objects.all().order_by('-date_creation')
    
    # Filtrage et recherche
    search_query = request.GET.get('search', '')
    type_filter = request.GET.get('type', '')
    
    if search_query:
        documents = documents.filter(
            Q(titre__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(auteur__username__icontains=search_query)
        )
    
    if type_filter:
        documents = documents.filter(type_document=type_filter)
    
    # Pagination
    paginator = Paginator(documents, 10)
    page_number = request.GET.get('page')
    documents = paginator.get_page(page_number)
    
    # Statistiques
    total_documents = Document.objects.count()
    documents_administratifs = Document.objects.filter(type_document='administratif').count()
    documents_pedagogiques = Document.objects.filter(type_document='pedagogique').count()
    documents_financiers = Document.objects.filter(type_document='financier').count()
    
    context = {
        'documents': documents,
        'search_query': search_query,
        'type_filter': type_filter,
        'total_documents': total_documents,
        'documents_administratifs': documents_administratifs,
        'documents_pedagogiques': documents_pedagogiques,
        'documents_financiers': documents_financiers,
        'types_documents': Document.TYPES_CHOICES,
    }
    return render(request, 'secretaire/gerer_documents.html', context)


@login_required(login_url='connexion_admin')
def ajouter_document_secretaire(request):
    """Ajouter un nouveau document"""
    if request.method == 'POST':
        form = DocumentForm(request.POST, request.FILES)
        if form.is_valid():
            document = form.save(commit=False)
            document.auteur = request.user.utilisateur
            document.save()
            messages.success(request, 'Document ajouté avec succès!')
            return redirect('gerer_documents_secretaire')
    else:
        form = DocumentForm()
    
    context = {
        'form': form,
        'types_documents': Document.TYPES_CHOICES,
    }
    return render(request, 'secretaire/ajouter_document.html', context)


@login_required(login_url='connexion_admin')
def archiver_documents_secretaire(request):
    """Archiver des documents"""
    if request.method == 'POST':
        document_ids = request.POST.getlist('documents')
        if document_ids:
            # Pour l'instant, on peut juste supprimer ou marquer comme archivé
            # En attendant d'ajouter un champ statut au modèle Document
            messages.success(request, f'{len(document_ids)} document(s) sélectionné(s) pour archivage!')
        else:
            messages.warning(request, 'Aucun document sélectionné.')
        return redirect('archiver_documents_secretaire')
    
    # Tous les documents
    documents = Document.objects.all().order_by('-date_creation')
    
    context = {
        'documents': documents,
    }
    return render(request, 'secretaire/archiver_documents.html', context)


@login_required(login_url='connexion_admin')
def rechercher_documents_secretaire(request):
    """Recherche avancée de documents"""
    documents = Document.objects.all()
    
    # Paramètres de recherche
    search_query = request.GET.get('q', '')
    type_document = request.GET.get('type', '')
    date_debut = request.GET.get('date_debut', '')
    date_fin = request.GET.get('date_fin', '')
    auteur = request.GET.get('auteur', '')
    
    if search_query:
        documents = documents.filter(
            Q(titre__icontains=search_query) |
            Q(description__icontains=search_query) |
            Q(contenu__icontains=search_query)
        )
    
    if type_document:
        documents = documents.filter(type_document=type_document)
    
    if auteur:
        documents = documents.filter(auteur__icontains=auteur)
    
    if date_debut:
        documents = documents.filter(date_creation__gte=date_debut)
    
    if date_fin:
        documents = documents.filter(date_creation__lte=date_fin)
    
    # Pagination
    paginator = Paginator(documents, 15)
    page_number = request.GET.get('page')
    documents = paginator.get_page(page_number)
    
    context = {
        'documents': documents,
        'search_query': search_query,
        'type_document': type_document,
        'date_debut': date_debut,
        'date_fin': date_fin,
        'auteur': auteur,
        'types_documents': Document.TYPES_CHOICES,
    }
    return render(request, 'secretaire/rechercher_documents.html', context)


@login_required(login_url='connexion_admin')
def gerer_personnel_secretaire(request):
    """Gestion du personnel pour le secrétaire général"""
    # Récupérer tous les utilisateurs (professeurs, administrateurs, etc.)
    from django.contrib.auth.models import User
    users = User.objects.all().order_by('username')
    
    # Filtrage
    search_query = request.GET.get('search', '')
    role_filter = request.GET.get('role', '')
    
    if search_query:
        users = users.filter(
            Q(username__icontains=search_query) |
            Q(first_name__icontains=search_query) |
            Q(last_name__icontains=search_query) |
            Q(email__icontains=search_query)
        )
    
    # Pagination
    paginator = Paginator(users, 12)
    page_number = request.GET.get('page')
    users = paginator.get_page(page_number)
    
    # Statistiques
    total_users = User.objects.count()
    active_users = User.objects.filter(is_active=True).count()
    staff_users = User.objects.filter(is_staff=True).count()
    
    context = {
        'users': users,
        'search_query': search_query,
        'role_filter': role_filter,
        'total_users': total_users,
        'active_users': active_users,
        'staff_users': staff_users,
    }
    return render(request, 'secretaire/gerer_personnel.html', context)


@login_required(login_url='connexion_admin')
def ajouter_personnel_secretaire(request):
    """Ajouter un nouveau membre du personnel"""
    if request.method == 'POST':
        username = request.POST.get('username')
        email = request.POST.get('email')
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        password = request.POST.get('password')
        is_staff = request.POST.get('is_staff') == 'on'
        
        if User.objects.filter(username=username).exists():
            messages.error(request, 'Ce nom d\'utilisateur existe déjà.')
        elif User.objects.filter(email=email).exists():
            messages.error(request, 'Cette adresse email existe déjà.')
        else:
            user = User.objects.create_user(
                username=username,
                email=email,
                first_name=first_name,
                last_name=last_name,
                password=password,
                is_staff=is_staff
            )
            messages.success(request, f'Utilisateur {username} créé avec succès!')
            return redirect('gerer_personnel_secretaire')
    
    return render(request, 'secretaire/ajouter_personnel.html')


@login_required(login_url='connexion_admin')
def gerer_emplois_temps_secretaire(request):
    """Gestion des emplois du temps pour le secrétaire général"""
    emplois = EmploiDuTemps.objects.all().order_by('classe', 'jour', 'heure_debut')
    
    # Filtrage
    classe_filter = request.GET.get('classe', '')
    professeur_filter = request.GET.get('professeur', '')
    
    if classe_filter:
        emplois = emplois.filter(classe__nom__icontains=classe_filter)
    
    if professeur_filter:
        emplois = emplois.filter(professeur__nom__icontains=professeur_filter)
    
    # Pagination
    paginator = Paginator(emplois, 20)
    page_number = request.GET.get('page')
    emplois = paginator.get_page(page_number)
    
    # Statistiques
    total_emplois = EmploiDuTemps.objects.count()
    classes_actives = EmploiDuTemps.objects.values('classe').distinct().count()
    
    context = {
        'emplois': emplois,
        'classe_filter': classe_filter,
        'professeur_filter': professeur_filter,
        'total_emplois': total_emplois,
        'classes_actives': classes_actives,
    }
    return render(request, 'secretaire/gerer_emplois_temps.html', context)


@login_required(login_url='connexion_admin')
def gerer_conges_secretaire(request):
    """Gestion des congés du personnel"""
    # Simuler des données de congés (à adapter selon votre modèle)
    conges_data = [
        {'nom': 'Professeur A', 'type': 'Congé annuel', 'debut': '2024-08-15', 'fin': '2024-08-30', 'statut': 'Approuvé'},
        {'nom': 'Professeur B', 'type': 'Congé maladie', 'debut': '2024-09-01', 'fin': '2024-09-05', 'statut': 'En attente'},
        {'nom': 'Administrateur C', 'type': 'Congé personnel', 'debut': '2024-09-10', 'fin': '2024-09-12', 'statut': 'Approuvé'},
    ]
    
    context = {
        'conges': conges_data,
        'total_conges': len(conges_data),
        'conges_en_attente': len([c for c in conges_data if c['statut'] == 'En attente']),
        'conges_approuves': len([c for c in conges_data if c['statut'] == 'Approuvé']),
    }
    return render(request, 'secretaire/gerer_conges.html', context)


# ===== VUES POUR COMPTABLE =====

@login_required(login_url='connexion_admin')
def ajouter_budget(request):
    """Ajouter un nouveau budget"""
    if request.method == 'POST':
        form = BudgetForm(request.POST)
        if form.is_valid():
            budget = form.save()
            messages.success(request, f'Budget "{budget.libelle}" ajouté avec succès!')
            return redirect('gerer_budget')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = BudgetForm()
    
    context = {
        'form': form
    }
    return render(request, 'ajouter_budget.html', context)


@login_required(login_url='connexion_admin')
def ajouter_depense(request):
    """Ajouter une nouvelle dépense"""
    if request.method == 'POST':
        form = DepenseForm(request.POST, request.FILES)
        if form.is_valid():
            depense = form.save()
            messages.success(request, f'Dépense "{depense.libelle}" enregistrée avec succès!')
            return redirect('gerer_depenses')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = DepenseForm()
    
    context = {
        'form': form
    }
    return render(request, 'comptable/ajouter_depense.html', context)


def gerer_depenses(request):
    """Gestion des dépenses"""
    from django.db.models import Sum
    from datetime import datetime, timedelta
    
    # Récupérer toutes les dépenses
    depenses = Depense.objects.all().order_by('-date')
    
    # Calculer les statistiques
    total_depenses = Depense.objects.aggregate(total=Sum('montant'))['total'] or 0
    
    # Dépenses du mois en cours
    now = datetime.now()
    debut_mois = now.replace(day=1)
    depenses_mois = Depense.objects.filter(
        date__gte=debut_mois
    ).aggregate(total=Sum('montant'))['total'] or 0
    
    context = {
        'depenses': depenses,
        'total_depenses': total_depenses,
        'depenses_mois': depenses_mois,
    }
    return render(request, 'comptable/gerer_depenses.html', context)


@login_required(login_url='connexion_admin')
def gerer_recettes(request):
    """Gestion des recettes"""
    # Simuler des données de recettes (à adapter selon votre modèle)
    recettes_data = [
        {'description': 'Frais de scolarité - Septembre', 'montant': 2500000, 'date': '2024-09-01', 'type': 'Scolarité'},
        {'description': 'Subvention gouvernementale', 'montant': 5000000, 'date': '2024-09-15', 'type': 'Subvention'},
        {'description': 'Don de bienfaisance', 'montant': 1000000, 'date': '2024-09-20', 'type': 'Don'},
    ]
    
    # Statistiques
    total_recettes = sum(r['montant'] for r in recettes_data)
    nombre_recettes = len(recettes_data)
    
    context = {
        'recettes': recettes_data,
        'total_recettes': total_recettes,
        'nombre_recettes': nombre_recettes,
    }
    return render(request, 'comptable/gerer_recettes.html', context)


@login_required(login_url='connexion_admin')
def ajouter_recette(request):
    """Ajouter une nouvelle recette"""
    if request.method == 'POST':
        # Créer un budget de type recette
        from datetime import datetime
        from application.models import AnneeScolaire
        
        libelle = request.POST.get('libelle')
        montant = request.POST.get('montant')
        date = request.POST.get('date')
        source = request.POST.get('source')
        description = request.POST.get('description')
        confirmee = request.POST.get('confirmee') == 'on'
        
        if libelle and montant and date:
            # Récupérer l'année scolaire actuelle
            annee_scolaire = AnneeScolaire.objects.first()
            if not annee_scolaire:
                annee_scolaire = AnneeScolaire.objects.create(
                    libelle='2024-2025',
                    date_debut='2024-09-01',
                    date_fin='2025-06-30'
                )
            
            # Créer le budget de type recette
            budget = Budget.objects.create(
                libelle=libelle,
                type_budget='recette',
                montant=montant,
                date_prevue=date,
                annee_scolaire=annee_scolaire,
                description=description,
                realise=confirmee
            )
            
            messages.success(request, f'Recette "{libelle}" ajoutée avec succès!')
            return redirect('gerer_recettes')
        else:
            messages.error(request, 'Veuillez remplir tous les champs obligatoires.')
    
    return render(request, 'comptable/ajouter_recette.html')


@login_required(login_url='connexion_admin')
def calculer_benefices(request):
    """Calculer les bénéfices"""
    from django.db.models import Sum
    
    # Calculer les vraies statistiques
    total_recettes = Budget.objects.filter(
        type_budget='recette',
        realise=True
    ).aggregate(total=Sum('montant'))['total'] or 0
    
    total_depenses = Depense.objects.aggregate(total=Sum('montant'))['total'] or 0
    
    benefice = total_recettes - total_depenses
    marge_benefice = (benefice / total_recettes * 100) if total_recettes > 0 else 0
    
    # Top 5 dépenses
    top_depenses = Depense.objects.order_by('-montant')[:5]
    
    # Top 5 recettes
    top_recettes = Budget.objects.filter(
        type_budget='recette'
    ).order_by('-montant')[:5]
    
    context = {
        'total_recettes': total_recettes,
        'total_depenses': total_depenses,
        'benefice': benefice,
        'marge_benefice': marge_benefice,
        'top_depenses': top_depenses,
        'top_recettes': top_recettes,
    }
    return render(request, 'comptable/calculer_benefices.html', context)


@login_required(login_url='connexion_admin')
def gerer_fournisseurs(request):
    """Gestion des fournisseurs"""
    from application.models import Fournisseur
    from django.db.models import Count
    
    # Récupérer tous les fournisseurs
    fournisseurs = Fournisseur.objects.all().order_by('nom')
    
    # Statistiques
    total_fournisseurs = fournisseurs.count()
    fournisseurs_actifs = fournisseurs.filter(actif=True).count()
    fournisseurs_inactifs = fournisseurs.filter(actif=False).count()
    
    context = {
        'fournisseurs': fournisseurs,
        'total_fournisseurs': total_fournisseurs,
        'fournisseurs_actifs': fournisseurs_actifs,
        'fournisseurs_inactifs': fournisseurs_inactifs,
    }
    return render(request, 'comptable/gerer_fournisseurs.html', context)


@login_required(login_url='connexion_admin')
def ajouter_fournisseur(request):
    """Ajouter un nouveau fournisseur"""
    if request.method == 'POST':
        form = FournisseurForm(request.POST)
        if form.is_valid():
            fournisseur = form.save()
            messages.success(request, f'Fournisseur "{fournisseur.nom}" ajouté avec succès!')
            return redirect('gerer_fournisseurs')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = FournisseurForm()
    
    context = {
        'form': form
    }
    return render(request, 'comptable/ajouter_fournisseur.html', context)


@login_required(login_url='connexion_admin')
def factures_fournisseurs(request):
    """Gestion des factures fournisseurs"""
    from application.models import FactureFournisseur
    from django.db.models import Sum
    from datetime import date, timedelta
    
    # Récupérer toutes les factures
    factures = FactureFournisseur.objects.all().order_by('-date_facture')
    
    # Statistiques
    total_factures = factures.count()
    montant_total = factures.aggregate(total=Sum('montant'))['total'] or 0
    factures_payees = factures.filter(statut='payee').count()
    factures_en_attente = factures.filter(statut='en_attente').count()
    
    # Dates pour l'affichage
    today = date.today()
    today_plus_7 = today + timedelta(days=7)
    
    context = {
        'factures': factures,
        'total_factures': total_factures,
        'montant_total': montant_total,
        'factures_payees': factures_payees,
        'factures_en_attente': factures_en_attente,
        'today': today,
        'today_plus_7': today_plus_7,
    }
    return render(request, 'comptable/factures_fournisseurs.html', context)


@login_required(login_url='connexion_admin')
def ajouter_facture_fournisseur(request):
    """Ajouter une nouvelle facture fournisseur"""
    if request.method == 'POST':
        form = FactureFournisseurForm(request.POST, request.FILES)
        if form.is_valid():
            facture = form.save()
            messages.success(request, f'Facture "{facture.numero_facture}" ajoutée avec succès!')
            return redirect('factures_fournisseurs')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = FactureFournisseurForm()
    
    context = {
        'form': form
    }
    return render(request, 'comptable/ajouter_facture_fournisseur.html', context)


@login_required(login_url='connexion_admin')
def modifier_fournisseur(request, id):
    """Modifier un fournisseur"""
    fournisseur = get_object_or_404(Fournisseur, id=id)
    
    if request.method == 'POST':
        form = FournisseurForm(request.POST, instance=fournisseur)
        if form.is_valid():
            form.save()
            messages.success(request, f'Fournisseur "{fournisseur.nom}" modifié avec succès!')
            return redirect('gerer_fournisseurs')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = FournisseurForm(instance=fournisseur)
    
    context = {
        'form': form,
        'fournisseur': fournisseur
    }
    return render(request, 'comptable/modifier_fournisseur.html', context)


@login_required(login_url='connexion_admin')
def supprimer_fournisseur(request, id):
    """Supprimer un fournisseur"""
    fournisseur = get_object_or_404(Fournisseur, id=id)
    
    if request.method == 'POST':
        nom = fournisseur.nom
        fournisseur.delete()
        messages.success(request, f'Fournisseur "{nom}" supprimé avec succès!')
        return redirect('gerer_fournisseurs')
    
    context = {
        'fournisseur': fournisseur
    }
    return render(request, 'comptable/supprimer_fournisseur.html', context)


@login_required(login_url='connexion_admin')
def gerer_clients(request):
    """Gestion des clients (parents d'élèves)"""
    from django.db.models import Sum, Count
    
    # Récupérer tous les clients
    clients = Client.objects.all().order_by('nom', 'prenom')
    
    # Statistiques
    total_clients = clients.count()
    clients_actifs = clients.filter(statut='actif').count()
    clients_inactifs = clients.filter(statut='inactif').count()
    clients_suspendus = clients.filter(statut='suspendu').count()
    
    # Calculer le montant total des paiements
    montant_total_paiements = Paiement.objects.filter(statut='confirme').aggregate(total=Sum('montant'))['total'] or 0
    
    context = {
        'clients': clients,
        'total_clients': total_clients,
        'clients_actifs': clients_actifs,
        'clients_inactifs': clients_inactifs,
        'clients_suspendus': clients_suspendus,
        'montant_total_paiements': montant_total_paiements,
    }
    return render(request, 'comptable/gerer_clients.html', context)


@login_required(login_url='connexion_admin')
def ajouter_client(request):
    """Ajouter un nouveau client"""
    if request.method == 'POST':
        form = ClientForm(request.POST)
        if form.is_valid():
            client = form.save()
            messages.success(request, f'Client "{client.prenom} {client.nom}" ajouté avec succès!')
            return redirect('gerer_clients')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = ClientForm()
    
    context = {
        'form': form
    }
    return render(request, 'comptable/ajouter_client.html', context)


@login_required(login_url='connexion_admin')
def modifier_client(request, id):
    """Modifier un client"""
    client = get_object_or_404(Client, id=id)
    
    if request.method == 'POST':
        form = ClientForm(request.POST, instance=client)
        if form.is_valid():
            form.save()
            messages.success(request, f'Client "{client.prenom} {client.nom}" modifié avec succès!')
            return redirect('gerer_clients')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = ClientForm(instance=client)
    
    context = {
        'form': form,
        'client': client
    }
    return render(request, 'comptable/modifier_client.html', context)


@login_required(login_url='connexion_admin')
def supprimer_client(request, id):
    """Supprimer un client"""
    client = get_object_or_404(Client, id=id)
    
    if request.method == 'POST':
        nom = f"{client.prenom} {client.nom}"
        client.delete()
        messages.success(request, f'Client "{nom}" supprimé avec succès!')
        return redirect('gerer_clients')
    
    context = {
        'client': client
    }
    return render(request, 'comptable/supprimer_client.html', context)


@login_required(login_url='connexion_admin')
def gerer_paiements(request):
    """Gestion des paiements"""
    from django.db.models import Sum
    
    # Récupérer tous les paiements
    paiements = Paiement.objects.all().order_by('-date_paiement')
    
    # Statistiques
    total_paiements = paiements.count()
    montant_total = paiements.filter(statut='confirme').aggregate(total=Sum('montant'))['total'] or 0
    paiements_confirmes = paiements.filter(statut='confirme').count()
    paiements_en_attente = paiements.filter(statut='en_attente').count()
    
    context = {
        'paiements': paiements,
        'total_paiements': total_paiements,
        'montant_total': montant_total,
        'paiements_confirmes': paiements_confirmes,
        'paiements_en_attente': paiements_en_attente,
    }
    return render(request, 'comptable/gerer_paiements.html', context)


@login_required(login_url='connexion_admin')
def ajouter_paiement(request):
    """Ajouter un nouveau paiement"""
    if request.method == 'POST':
        form = PaiementForm(request.POST)
        if form.is_valid():
            paiement = form.save()
            messages.success(request, f'Paiement de {paiement.montant} FCFA enregistré avec succès!')
            return redirect('gerer_paiements')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = PaiementForm()
    
    context = {
        'form': form
    }
    return render(request, 'comptable/ajouter_paiement.html', context)


@login_required(login_url='connexion_admin')
def gerer_rapports(request):
    """Gestion des rapports financiers"""
    from django.db.models import Sum, Count
    from datetime import date, timedelta
    
    # Récupérer tous les rapports
    rapports = Rapport.objects.all().order_by('-date_creation')
    
    # Statistiques
    total_rapports = rapports.count()
    rapports_termines = rapports.filter(statut='termine').count()
    rapports_en_cours = rapports.filter(statut='en_cours').count()
    rapports_archives = rapports.filter(statut='archive').count()
    
    # Rapports récents (30 derniers jours)
    date_limite = date.today() - timedelta(days=30)
    rapports_recents = rapports.filter(date_creation__gte=date_limite).count()
    
    context = {
        'rapports': rapports,
        'total_rapports': total_rapports,
        'rapports_termines': rapports_termines,
        'rapports_en_cours': rapports_en_cours,
        'rapports_archives': rapports_archives,
        'rapports_recents': rapports_recents,
    }
    return render(request, 'comptable/gerer_rapports.html', context)


@login_required(login_url='connexion_admin')
def creer_rapport(request):
    """Créer un nouveau rapport"""
    if request.method == 'POST':
        form = RapportForm(request.POST, request.FILES)
        if form.is_valid():
            rapport = form.save()
            messages.success(request, f'Rapport "{rapport.nom}" créé avec succès!')
            return redirect('gerer_rapports')
        else:
            messages.error(request, 'Veuillez corriger les erreurs dans le formulaire.')
    else:
        form = RapportForm()
    
    context = {
        'form': form
    }
    return render(request, 'comptable/creer_rapport.html', context)


@login_required(login_url='connexion_admin')
def generer_rapport_financier(request):
    """Générer un rapport financier automatique"""
    from django.db.models import Sum, Count
    from datetime import date, timedelta
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill, Alignment
    from django.http import HttpResponse
    
    if request.method == 'POST':
        date_debut = request.POST.get('date_debut')
        date_fin = request.POST.get('date_fin')
        type_rapport = request.POST.get('type_rapport', 'mensuel')
        
        if date_debut and date_fin:
            # Calculer les statistiques financières
            total_recettes = Budget.objects.filter(
                type_budget='recette', 
                realise=True,
                date_prevue__range=[date_debut, date_fin]
            ).aggregate(total=Sum('montant'))['total'] or 0
            
            total_depenses = Depense.objects.filter(
                date__range=[date_debut, date_fin]
            ).aggregate(total=Sum('montant'))['total'] or 0
            
            total_paiements = Paiement.objects.filter(
                statut='confirme',
                date_paiement__range=[date_debut, date_fin]
            ).aggregate(total=Sum('montant'))['total'] or 0
            
            benefice = total_recettes - total_depenses
            
            # Créer un fichier Excel
            wb = Workbook()
            ws = wb.active
            ws.title = f"Rapport Financier {type_rapport.title()}"
            
            # En-têtes
            ws['A1'] = f"RAPPORT FINANCIER {type_rapport.upper()}"
            ws['A1'].font = Font(bold=True, size=16)
            ws['A2'] = f"Période: {date_debut} au {date_fin}"
            ws['A2'].font = Font(bold=True)
            
            # Données financières
            ws['A4'] = "RECETTES"
            ws['A4'].font = Font(bold=True)
            ws['B4'] = f"{total_recettes:,.0f} FCFA"
            
            ws['A5'] = "DÉPENSES"
            ws['A5'].font = Font(bold=True)
            ws['B5'] = f"{total_depenses:,.0f} FCFA"
            
            ws['A6'] = "PAIEMENTS CLIENTS"
            ws['A6'].font = Font(bold=True)
            ws['B6'] = f"{total_paiements:,.0f} FCFA"
            
            ws['A7'] = "BÉNÉFICE"
            ws['A7'].font = Font(bold=True)
            ws['B7'] = f"{benefice:,.0f} FCFA"
            
            # Ajuster la largeur des colonnes
            ws.column_dimensions['A'].width = 20
            ws.column_dimensions['B'].width = 15
            
            # Réponse HTTP avec le fichier Excel
            response = HttpResponse(
                content_type='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet'
            )
            response['Content-Disposition'] = f'attachment; filename="rapport_financier_{date_debut}_{date_fin}.xlsx"'
            
            wb.save(response)
            return response
    
    context = {}
    return render(request, 'comptable/generer_rapport_financier.html', context)


@login_required(login_url='connexion_admin')
def comptes_bancaires(request):
    """Gestion des comptes bancaires"""
    # Simuler des données de comptes bancaires
    comptes_data = [
        {'nom': 'Compte Principal', 'banque': 'CBAO', 'numero': '1234567890', 'solde': 15000000, 'devise': 'FCFA'},
        {'nom': 'Compte Épargne', 'banque': 'Ecobank', 'numero': '0987654321', 'solde': 5000000, 'devise': 'FCFA'},
    ]
    
    context = {
        'comptes': comptes_data,
        'total_comptes': len(comptes_data),
        'solde_total': sum(c['solde'] for c in comptes_data),
    }
    return render(request, 'comptable/comptes_bancaires.html', context)


@login_required(login_url='connexion_admin')
def virements(request):
    """Gestion des virements"""
    # Simuler des données de virements
    virements_data = [
        {'date': '2024-09-01', 'montant': 2000000, 'compte_source': 'Compte Principal', 'compte_destination': 'Compte Épargne', 'motif': 'Épargne mensuelle'},
        {'date': '2024-09-15', 'montant': 500000, 'compte_source': 'Compte Épargne', 'compte_destination': 'Compte Principal', 'motif': 'Frais urgents'},
    ]
    
    context = {
        'virements': virements_data,
        'total_virements': len(virements_data),
        'montant_total': sum(v['montant'] for v in virements_data),
    }
    return render(request, 'comptable/virements.html', context)


@login_required(login_url='connexion_admin')
def releves_bancaires(request):
    """Gestion des relevés bancaires"""
    # Simuler des données de relevés
    releves_data = [
        {'mois': 'Septembre 2024', 'compte': 'Compte Principal', 'solde_debut': 12000000, 'solde_fin': 15000000, 'statut': 'Validé'},
        {'mois': 'Août 2024', 'compte': 'Compte Épargne', 'solde_debut': 3000000, 'solde_fin': 5000000, 'statut': 'En attente'},
    ]
    
    context = {
        'releves': releves_data,
        'total_releves': len(releves_data),
    }
    return render(request, 'comptable/releves_bancaires.html', context)


@login_required(login_url='connexion_admin')
def gestion_caisse(request):
    """Gestion de caisse"""
    # Simuler des données de caisse
    caisse_data = {
        'solde_initial': 500000,
        'entrees_jour': 250000,
        'sorties_jour': 180000,
        'solde_final': 570000,
        'transactions': [
            {'heure': '09:00', 'type': 'Entrée', 'montant': 100000, 'motif': 'Paiement scolarité'},
            {'heure': '10:30', 'type': 'Sortie', 'montant': 50000, 'motif': 'Achat fournitures'},
            {'heure': '14:00', 'type': 'Entrée', 'montant': 150000, 'motif': 'Paiement scolarité'},
            {'heure': '16:00', 'type': 'Sortie', 'montant': 130000, 'motif': 'Maintenance'},
        ]
    }
    
    context = {
        'caisse': caisse_data,
    }
    return render(request, 'comptable/gestion_caisse.html', context)


# Vues pour les équipements spécialisés
@login_required(login_url='connexion_admin')
def gerer_materiel_informatique(request):
    """Vue pour la gestion du matériel informatique"""
    context = {
        'page_title': 'Gestion du Matériel Informatique',
        'equipements': [
            {'nom': 'Ordinateur Bureau', 'marque': 'Dell', 'modele': 'OptiPlex 7090', 'etat': 'Fonctionnel', 'localisation': 'Salle Informatique A'},
            {'nom': 'Projecteur', 'marque': 'Epson', 'modele': 'PowerLite 1781W', 'etat': 'Maintenance', 'localisation': 'Salle de Classe 101'},
            {'nom': 'Tableau Interactif', 'marque': 'Promethean', 'modele': 'ActivBoard 378', 'etat': 'Fonctionnel', 'localisation': 'Salle de Classe 205'},
            {'nom': 'Serveur', 'marque': 'HP', 'modele': 'ProLiant DL380', 'etat': 'Fonctionnel', 'localisation': 'Salle Serveurs'},
        ]
    }
    return render(request, 'equipements/gerer_materiel_informatique.html', context)


@login_required(login_url='connexion_admin')
def gerer_equipements_laboratoires(request):
    """Vue pour la gestion des équipements de laboratoires"""
    context = {
        'page_title': 'Gestion des Équipements de Laboratoires',
        'equipements': [
            {'nom': 'Microscope', 'marque': 'Olympus', 'modele': 'CX23', 'etat': 'Fonctionnel', 'localisation': 'Labo Biologie'},
            {'nom': 'Balance Analytique', 'marque': 'Sartorius', 'modele': 'Quintix 224-1S', 'etat': 'Fonctionnel', 'localisation': 'Labo Chimie'},
            {'nom': 'Pipette', 'marque': 'Gilson', 'modele': 'Pipetman L', 'etat': 'Maintenance', 'localisation': 'Labo Chimie'},
            {'nom': 'Centrifugeuse', 'marque': 'Eppendorf', 'modele': '5424', 'etat': 'Fonctionnel', 'localisation': 'Labo Biologie'},
        ]
    }
    return render(request, 'equipements/gerer_equipements_laboratoires.html', context)


@login_required(login_url='connexion_admin')
def gerer_equipements_sportifs(request):
    """Vue pour la gestion des équipements sportifs"""
    context = {
        'page_title': 'Gestion des Équipements Sportifs',
        'equipements': [
            {'nom': 'Ballon de Football', 'marque': 'Nike', 'modele': 'Strike', 'etat': 'Bon', 'localisation': 'Terrain Football'},
            {'nom': 'Raquette de Tennis', 'marque': 'Wilson', 'modele': 'Pro Staff', 'etat': 'Usé', 'localisation': 'Court Tennis'},
            {'nom': 'Haltères', 'marque': 'Decathlon', 'modele': 'Domyos', 'etat': 'Bon', 'localisation': 'Salle de Musculation'},
            {'nom': 'Tapis de Gymnastique', 'marque': 'Spirit', 'modele': 'Gym Mat', 'etat': 'Bon', 'localisation': 'Salle de Gymnastique'},
        ]
    }
    return render(request, 'equipements/gerer_equipements_sportifs.html', context)


@login_required(login_url='connexion_admin')
def gerer_equipements_securite(request):
    """Vue pour la gestion des équipements de sécurité"""
    context = {
        'page_title': 'Gestion des Équipements de Sécurité',
        'equipements': [
            {'nom': 'Caméra de Surveillance', 'marque': 'Hikvision', 'modele': 'DS-2CD2143G0-I', 'etat': 'Fonctionnel', 'localisation': 'Entrée Principale'},
            {'nom': 'Système d\'Alarme', 'marque': 'Paradox', 'modele': 'SPECTRA SP', 'etat': 'Fonctionnel', 'localisation': 'Bureau Principal'},
            {'nom': 'Extincteur', 'marque': 'Amerex', 'modele': 'B500', 'etat': 'Fonctionnel', 'localisation': 'Couloir Principal'},
            {'nom': 'Détecteur de Fumée', 'marque': 'Kidde', 'modele': 'PI2010', 'etat': 'Maintenance', 'localisation': 'Salle de Classe 101'},
        ]
    }
    return render(request, 'equipements/gerer_equipements_securite.html', context)


# Vues pour ajouter des équipements
@login_required(login_url='connexion_admin')
def ajouter_materiel_informatique(request):
    """Vue pour ajouter du matériel informatique"""
    if request.method == 'POST':
        form = MaterielInformatiqueForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_materiel_informatique')
    else:
        form = MaterielInformatiqueForm()
    
    context = {
        'form': form,
        'page_title': 'Ajouter du Matériel Informatique',
        'back_url': 'gerer_materiel_informatique'
    }
    return render(request, 'equipements/ajouter_equipement.html', context)


@login_required(login_url='connexion_admin')
def ajouter_equipement_laboratoire(request):
    """Vue pour ajouter un équipement de laboratoire"""
    if request.method == 'POST':
        form = EquipementLaboratoireForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_equipements_laboratoires')
    else:
        form = EquipementLaboratoireForm()
    
    context = {
        'form': form,
        'page_title': 'Ajouter un Équipement de Laboratoire',
        'back_url': 'gerer_equipements_laboratoires'
    }
    return render(request, 'equipements/ajouter_equipement.html', context)


@login_required(login_url='connexion_admin')
def ajouter_equipement_sportif(request):
    """Vue pour ajouter un équipement sportif"""
    if request.method == 'POST':
        form = EquipementSportifForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_equipements_sportifs')
    else:
        form = EquipementSportifForm()
    
    context = {
        'form': form,
        'page_title': 'Ajouter un Équipement Sportif',
        'back_url': 'gerer_equipements_sportifs'
    }
    return render(request, 'equipements/ajouter_equipement.html', context)


@login_required(login_url='connexion_admin')
def ajouter_equipement_securite(request):
    """Vue pour ajouter un équipement de sécurité"""
    if request.method == 'POST':
        form = EquipementSecuriteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_equipements_securite')
    else:
        form = EquipementSecuriteForm()
    
    context = {
        'form': form,
        'page_title': 'Ajouter un Équipement de Sécurité',
        'back_url': 'gerer_equipements_securite'
    }
    return render(request, 'equipements/ajouter_equipement.html', context)


# Vues pour les fournitures
@login_required(login_url='connexion_admin')
def gerer_fournitures(request):
    """Vue pour la gestion des fournitures"""
    context = {
        'page_title': 'Gestion des Fournitures',
        'fournitures': [
            {'nom': 'Papier A4', 'quantite': 500, 'unite': 'Rame', 'seuil': 50, 'localisation': 'Magasin Principal'},
            {'nom': 'Stylos Bic', 'quantite': 200, 'unite': 'Unité', 'seuil': 30, 'localisation': 'Bureau Secrétariat'},
            {'nom': 'Cahiers 200 pages', 'quantite': 150, 'unite': 'Unité', 'seuil': 25, 'localisation': 'Magasin Principal'},
            {'nom': 'Marqueurs', 'quantite': 80, 'unite': 'Unité', 'seuil': 15, 'localisation': 'Salle Professeurs'},
        ]
    }
    return render(request, 'gestion/gerer_fournitures.html', context)


@login_required(login_url='connexion_admin')
def ajouter_fourniture(request):
    """Vue pour ajouter une fourniture"""
    context = {
        'page_title': 'Ajouter une Fourniture',
        'back_url': 'gerer_fournitures'
    }
    return render(request, 'gestion/ajouter_fourniture.html', context)


@login_required(login_url='connexion_admin')
def inventaire_fournitures(request):
    """Vue pour l'inventaire des fournitures"""
    context = {
        'page_title': 'Inventaire des Fournitures',
        'back_url': 'gerer_fournitures'
    }
    return render(request, 'gestion/inventaire_fournitures.html', context)


# Vues pour l'immobilier
@login_required(login_url='connexion_admin')
def gerer_locaux(request):
    """Vue pour la gestion des locaux"""
    context = {
        'page_title': 'Gestion des Locaux',
        'locaux': [
            {'nom': 'Salle de Classe 101', 'type': 'Salle de cours', 'capacite': 30, 'etat': 'Fonctionnel', 'surface': '45m²'},
            {'nom': 'Laboratoire Chimie', 'type': 'Laboratoire', 'capacite': 20, 'etat': 'Fonctionnel', 'surface': '60m²'},
            {'nom': 'Salle Informatique A', 'type': 'Salle informatique', 'capacite': 25, 'etat': 'Maintenance', 'surface': '50m²'},
            {'nom': 'Bureau Principal', 'type': 'Bureau', 'capacite': 5, 'etat': 'Fonctionnel', 'surface': '25m²'},
        ]
    }
    return render(request, 'gestion/gerer_locaux.html', context)


@login_required(login_url='connexion_admin')
def inventaire_equipements(request):
    """Vue pour l'inventaire des équipements"""
    context = {
        'page_title': 'Inventaire des Équipements',
        'back_url': 'gerer_locaux'
    }
    return render(request, 'gestion/inventaire_equipements.html', context)


@login_required(login_url='connexion_admin')
def planifier_travaux(request):
    """Vue pour planifier les travaux"""
    context = {
        'page_title': 'Planification des Travaux',
        'back_url': 'gerer_locaux'
    }
    return render(request, 'gestion/planifier_travaux.html', context)


# Vues pour la sécurité
@login_required(login_url='connexion_admin')
def gerer_securite(request):
    """Vue pour la gestion de la sécurité"""
    context = {
        'page_title': 'Gestion de la Sécurité',
        'securite': [
            {'nom': 'Système d\'Alarme Principal', 'type': 'Alarme', 'etat': 'Fonctionnel', 'derniere_verification': '2024-01-15'},
            {'nom': 'Caméra Entrée', 'type': 'Surveillance', 'etat': 'Fonctionnel', 'derniere_verification': '2024-01-10'},
            {'nom': 'Extincteur Couloir A', 'type': 'Sécurité Incendie', 'etat': 'Maintenance', 'derniere_verification': '2024-01-05'},
            {'nom': 'Détecteur Fumée Labo', 'type': 'Détection', 'etat': 'Fonctionnel', 'derniere_verification': '2024-01-12'},
        ]
    }
    return render(request, 'gestion/gerer_securite.html', context)


@login_required(login_url='connexion_admin')
def controle_acces(request):
    """Vue pour le contrôle d'accès"""
    context = {
        'page_title': 'Contrôle d\'Accès',
        'back_url': 'gerer_securite'
    }
    return render(request, 'gestion/controle_acces.html', context)


@login_required(login_url='connexion_admin')
def gerer_hygiene(request):
    """Vue pour la gestion de l'hygiène"""
    context = {
        'page_title': 'Gestion de l\'Hygiène',
        'back_url': 'gerer_securite'
    }
    return render(request, 'gestion/gerer_hygiene.html', context)


# Vues pour les rapports techniques
@login_required(login_url='connexion_admin')
def rapports_maintenance(request):
    """Vue pour les rapports de maintenance"""
    context = {
        'page_title': 'Rapports de Maintenance',
        'back_url': 'dashboard_gestionnaire'
    }
    return render(request, 'gestion/rapports_maintenance.html', context)


@login_required(login_url='connexion_admin')
def rapports_fournitures(request):
    """Vue pour les rapports de fournitures"""
    context = {
        'page_title': 'Rapports de Fournitures',
        'back_url': 'dashboard_gestionnaire'
    }
    return render(request, 'gestion/rapports_fournitures.html', context)


@login_required(login_url='connexion_admin')
def exports_techniques(request):
    """Vue pour les exports techniques"""
    context = {
        'page_title': 'Exports Techniques',
        'back_url': 'dashboard_gestionnaire'
    }
    return render(request, 'gestion/exports_techniques.html', context)


# Vues pour ajouter des éléments
@login_required(login_url='connexion_admin')
def ajouter_fourniture_form(request):
    """Vue pour ajouter une fourniture"""
    if request.method == 'POST':
        form = FournitureForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_fournitures')
    else:
        form = FournitureForm()

    context = {
        'form': form,
        'page_title': 'Ajouter une Fourniture',
        'back_url': 'gerer_fournitures'
    }
    return render(request, 'gestion/ajouter_fourniture.html', context)


@login_required(login_url='connexion_admin')
def ajouter_local_form(request):
    """Vue pour ajouter un local"""
    if request.method == 'POST':
        form = LocalForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_locaux')
    else:
        form = LocalForm()

    context = {
        'form': form,
        'page_title': 'Ajouter un Local',
        'back_url': 'gerer_locaux'
    }
    return render(request, 'gestion/ajouter_local.html', context)


@login_required(login_url='connexion_admin')
def ajouter_travail_form(request):
    """Vue pour ajouter un travail"""
    if request.method == 'POST':
        form = TravailForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('planifier_travaux')
    else:
        form = TravailForm()

    context = {
        'form': form,
        'page_title': 'Ajouter un Travail',
        'back_url': 'planifier_travaux'
    }
    return render(request, 'gestion/ajouter_travail.html', context)


@login_required(login_url='connexion_admin')
def ajouter_systeme_securite_form(request):
    """Vue pour ajouter un système de sécurité"""
    if request.method == 'POST':
        form = SystemeSecuriteForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_securite')
    else:
        form = SystemeSecuriteForm()

    context = {
        'form': form,
        'page_title': 'Ajouter un Système de Sécurité',
        'back_url': 'gerer_securite'
    }
    return render(request, 'gestion/ajouter_systeme_securite.html', context)


@login_required(login_url='connexion_admin')
def ajouter_controle_acces_form(request):
    """Vue pour ajouter un contrôle d'accès"""
    if request.method == 'POST':
        form = ControleAccesForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('controle_acces')
    else:
        form = ControleAccesForm()

    context = {
        'form': form,
        'page_title': 'Ajouter un Contrôle d\'Accès',
        'back_url': 'controle_acces'
    }
    return render(request, 'gestion/ajouter_controle_acces.html', context)


@login_required(login_url='connexion_admin')
def ajouter_controle_hygiene_form(request):
    """Vue pour ajouter un contrôle d'hygiène"""
    if request.method == 'POST':
        form = ControleHygieneForm(request.POST)
        if form.is_valid():
            form.save()
            return redirect('gerer_hygiene')
    else:
        form = ControleHygieneForm()

    context = {
        'form': form,
        'page_title': 'Ajouter un Contrôle d\'Hygiène',
        'back_url': 'gerer_hygiene'
    }
    return render(request, 'gestion/ajouter_controle_hygiene.html', context)

@login_required(login_url='connexion_admin')
def choisir_type_equipement(request):
    """Vue pour choisir le type d'équipement à ajouter"""
    context = {
        'page_title': 'Choisir Type d\'Équipement'
    }
    return render(request, 'gestion/choisir_type_equipement.html', context)

