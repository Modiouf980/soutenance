"""
URL configuration for ecole project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from django.contrib import admin
from django.urls import path
from application.views import (
    admin_dashboard, home, gerer_emplois_temps, gerer_inscriptions, organiser_horaires, analyser_resultats, gerer_budget, produire_docs_archiver, planifier_reunions, rapports_financiers, recruter_enseignants, suivre_programme, gerer_evaluations, gerer_bibliotheque, gerer_certificats, programmer_cours, veiller_reglement, suivre_depenses, organiser_maintenance, inscription_admin, mot_de_passe_oublie, deconnexion_admin, deconnexion_eleve, deconnexion_unifiee, back_to_previous,
    inscription_comptable, connexion_comptable, inscription_eleve, connexion_eleve, gerer_classe, programmer_devoir, inserer_notes, signaler_empechement, cours_en_ligne, inserer_ressources, ajouter_docs_exercices, supprimer_cours, dashboard_comptable, dashboard_eleve, generate_qr_code, verify_qr_code, gerer_qr_codes, generate_qr_code_eleve, generate_all_qr_codes, reset_qr_code_eleve, selectionner_eleve, gerer_prof, ajouter_prof, prof_dashboard,
    exporter_bulletins_excel, imprimer_bulletin, modifier_bulletin, creer_bulletins, creer_bulletins_secondaire,
    gerer_documents_secretaire, ajouter_document_secretaire, archiver_documents_secretaire, rechercher_documents_secretaire,
    gerer_personnel_secretaire, ajouter_personnel_secretaire, gerer_emplois_temps_secretaire, gerer_conges_secretaire,
    ajouter_budget, ajouter_depense, gerer_depenses, gerer_recettes, ajouter_recette, calculer_benefices,
    gerer_fournisseurs, ajouter_fournisseur, modifier_fournisseur, supprimer_fournisseur, 
    factures_fournisseurs, ajouter_facture_fournisseur, gerer_clients, ajouter_client,
    modifier_client, supprimer_client, gerer_paiements, ajouter_paiement, gerer_rapports,
    creer_rapport, generer_rapport_financier, comptes_bancaires, virements, releves_bancaires, gestion_caisse
)
from application import views_absences
from application import views_ressources
from django.contrib.auth import views as auth_views
from . import views
from . import views_roles
from . import views_connexion
from . import views_dashboards
from . import views_admin_unifie
from . import views_redirection
from . import views_notifications
# Import supprimé car la vue n'existe plus
# from .views import rapports_financiers

# URLs pour la gestion des rôles administratifs
urlpatterns_roles = [
    path('gerer_proviseur/', views_roles.gerer_proviseur, name='gerer_proviseur'),
    path('gerer_censeur/', views_roles.gerer_censeur, name='gerer_censeur'),
    path('gerer_secretaire_general/', views_roles.gerer_secretaire_general, name='gerer_secretaire_general'),
    path('gerer_comptable/', views_roles.gerer_comptable, name='gerer_comptable'),
    path('gerer_gestionnaire/', views_roles.gerer_gestionnaire, name='gerer_gestionnaire'),
    path('gerer_bibliothecaire/', views_roles.gerer_bibliothecaire, name='gerer_bibliothecaire'),
]
urlpatterns = [
    path('', home, name='home'),
    path('inscription_admin/', inscription_admin, name='inscription_admin'),
    path('admin_unifie/', views_admin_unifie.admin_dashboard_unifie, name='admin_dashboard_unifie'),
    path('role_dashboard/', views_admin_unifie.role_specific_dashboard, name='role_specific_dashboard'),
    path('connexion_unifiee/', views_connexion.connexion_unifiee, name='connexion_unifiee'),
    path('connexion_unifiee_avec_role/', views_connexion.connexion_unifiee_avec_role, name='connexion_unifiee_avec_role'),
    path('mot_de_passe_oublie/', mot_de_passe_oublie, name='mot_de_passe_oublie'),
    path('deconnexion_admin/', deconnexion_admin, name='deconnexion_admin'),
    path('deconnexion_eleve/', deconnexion_eleve, name='deconnexion_eleve'),
    path('deconnexion_unifiee/', deconnexion_unifiee, name='deconnexion_unifiee'),
    
    # Dashboards pour les différents rôles
    path('dashboard_proviseur/', views_dashboards.dashboard_proviseur, name='dashboard_proviseur'),
    path('dashboard_censeur/', views_dashboards.dashboard_censeur, name='dashboard_censeur'),
    path('dashboard_secretaire/', views_dashboards.dashboard_secretaire, name='dashboard_secretaire'),
    path('dashboard_secretaire_general/', views_dashboards.dashboard_secretaire_general, name='dashboard_secretaire_general'),
    path('dashboard_comptable_new/', views_dashboards.dashboard_comptable_new, name='dashboard_comptable_new'),
    path('dashboard_comptable/', views_redirection.dashboard_comptable, name='dashboard_comptable'),
    path('dashboard_gestionnaire/', views_dashboards.dashboard_gestionnaire, name='dashboard_gestionnaire'),
    path('dashboard_bibliothecaire/', views_dashboards.dashboard_bibliothecaire, name='dashboard_bibliothecaire'),

    
    # URLs pour les notifications du proviseur
    path('notifications_proviseur/', views_redirection.notifications_proviseur, name='notifications_proviseur'),
    path('marquer_notification_lue/<int:notification_id>/', views_redirection.marquer_notification_lue, name='marquer_notification_lue'),
    path('marquer_toutes_notifications_lues/', views_redirection.marquer_toutes_notifications_lues, name='marquer_toutes_notifications_lues'),
    path('api_notifications_proviseur/', views_redirection.api_notifications_proviseur, name='api_notifications_proviseur'),
    

    path('back/', back_to_previous, name='back_to_previous'),
    path('gerer_emplois_temps/', gerer_emplois_temps, name='gerer_emplois_temps'),
    path('ajouter_emploi_temps/', views.ajouter_emploi, name='ajouter_emploi_temps'),
    path('modifier_emploi_temps/<int:id>/', views.modifier_emploi_temps, name='modifier_emploi_temps'),
    path('supprimer_emploi_temps/<int:id>/', views.supprimer_emploi_temps, name='supprimer_emploi_temps'),
    # URLs pour la gestion des inscriptions
    path('gerer_inscriptions/', views.gerer_inscriptions, name='gerer_inscriptions'),
    path('valider_inscription/<int:inscription_id>/', views.valider_inscription, name='valider_inscription'),
    path('rejeter_inscription/<int:inscription_id>/', views.rejeter_inscription, name='rejeter_inscription'),
    path('modifier_inscription/<int:inscription_id>/', views.modifier_inscription, name='modifier_inscription'),
    path('supprimer_inscription/<int:inscription_id>/', views.supprimer_inscription, name='supprimer_inscription'),
    path('exporter_inscriptions/', views.exporter_inscriptions, name='exporter_inscriptions'),
    path('statistiques_inscriptions/', views.statistiques_inscriptions, name='statistiques_inscriptions'),
    
    # API endpoints pour les inscriptions
    path('api/inscription/<int:inscription_id>/', views.api_inscription_detail, name='api_inscription_detail'),
    path('api/inscription/<int:inscription_id>/validate/', views.api_valider_inscription, name='api_valider_inscription'),
    path('api/inscription/<int:inscription_id>/delete/', views.api_supprimer_inscription, name='api_supprimer_inscription'),
    path('organiser_horaires/', organiser_horaires, name='organiser_horaires'),
    path('analyser_resultats/', analyser_resultats, name='analyser_resultats'),
    path('gerer_budget/', gerer_budget, name='gerer_budget'),
    path('ajouter_budget/', views.ajouter_budget, name='ajouter_budget'),
    path('modifier_budget/<int:id>/', views.modifier_budget, name='modifier_budget'),
    path('supprimer_budget/<int:id>/', views.supprimer_budget, name='supprimer_budget'),
    path('produire_docs_archiver/', produire_docs_archiver, name='produire_docs_archiver'),
    path('planifier_reunions/', planifier_reunions, name='planifier_reunions'),
    path('recruter_enseignants/', recruter_enseignants, name='recruter_enseignants'),
    path('suivre_programme/', suivre_programme, name='suivre_programme'),
    path('gerer_evaluations/', gerer_evaluations, name='gerer_evaluations'),
    path('ajouter_evaluation/', views.ajouter_evaluation, name='ajouter_evaluation'),
    path('modifier_evaluation/<int:id>/', views.modifier_evaluation, name='modifier_evaluation'),
    path('supprimer_evaluation/<int:id>/', views.supprimer_evaluation, name='supprimer_evaluation'),
    path('gerer_bibliotheque/', gerer_bibliotheque, name='gerer_bibliotheque'),
    path('gerer_livres/', views.gerer_livres, name='gerer_livres'),
    path('ajouter_livre/', views.ajouter_livre, name='ajouter_livre'),
    path('modifier_livre/<int:id>/', views.modifier_livre, name='modifier_livre'),
    path('supprimer_livre/<int:id>/', views.supprimer_livre, name='supprimer_livre'),
    path('gerer_certificats/', gerer_certificats, name='gerer_certificats'),
    path('ajouter_certificat/', views.ajouter_certificat, name='ajouter_certificat'),
    path('modifier_certificat/<int:id>/', views.modifier_certificat, name='modifier_certificat'),
    path('supprimer_certificat/<int:id>/', views.supprimer_certificat, name='supprimer_certificat'),
    path('programmer_cours/', programmer_cours, name='programmer_cours'),

        path('veiller_reglement/', veiller_reglement, name='veiller_reglement'),
    path('ajouter_reglement/', views.ajouter_reglement, name='ajouter_reglement'),
    path('modifier_reglement/<int:pk>/', views.modifier_reglement, name='modifier_reglement'),
    path('supprimer_reglement/<int:pk>/', views.supprimer_reglement, name='supprimer_reglement'),
    path('suivre_depenses/', suivre_depenses, name='suivre_depenses'),
        path('gerer_depenses/', views.gerer_depenses, name='gerer_depenses'),
    path('ajouter_depense/', views.ajouter_depense, name='ajouter_depense'),
    
    path('modifier_depense/<int:id>/', views.modifier_depense, name='modifier_depense'),
    path('supprimer_depense/<int:id>/', views.supprimer_depense, name='supprimer_depense'),
    path('organiser_maintenance/', organiser_maintenance, name='organiser_maintenance'),
    path('gerer_maintenances/', views.gerer_maintenances, name='gerer_maintenances'),
    path('ajouter_maintenance/', views.ajouter_maintenance, name='ajouter_maintenance'),
    path('modifier_maintenance/<int:id>/', views.modifier_maintenance, name='modifier_maintenance'),
    path('supprimer_maintenance/<int:id>/', views.supprimer_maintenance, name='supprimer_maintenance'),

    path('inscription_comptable/', inscription_comptable, name='inscription_comptable'),
    path('connexion_comptable/', connexion_comptable, name='connexion_comptable'),
    path('inscription_eleve/', inscription_eleve, name='inscription_eleve'),
    
    # URLs pour l'authentification à double facteur des élèves
    path('connexion_eleve/', connexion_eleve, name='connexion_eleve'),
    path('generate_qr_code/', generate_qr_code, name='generate_qr_code'),
    path('verify_qr_code/', verify_qr_code, name='verify_qr_code'),
    
    # URLs pour la gestion des QR codes
    path('gerer_qr_codes/', gerer_qr_codes, name='gerer_qr_codes'),
    path('generate_qr_code_eleve/<int:eleve_id>/', generate_qr_code_eleve, name='generate_qr_code_eleve'),
    path('generate_all_qr_codes/', generate_all_qr_codes, name='generate_all_qr_codes'),
    path('reset_qr_code_eleve/<int:eleve_id>/', reset_qr_code_eleve, name='reset_qr_code_eleve'),
    path('selectionner_eleve/', selectionner_eleve, name='selectionner_eleve'),
    

    path('gerer_classe/', gerer_classe, name='gerer_classe'),
    path('ajouter_classe/', views.ajouter_classe, name='ajouter_classe'),
    path('modifier_classe/<int:id>/', views.modifier_classe, name='modifier_classe'),
    path('supprimer_classe/<int:id>/', views.supprimer_classe, name='supprimer_classe'),
    path('programmer_devoir/', programmer_devoir, name='programmer_devoir'),
    path('inserer_notes/', inserer_notes, name='inserer_notes'),
    path('signaler_empechement/', signaler_empechement, name='signaler_empechement'),
    path('cours_en_ligne/', cours_en_ligne, name='cours_en_ligne'),
    path('inserer_ressources/', inserer_ressources, name='inserer_ressources'),
    path('ajouter_docs_exercices/', ajouter_docs_exercices, name='ajouter_docs_exercices'),
    path('supprimer_cours/', supprimer_cours, name='supprimer_cours'),
    path('gerer_cours/', views.gerer_cours, name='gerer_cours'),
    path('ajouter_cours/', views.ajouter_cours, name='ajouter_cours'),
    path('modifier_cours/<int:id>/', views.modifier_cours, name='modifier_cours'),
    path('supprimer_cours/<int:id>/', views.supprimer_cours, name='supprimer_cours'),
    path('gerer_reunions/', views.gerer_reunions, name='gerer_reunions'),
    path('ajouter_reunion/', views.ajouter_reunion, name='ajouter_reunion'),
    path('modifier_reunion/<int:id>/', views.modifier_reunion, name='modifier_reunion'),
    path('supprimer_reunion/<int:id>/', views.supprimer_reunion, name='supprimer_reunion'),
    path('gerer_candidatures/', views.gerer_candidatures, name='gerer_candidatures'),
    path('ajouter_candidature/', views.ajouter_candidature, name='ajouter_candidature'),
    path('modifier_candidature/<int:id>/', views.modifier_candidature, name='modifier_candidature'),
    path('supprimer_candidature/<int:id>/', views.supprimer_candidature, name='supprimer_candidature'),
    path('gerer_programmes/', views.gerer_programmes, name='gerer_programmes'),
    path('ajouter_programme/', views.ajouter_programme, name='ajouter_programme'),
    path('modifier_programme/<int:id>/', views.modifier_programme, name='modifier_programme'),
    path('supprimer_programme/<int:id>/', views.supprimer_programme, name='supprimer_programme'),
    path('gerer_reglements/', views.gerer_reglements, name='gerer_reglements'),
    
    
    

    path('reset_password/', auth_views.PasswordResetView.as_view(template_name='reset_password.html'), name='reset_password'),
    path('reset_password_sent/', auth_views.PasswordResetDoneView.as_view(template_name='reset_password_sent.html'), name='password_reset_done'),
    path('reset/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='reset_password_confirm.html'), name='password_reset_confirm'),
    path('reset_password_complete/', auth_views.PasswordResetCompleteView.as_view(template_name='reset_password_complete.html'), name='password_reset_complete'),

    
    

    path('dashboard_admin/', admin_dashboard, name='admin_dashboard'), 
    path('dashboard_eleve/', views.dashboard_eleve, name='dashboard_eleve'),

    path('gerer_devoirs/', views.gerer_devoirs, name='gerer_devoirs'),
    path('ajouter_devoir/', views.ajouter_devoir, name='ajouter_devoir'),
    path('modifier_devoir/<int:id>/', views.modifier_devoir, name='modifier_devoir'),
    path('supprimer_devoir/<int:id>/', views.supprimer_devoir, name='supprimer_devoir'),
    
    path('gerer_notes/', views.gerer_notes, name='gerer_notes'),
    path('ajouter_note/', views.ajouter_note, name='ajouter_note'),
    path('modifier_note/<int:id>/', views.modifier_note, name='modifier_note'),
    path('supprimer_note/<int:id>/', views.supprimer_note, name='supprimer_note'),
    path('modifier_infos_eleve/', views.modifier_infos_eleve, name='modifier_infos_eleve'),
    path('modifier_reclamation/<int:id>/', views.modifier_reclamation, name='modifier_reclamation'),
    path('supprimer_reclamation/<int:id>/', views.supprimer_reclamation, name='supprimer_reclamation'),

    # Ressources
    path('gerer_ressources/', views.gerer_ressources, name='gerer_ressources'),
    path('ajouter_ressource/', views.ajouter_ressource, name='ajouter_ressource'),
    path('modifier_ressource/<int:id>/', views.modifier_ressource, name='modifier_ressource'),
    path('supprimer_ressource/<int:id>/', views.supprimer_ressource, name='supprimer_ressource'),
    # Empechements
    path('gerer_empechements/', views.gerer_empechements, name='gerer_empechements'),
    path('ajouter_empechement/', views.ajouter_empechement, name='ajouter_empechement'),
    path('modifier_empechement/<int:id>/', views.modifier_empechement, name='modifier_empechement'),
    path('supprimer_empechement/<int:id>/', views.supprimer_empechement, name='supprimer_empechement'),
    # Dashboard élève
    path('dashboard_eleve/', views.dashboard_eleve, name='dashboard_eleve'),
    path('liste_cours/', views.liste_cours, name='liste_cours'),
    path('telecharger_cours/<int:id>/', views.telecharger_cours, name='telecharger_cours'),
    path('liste_notes/', views.liste_notes, name='liste_notes'),
    path('telecharger_note/<int:id>/', views.telecharger_note, name='telecharger_note'),
    path('faire_reclamation/', views.faire_reclamation, name='faire_reclamation'),
    path('infos_eleve/', views.infos_eleve, name='infos_eleve'),

    # URLs supprimées car les vues correspondantes n'existent plus
    # path('proposer_ajustements/', views.proposer_ajustements, name='proposer_ajustements'),
    # path('calculer_salaires/', views.calculer_salaires, name='calculer_salaires'),
    path('rapports_financiers/', views.rapports_financiers, name='rapports_financiers'),
    # path('planification_financiere/', views.planification_financiere, name='planification_financiere'),
    path('gerer_filieres/', views.gerer_filieres, name='gerer_filieres'),
    path('ajouter_filiere/', views.ajouter_filiere, name='ajouter_filiere'),
    path('modifier_filiere/<int:id>/', views.modifier_filiere, name='modifier_filiere'),
    path('supprimer_filiere/<int:id>/', views.supprimer_filiere, name='supprimer_filiere'),
    path('gerer-documents/', views.gerer_documents, name='gerer_documents'),
    path('ajouter-document/', views.ajouter_document, name='ajouter_document'),
    # ... autres urls ...
    path('ajouter-candidature/', views.ajouter_candidature_recrutement, name='ajouter_candidature_recrutement'),
    # URLs supprimées car les vues correspondantes n'existent plus
    # path('proposer_ajustements/', views.proposer_ajustements, name='proposer_ajustements'),
    # path('calculer_salaires/', views.calculer_salaires, name='calculer_salaires'),
    # path('liste_salaires/', views.liste_salaires, name='liste_salaires'),

    # path('mot_de_passe_oublie/', mot_de_passe_oublie, name='mot_de_passe_oublie'),
    # path('planification_financiere/', views.planification_financiere, name='planification_financiere'),
    path("ajouter-candidature/", views.ajouter_candidature, name="ajouter_candidature"),
    path("liste-candidatures/", views.liste_candidatures, name="liste_candidatures"),
    path('inscrire-eleve/', views.inscrire_eleve, name='inscrire_eleve'),
    
    # URLs pour les nouvelles fonctionnalités ajoutées au menu
    path('gerer_classes/', views.gerer_classes, name='gerer_classes'),
    path('gerer_eleves/', views.gerer_eleves, name='gerer_eleves'),
    path('exporter_eleves/', views.exporter_eleves_excel, name='exporter_eleves'),
    path('gerer_absences/', views.gerer_absences, name='gerer_absences'),
    path('gerer_carnet/', views.gerer_carnet, name='gerer_carnet'),
    path('gerer_historique/', views.gerer_historique, name='gerer_historique'),
    path('gerer_matieres/', views.gerer_matieres, name='gerer_matieres'),
    path('gerer_bulletins/', views.gerer_bulletins, name='gerer_bulletins'),
    path('creer_bulletins/', views.creer_bulletins, name='creer_bulletins'),
    path('creer_bulletins_secondaire/', views.creer_bulletins_secondaire, name='creer_bulletins_secondaire'),
    path('exporter_bulletins/', views.exporter_bulletins_excel, name='exporter_bulletins'),
    path('imprimer_bulletin/<int:bulletin_id>/', views.imprimer_bulletin, name='imprimer_bulletin'),
    path('modifier_bulletin/<int:bulletin_id>/', views.modifier_bulletin, name='modifier_bulletin'),
    path('gerer_conseils/', views.gerer_conseils, name='gerer_conseils'),
    path('gerer_examens/', views.gerer_examens, name='gerer_examens'),
    path('gerer_discipline/', views.gerer_discipline, name='gerer_discipline'),
    path('gerer_activites/', views.gerer_activites, name='gerer_activites'),
    path('gerer_sorties/', views.gerer_sorties, name='gerer_sorties'),
    path('gerer_associations/', views.gerer_associations, name='gerer_associations'),
    
    # URLs manquantes pour le dashboard admin
    path('gerer_emplois_temps/', views.gerer_emplois_temps, name='gerer_emplois_temps'),
    path('ajouter_emploi_temps/', views.ajouter_emploi, name='ajouter_emploi_temps'),
    path('ajouter_cours/', views.ajouter_cours, name='ajouter_cours'),
    path('gerer_cours/', views.gerer_cours, name='gerer_cours'),
    path('gerer_programmes/', views.gerer_programmes, name='gerer_programmes'),
    path('ajouter_programme/', views.ajouter_programme, name='ajouter_programme'),
    path('ajouter_maintenance/', views.ajouter_maintenance, name='ajouter_maintenance'),
    path('ajouter_reunion/', views.ajouter_reunion, name='ajouter_reunion'),
    path('ajouter_candidature/', views.ajouter_candidature, name='ajouter_candidature'),
    
    # URLs pour les équipements spécialisés
    path('gerer_materiel_informatique/', views.gerer_materiel_informatique, name='gerer_materiel_informatique'),
    path('gerer_equipements_laboratoires/', views.gerer_equipements_laboratoires, name='gerer_equipements_laboratoires'),
    path('gerer_equipements_sportifs/', views.gerer_equipements_sportifs, name='gerer_equipements_sportifs'),
    path('gerer_equipements_securite/', views.gerer_equipements_securite, name='gerer_equipements_securite'),
    
    # URLs pour ajouter des équipements
    path('ajouter_materiel_informatique/', views.ajouter_materiel_informatique, name='ajouter_materiel_informatique'),
    path('ajouter_equipement_laboratoire/', views.ajouter_equipement_laboratoire, name='ajouter_equipement_laboratoire'),
    path('ajouter_equipement_sportif/', views.ajouter_equipement_sportif, name='ajouter_equipement_sportif'),
    path('ajouter_equipement_securite/', views.ajouter_equipement_securite, name='ajouter_equipement_securite'),
    
    # URLs pour les fournitures
    path('gerer_fournitures/', views.gerer_fournitures, name='gerer_fournitures'),
    path('ajouter_fourniture/', views.ajouter_fourniture, name='ajouter_fourniture'),
    path('inventaire_fournitures/', views.inventaire_fournitures, name='inventaire_fournitures'),
    
    # URLs pour l'immobilier
    path('gerer_locaux/', views.gerer_locaux, name='gerer_locaux'),
    path('inventaire_equipements/', views.inventaire_equipements, name='inventaire_equipements'),
    path('planifier_travaux/', views.planifier_travaux, name='planifier_travaux'),
    
    # URLs pour la sécurité
    path('gerer_securite/', views.gerer_securite, name='gerer_securite'),
    path('controle_acces/', views.controle_acces, name='controle_acces'),
    path('gerer_hygiene/', views.gerer_hygiene, name='gerer_hygiene'),
    
    # URLs pour les rapports techniques
    path('rapports_maintenance/', views.rapports_maintenance, name='rapports_maintenance'),
    path('rapports_fournitures/', views.rapports_fournitures, name='rapports_fournitures'),
    path('exports_techniques/', views.exports_techniques, name='exports_techniques'),
    
    # URLs pour ajouter des éléments
    path('ajouter_fourniture_form/', views.ajouter_fourniture_form, name='ajouter_fourniture_form'),
    path('ajouter_local_form/', views.ajouter_local_form, name='ajouter_local_form'),
    path('ajouter_travail_form/', views.ajouter_travail_form, name='ajouter_travail_form'),
    path('ajouter_systeme_securite_form/', views.ajouter_systeme_securite_form, name='ajouter_systeme_securite_form'),
    path('ajouter_controle_acces_form/', views.ajouter_controle_acces_form, name='ajouter_controle_acces_form'),
    path('ajouter_controle_hygiene_form/', views.ajouter_controle_hygiene_form, name='ajouter_controle_hygiene_form'),
    path('choisir_type_equipement/', views.choisir_type_equipement, name='choisir_type_equipement'),
    
    path('ajouter_filiere/', views.ajouter_filiere, name='ajouter_filiere'),
    path('ajouter_ressource/', views.ajouter_ressource, name='ajouter_ressource'),
    path('ajouter_empechement/', views.ajouter_empechement, name='ajouter_empechement'),
    path('ajouter_docs_exercices/', views.ajouter_docs_exercices, name='ajouter_docs_exercices'),
    path('inserer_ressources/', views.inserer_ressources, name='inserer_ressources'),
    path('cours_en_ligne/', views.cours_en_ligne, name='cours_en_ligne'),
    path('faire_reclamation/', views.faire_reclamation, name='faire_reclamation'),
    path('selectionner_eleve/', views.selectionner_eleve, name='selectionner_eleve'),
    path('gerer_qr_codes/', views.gerer_qr_codes, name='gerer_qr_codes'),
    path('generate_all_qr_codes/', views.generate_all_qr_codes, name='generate_all_qr_codes'),
    path('inscription_admin/', views.inscription_admin, name='inscription_admin'),

    path('inscription_comptable/', views.inscription_comptable, name='inscription_comptable'),
    path('inscription_eleve/', views.inscription_eleve, name='inscription_eleve'),
    # path('reset_password/', views.reset_password, name='reset_password'),  # Vue non implémentée
    path('home/', views.home, name='home'),
    path('back_to_previous/', views.back_to_previous, name='back_to_previous'),
    path('dashboard_eleve/', views.dashboard_eleve, name='dashboard_eleve'),

    path('exporter_inscriptions/', views.exporter_inscriptions, name='exporter_inscriptions'),
    path('liste_candidatures/', views.liste_candidatures, name='liste_candidatures'),
    # URL supprimée car la vue correspondante n'existe plus
    # path('liste_salaires/', views.liste_salaires, name='liste_salaires'),
    path('liste_notes/', views.liste_notes, name='liste_notes'),
    
    # URLs pour la gestion des rôles administratifs
    path('gerer_roles_admin/', views_roles.gerer_roles_admin, name='gerer_roles_admin'),
    path('ajouter_utilisateur_role/', views_roles.ajouter_utilisateur_role, name='ajouter_utilisateur_role'),
    path('modifier_utilisateur_role/<int:user_id>/<str:role_type>/', views_roles.modifier_utilisateur_role, name='modifier_utilisateur_role'),
    path('supprimer_utilisateur_role/<int:user_id>/<str:role_type>/', views_roles.supprimer_utilisateur_role, name='supprimer_utilisateur_role'),
    
    # Dashboards spécifiques par rôle
    path('dashboard_proviseur/', views_roles.dashboard_proviseur, name='dashboard_proviseur'),
    path('dashboard_censeur/', views_roles.dashboard_censeur, name='dashboard_censeur'),
    path('dashboard_secretaire/', views_roles.dashboard_secretaire, name='dashboard_secretaire'),
    path('dashboard_secretaire_general/', views_roles.dashboard_secretaire_general, name='dashboard_secretaire_general'),
    
    # URLs pour la gestion des rôles administratifs
    path('gerer_proviseur/', views_roles.gerer_proviseur, name='gerer_proviseur'),
    path('gerer_censeur/', views_roles.gerer_censeur, name='gerer_censeur'),
    path('gerer_secretaire_general/', views_roles.gerer_secretaire_general, name='gerer_secretaire_general'),
    path('gerer_comptable/', views_roles.gerer_comptable, name='gerer_comptable'),
    path('gerer_gestionnaire/', views_roles.gerer_gestionnaire, name='gerer_gestionnaire'),
    path('gerer_bibliothecaire/', views_roles.gerer_bibliothecaire, name='gerer_bibliothecaire'),
    path('gerer_prof/', views.gerer_prof, name='gerer_prof'),
    path('ajouter_prof/', views.ajouter_prof, name='ajouter_prof'),
    path('prof_dashboard/', views.prof_dashboard, name='prof_dashboard'),
    path('ajouter_classe/', views.ajouter_classe, name='ajouter_classe'),
    path('gerer_classe/', views.gerer_classe, name='gerer_classe'),
    path('programmer_devoir/', views.programmer_devoir, name='programmer_devoir'),
    path('liste_devoirs/', views.liste_devoirs, name='liste_devoirs'),
    path('inserer_notes/', views.inserer_notes, name='inserer_notes'),
    path('telecharger_notes_csv/', views.telecharger_notes_csv, name='telecharger_notes_csv'),
    path('telecharger_notes_excel/', views.telecharger_notes_excel, name='telecharger_notes_excel'),
    path('signaler_empechement/', views.signaler_empechement, name='signaler_empechement'),
    path('ajouter_empechement_form/', views.ajouter_empechement_form, name='ajouter_empechement_form'),
    
    # URLs pour la gestion des absences
    path('gerer_absences/', views_absences.gerer_absences, name='gerer_absences'),
    path('signaler_absence/', views_absences.signaler_absence, name='signaler_absence'),
    path('marquer_presence/', views_absences.marquer_presence, name='marquer_presence'),
    path('statistiques_absences/', views_absences.statistiques_absences, name='statistiques_absences'),
    path('api/eleves-classe/<int:classe_id>/', views_absences.get_eleves_classe, name='get_eleves_classe'),
    # la partie admin
    # URLs pour les ressources pédagogiques
    path('bibliotheque_ressources/', views_ressources.bibliotheque_ressources, name='bibliotheque_ressources'),
    path('ajouter_ressource/', views_ressources.ajouter_ressource, name='ajouter_ressource'),
    path('mes_ressources/', views_ressources.mes_ressources, name='mes_ressources'),
    path('partager_ressource/<int:ressource_id>/', views_ressources.partager_ressource, name='partager_ressource'),
    path('telecharger_ressource/<int:ressource_id>/', views_ressources.telecharger_ressource, name='telecharger_ressource'),
    path('api/rechercher_ressources/', views_ressources.rechercher_ressources, name='rechercher_ressources'),
    
    # URLs pour la gestion bibliothèque
    path('bibliotheque/emprunts/', views_ressources.emprunts_bibliotheque, name='emprunts_bibliotheque'),
    path('bibliotheque/statistiques/', views_ressources.statistiques_bibliotheque, name='statistiques_bibliotheque'),
    path('bibliotheque/configuration/', views_ressources.configuration_bibliotheque, name='configuration_bibliotheque'),
    path('bibliotheque/utilisateurs/', views_ressources.utilisateurs_bibliotheque, name='utilisateurs_bibliotheque'),
    
    # URLs pour les notifications
    path('notifications/', views_notifications.notifications_list, name='notifications_list'),
    path('api/notifications/', views_notifications.notifications_api, name='notifications_api'),
    path('api/notifications/<int:notification_id>/lire/', views_notifications.marquer_comme_lue, name='marquer_notification_lue'),
    path('api/notifications/toutes-lire/', views_notifications.marquer_toutes_comme_lues, name='marquer_toutes_notifications_lues'),
    path('api/notifications/<int:notification_id>/supprimer/', views_notifications.supprimer_notification, name='supprimer_notification'),
    path('api/notifications/creer/', views_notifications.creer_notification_api, name='creer_notification_api'),
    path('api/notifications/count/', views_notifications.get_notifications_count, name='notifications_count'),
    
    # URLs pour le secrétaire général
    path('secretaire/gerer_documents/', gerer_documents_secretaire, name='gerer_documents_secretaire'),
    path('secretaire/ajouter_document/', ajouter_document_secretaire, name='ajouter_document_secretaire'),
    path('secretaire/archiver_documents/', archiver_documents_secretaire, name='archiver_documents_secretaire'),
    path('secretaire/rechercher_documents/', rechercher_documents_secretaire, name='rechercher_documents_secretaire'),
    path('secretaire/gerer_personnel/', gerer_personnel_secretaire, name='gerer_personnel_secretaire'),
    path('secretaire/ajouter_personnel/', ajouter_personnel_secretaire, name='ajouter_personnel_secretaire'),
    path('secretaire/gerer_emplois_temps/', gerer_emplois_temps_secretaire, name='gerer_emplois_temps_secretaire'),
    path('secretaire/gerer_conges/', gerer_conges_secretaire, name='gerer_conges_secretaire'),
    
    # URLs pour le comptable
    path('comptable/ajouter_budget/', ajouter_budget, name='ajouter_budget'),
    path('comptable/ajouter_depense/', ajouter_depense, name='ajouter_depense'),
    path('comptable/gerer_depenses/', gerer_depenses, name='gerer_depenses'),
    path('comptable/gerer_recettes/', gerer_recettes, name='gerer_recettes'),
    path('comptable/ajouter_recette/', ajouter_recette, name='ajouter_recette'),
    path('comptable/calculer_benefices/', calculer_benefices, name='calculer_benefices'),
    path('comptable/gerer_fournisseurs/', gerer_fournisseurs, name='gerer_fournisseurs'),
    path('comptable/ajouter_fournisseur/', ajouter_fournisseur, name='ajouter_fournisseur'),
    path('comptable/modifier_fournisseur/<int:id>/', modifier_fournisseur, name='modifier_fournisseur'),
    path('comptable/supprimer_fournisseur/<int:id>/', supprimer_fournisseur, name='supprimer_fournisseur'),
    path('comptable/factures_fournisseurs/', factures_fournisseurs, name='factures_fournisseurs'),
    path('comptable/ajouter_facture_fournisseur/', ajouter_facture_fournisseur, name='ajouter_facture_fournisseur'),
    path('comptable/gerer_clients/', gerer_clients, name='gerer_clients'),
    path('comptable/ajouter_client/', ajouter_client, name='ajouter_client'),
    path('comptable/modifier_client/<int:id>/', modifier_client, name='modifier_client'),
    path('comptable/supprimer_client/<int:id>/', supprimer_client, name='supprimer_client'),
    path('comptable/gerer_paiements/', gerer_paiements, name='gerer_paiements'),
    path('comptable/ajouter_paiement/', ajouter_paiement, name='ajouter_paiement'),
    path('comptable/gerer_rapports/', gerer_rapports, name='gerer_rapports'),
    path('comptable/creer_rapport/', creer_rapport, name='creer_rapport'),
    path('comptable/generer_rapport_financier/', generer_rapport_financier, name='generer_rapport_financier'),
    path('comptable/comptes_bancaires/', comptes_bancaires, name='comptes_bancaires'),
    path('comptable/virements/', virements, name='virements'),
    path('comptable/releves_bancaires/', releves_bancaires, name='releves_bancaires'),
    path('comptable/gestion_caisse/', gestion_caisse, name='gestion_caisse'),
    
]

