from django.utils import timezone
from .models import Notification, Comptable, Proviseur
from django.contrib.auth.models import User

class NotificationService:
    """Service pour gérer les notifications du provable vers le proviseur"""
    
    @staticmethod
    def notifier_budget_ajoute(budget, comptable_user):
        """Notifie l'ajout d'un budget"""
        titre = f"Nouveau budget ajouté : {budget.libelle}"
        message = f"Le comptable {comptable_user.get_full_name() or comptable_user.username} a ajouté un nouveau budget '{budget.libelle}' d'un montant de {budget.montant} FCFA pour l'année {budget.annee_scolaire.libelle}."
        lien = f"/gerer_budget/"
        
        Notification.creer_notification_comptable(
            type_notif='budget_ajoute',
            titre=titre,
            message=message,
            expediteur=comptable_user,
            lien_objet=lien
        )
    
    @staticmethod
    def notifier_budget_modifie(budget, comptable_user):
        """Notifie la modification d'un budget"""
        titre = f"Budget modifié : {budget.libelle}"
        message = f"Le comptable {comptable_user.get_full_name() or comptable_user.username} a modifié le budget '{budget.libelle}' d'un montant de {budget.montant} FCFA pour l'année {budget.annee_scolaire.libelle}."
        lien = f"/gerer_budget/"
        
        Notification.creer_notification_comptable(
            type_notif='budget_modifie',
            titre=titre,
            message=message,
            expediteur=comptable_user,
            lien_objet=lien
        )
    
    @staticmethod
    def notifier_budget_supprime(budget_libelle, budget_montant, annee_scolaire, comptable_user):
        """Notifie la suppression d'un budget"""
        titre = f"Budget supprimé : {budget_libelle}"
        message = f"Le comptable {comptable_user.get_full_name() or comptable_user.username} a supprimé le budget '{budget_libelle}' d'un montant de {budget_montant} FCFA pour l'année {annee_scolaire}."
        lien = f"/gerer_budget/"
        
        Notification.creer_notification_comptable(
            type_notif='budget_supprime',
            titre=titre,
            message=message,
            expediteur=comptable_user,
            lien_objet=lien
        )
    
    @staticmethod
    def notifier_depense_ajoutee(depense, comptable_user):
        """Notifie l'ajout d'une dépense"""
        titre = f"Nouvelle dépense enregistrée : {depense.libelle}"
        message = f"Le comptable {comptable_user.get_full_name() or comptable_user.username} a enregistré une nouvelle dépense '{depense.libelle}' d'un montant de {depense.montant} FCFA pour le {depense.date}."
        lien = f"/gerer_depenses/"
        
        Notification.creer_notification_comptable(
            type_notif='depense_ajoutee',
            titre=titre,
            message=message,
            expediteur=comptable_user,
            lien_objet=lien
        )
    
    @staticmethod
    def notifier_depense_modifiee(depense, comptable_user):
        """Notifie la modification d'une dépense"""
        titre = f"Dépense modifiée : {depense.libelle}"
        message = f"Le comptable {comptable_user.get_full_name() or comptable_user.username} a modifié la dépense '{depense.libelle}' d'un montant de {depense.montant} FCFA pour le {depense.date}."
        lien = f"/gerer_depenses/"
        
        Notification.creer_notification_comptable(
            type_notif='depense_modifiee',
            titre=titre,
            message=message,
            expediteur=comptable_user,
            lien_objet=lien
        )
    
    @staticmethod
    def notifier_depense_supprimee(depense_libelle, depense_montant, depense_date, comptable_user):
        """Notifie la suppression d'une dépense"""
        titre = f"Dépense supprimée : {depense_libelle}"
        message = f"Le comptable {comptable_user.get_full_name() or comptable_user.username} a supprimé la dépense '{depense_libelle}' d'un montant de {depense_montant} FCFA pour le {depense_date}."
        lien = f"/gerer_depenses/"
        
        Notification.creer_notification_comptable(
            type_notif='depense_supprimee',
            titre=titre,
            message=message,
            expediteur=comptable_user,
            lien_objet=lien
        )
    
    @staticmethod
    def notifier_document_ajoute(document, comptable_user):
        """Notifie l'ajout d'un document"""
        titre = f"Nouveau document ajouté : {document.titre}"
        message = f"Le comptable {comptable_user.get_full_name() or comptable_user.username} a ajouté un nouveau document '{document.titre}' de type {document.type_document}."
        lien = f"/gerer-documents/"
        
        Notification.creer_notification_comptable(
            type_notif='document_ajoute',
            titre=titre,
            message=message,
            expediteur=comptable_user,
            lien_objet=lien
        )
    
    @staticmethod
    def notifier_document_modifie(document, comptable_user):
        """Notifie la modification d'un document"""
        titre = f"Document modifié : {document.titre}"
        message = f"Le comptable {comptable_user.get_full_name() or comptable_user.username} a modifié le document '{document.titre}' de type {document.type_document}."
        lien = f"/gerer-documents/"
        
        Notification.creer_notification_comptable(
            type_notif='document_modifie',
            titre=titre,
            message=message,
            expediteur=comptable_user,
            lien_objet=lien
        )
    
    @staticmethod
    def notifier_document_supprime(document_titre, document_type, comptable_user):
        """Notifie la suppression d'un document"""
        titre = f"Document supprimé : {document_titre}"
        message = f"Le comptable {comptable_user.get_full_name() or comptable_user.username} a supprimé le document '{document_titre}' de type {document_type}."
        lien = f"/gerer-documents/"
        
        Notification.creer_notification_comptable(
            type_notif='document_supprime',
            titre=titre,
            message=message,
            expediteur=comptable_user,
            lien_objet=lien
        )
