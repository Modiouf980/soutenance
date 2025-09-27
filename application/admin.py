from django.contrib import admin
from django.contrib.auth.admin import UserAdmin as BaseUserAdmin
from .models import (
    Admin, Eleve, Inscription, Classe, Filiere,
    Matiere, Evaluation, Note, Livre, CertificatDiplome,
    Cours, Maintenance, Empechement,
    Reclamation, Reglement, ReglementArticle
)

# -------------------------
# Admin personnalisé pour Admin
# -------------------------
from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Admin

from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
from .models import Admin

@admin.register(Admin)
class AdminUserAdmin(admin.ModelAdmin):
    list_display = ('username', 'email', 'poste', 'is_staff', 'is_superuser', 'is_active')
    list_filter = ('poste',)
    search_fields = ('user__username', 'user__email', 'poste')
    ordering = ('user__username',)
    
    def username(self, obj):
        return obj.username
    username.short_description = "Nom d'utilisateur"
    
    def email(self, obj):
        return obj.email
    email.short_description = "Email"
    
    def is_staff(self, obj):
        return obj.is_staff
    is_staff.short_description = "Staff"
    is_staff.boolean = True
    
    def is_superuser(self, obj):
        return obj.is_superuser
    is_superuser.short_description = "Super utilisateur"
    is_superuser.boolean = True
    
    def is_active(self, obj):
        return obj.is_active
    is_active.short_description = "Actif"
    is_active.boolean = True


# Admin Élève
# -------------------------
@admin.register(Eleve)
class EleveAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prenom', 'email', 'classe')
    search_fields = ('nom', 'prenom', 'email')
    ordering = ('nom',)

# -------------------------
# Admin Inscription
# -------------------------
@admin.register(Inscription)
class InscriptionAdmin(admin.ModelAdmin):
    list_display = ('nom', 'prenom', 'email', 'get_classe', 'date_inscription')
    list_filter = ('date_inscription',)  # on ne peut pas filtrer sur un champ inexistant
    search_fields = ('nom', 'prenom', 'email')
    ordering = ('date_inscription',)

    def get_classe(self, obj):
        return obj.classe.nom if obj.classe else "-"
    get_classe.short_description = "Classe"


# -------------------------
# Admin Classe et Filiere
# -------------------------
@admin.register(Classe)
class ClasseAdmin(admin.ModelAdmin):
    list_display = ('nom', 'niveau', 'filiere', 'effectif_max', 'active')
    search_fields = ('nom', 'niveau')
    ordering = ('niveau', 'nom')

@admin.register(Filiere)
class FiliereAdmin(admin.ModelAdmin):
    list_display = ('nom',)
    ordering = ('nom',)

# -------------------------
# Admin Matiere
# -------------------------
@admin.register(Matiere)
class MatiereAdmin(admin.ModelAdmin):
    list_display = ('nom', 'coefficient')
    ordering = ('nom',)

# -------------------------
# Admin Evaluation et Note
# -------------------------
@admin.register(Evaluation)
class EvaluationAdmin(admin.ModelAdmin):
    list_display = ('titre', 'classe', 'matiere', 'date_evaluation')
    ordering = ('-date_evaluation',)

@admin.register(Note)
class NoteAdmin(admin.ModelAdmin):
    list_display = ('eleve', 'matiere', 'note', 'bareme', 'coefficient', 'date_evaluation')
    ordering = ('-date_evaluation',)

# -------------------------
# Admin Cours
# -------------------------
@admin.register(Cours)
class CoursAdmin(admin.ModelAdmin):
    list_display = ('titre', 'classe', 'matiere', 'date_cours', 'heure_debut', 'statut')
    ordering = ('-date_cours',)

# -------------------------
# Admin Livre et Certificat
# -------------------------
@admin.register(Livre)
class LivreAdmin(admin.ModelAdmin):
    list_display = ('titre', 'auteur', 'isbn', 'annee_publication', 'nombre_exemplaires', 'exemplaires_disponibles')
    ordering = ('titre',)

@admin.register(CertificatDiplome)
class CertificatAdmin(admin.ModelAdmin):
    list_display = ('nom_eleve', 'classe', 'type_certificat', 'annee_scolaire', 'statut', 'date_creation')
    list_filter = ('statut', 'type_certificat', 'annee_scolaire')
    search_fields = ('nom_eleve', 'classe')
    ordering = ('-date_creation',)



# -------------------------
# Admin Maintenance
# -------------------------
@admin.register(Maintenance)
class MaintenanceAdmin(admin.ModelAdmin):
    list_display = ('titre', 'responsable', 'actif', 'date_debut', 'date_fin')
    ordering = ('-date_debut',)

# -------------------------
# Admin Empêchement
# -------------------------
@admin.register(Empechement)
class EmpechementAdmin(admin.ModelAdmin):
    list_display = ('utilisateur', 'date_debut', 'date_fin', 'actif')
    ordering = ('-date_debut',)

# -------------------------
# Admin Reclamation
# -------------------------
@admin.register(Reclamation)
class ReclamationAdmin(admin.ModelAdmin):
    list_display = ('titre', 'auteur', 'statut', 'date_creation')
    ordering = ('-date_creation',)

# -------------------------
# Admin Reglement et Articles
# -------------------------
@admin.register(Reglement)
class ReglementAdmin(admin.ModelAdmin):
    list_display = ('titre', 'date_creation')
    ordering = ('-date_creation',)

@admin.register(ReglementArticle)
class ReglementArticleAdmin(admin.ModelAdmin):
    list_display = ('reglement', 'ordre', 'titre')
    ordering = ('reglement', 'ordre')


