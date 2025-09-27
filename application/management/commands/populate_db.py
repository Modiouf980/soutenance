from django.core.management.base import BaseCommand
from django.utils import timezone
from application.models import (
    AnneeScolaire, Filiere, Classe, Matiere, Prof, Eleve, 
    CarnetCorrespondance, ConseilClasse, ActiviteExtraScolaire,
    SortiePedagogique, Association
)
from django.contrib.auth.models import User
from datetime import date, timedelta

class Command(BaseCommand):
    help = 'Peuple la base de données avec des données de test'

    def handle(self, *args, **options):
        self.stdout.write('Création des données de test...')
        
        # Créer une année scolaire
        annee_scolaire, created = AnneeScolaire.objects.get_or_create(
            libelle='2024-2025',
            defaults={
                'date_debut': date(2024, 9, 1),
                'date_fin': date(2025, 7, 31),
                'active': True
            }
        )
        if created:
            self.stdout.write(f'✓ Année scolaire créée: {annee_scolaire}')
        
        # Créer des filières
        filieres_data = [
            {'nom': 'Scientifique', 'code': 'S', 'description': 'Filière scientifique'},
            {'nom': 'Littéraire', 'code': 'L', 'description': 'Filière littéraire'},
            {'nom': 'Économique', 'code': 'E', 'description': 'Filière économique'},
        ]
        
        for filiere_data in filieres_data:
            filiere, created = Filiere.objects.get_or_create(
                nom=filiere_data['nom'],
                defaults=filiere_data
            )
            if created:
                self.stdout.write(f'✓ Filière créée: {filiere}')
        
        # Créer des matières
        matieres_data = [
            {'nom': 'Mathématiques', 'code': 'MATH', 'coefficient': 4.0},
            {'nom': 'Français', 'code': 'FR', 'coefficient': 3.0},
            {'nom': 'Histoire-Géographie', 'code': 'HG', 'coefficient': 2.0},
            {'nom': 'Sciences', 'code': 'SC', 'coefficient': 3.0},
            {'nom': 'Anglais', 'code': 'ANG', 'coefficient': 2.0},
        ]
        
        for matiere_data in matieres_data:
            matiere, created = Matiere.objects.get_or_create(
                nom=matiere_data['nom'],
                defaults=matiere_data
            )
            if created:
                self.stdout.write(f'✓ Matière créée: {matiere}')
        
        # Créer des classes
        classes_data = [
            {'nom': '6ème A', 'niveau': '6eme', 'effectif_max': 35},
            {'nom': '5ème B', 'niveau': '5eme', 'effectif_max': 32},
            {'nom': '4ème C', 'niveau': '4eme', 'effectif_max': 30},
            {'nom': '3ème D', 'niveau': '3eme', 'effectif_max': 28},
            {'nom': 'Seconde S', 'niveau': 'seconde', 'effectif_max': 25},
        ]
        
        for classe_data in classes_data:
            classe, created = Classe.objects.get_or_create(
                nom=classe_data['nom'],
                defaults={
                    **classe_data,
                    'filiere': Filiere.objects.first()
                }
            )
            if created:
                self.stdout.write(f'✓ Classe créée: {classe}')
        
        # Créer des élèves
        eleves_data = [
            {'nom': 'Ndiaye', 'prenom': 'Aissatou', 'email': 'aissatou.ndiaye@eleve.com'},
            {'nom': 'Cissé', 'prenom': 'Moussa', 'email': 'moussa.cisse@eleve.com'},
            {'nom': 'Fall', 'prenom': 'Aminata', 'email': 'aminata.fall@eleve.com'},
        ]
        
        for eleve_data in eleves_data:
            # Créer l'utilisateur Django
            user, created = User.objects.get_or_create(
                username=eleve_data['email'],
                defaults={
                    'email': eleve_data['email'],
                    'first_name': eleve_data['prenom'],
                    'last_name': eleve_data['nom'],
                    'password': 'password123'
                }
            )
            if created:
                user.set_password('password123')
                user.save()
            
            # Créer le profil élève
            eleve, created = Eleve.objects.get_or_create(
                email=eleve_data['email'],
                defaults={
                    'user': user,
                    'nom': eleve_data['nom'],
                    'prenom': eleve_data['prenom'],
                    'type_utilisateur': 'eleve',
                    'classe': Classe.objects.first(),
                    'filiere': Filiere.objects.first(),
                    'date_naissance': date(2008, 6, 15),
                    'lieu_naissance': 'Dakar',
                    'telephone_parent': '+221 77 123 45 67',
                    'nom_parent': 'Papa Ndiaye'
                }
            )
            if created:
                self.stdout.write(f'✓ Élève créé: {eleve}')
        

        
        # Créer un conseil de classe
        if Classe.objects.exists() and Prof.objects.exists():
            classe = Classe.objects.first()
            prof = Prof.objects.first()
            
            conseil, created = ConseilClasse.objects.get_or_create(
                classe=classe,
                date_conseil=timezone.now() + timedelta(days=7),
                defaults={
                    'lieu': 'Salle de réunion',
                    'ordre_du_jour': 'Bilan du premier trimestre et orientation des élèves'
                }
            )
            if created:
                conseil.participants.add(prof)
                self.stdout.write(f'✓ Conseil de classe créé: {conseil}')
        
        # Créer une activité extra-scolaire
        if Prof.objects.exists():
            prof = Prof.objects.first()
            
            activite, created = ActiviteExtraScolaire.objects.get_or_create(
                nom='Club de lecture',
                defaults={
                    'description': 'Activité de lecture et discussion de livres',
                    'responsable': prof,
                    'date_debut': date(2024, 10, 1),
                    'date_fin': date(2025, 6, 30),
                    'lieu': 'CDI',
                    'participants_max': 20
                }
            )
            if created:
                self.stdout.write(f'✓ Activité extra-scolaire créée: {activite}')
        
        # Créer une sortie pédagogique
        if Classe.objects.exists() and Prof.objects.exists():
            classe = Classe.objects.first()
            prof = Prof.objects.first()
            
            sortie, created = SortiePedagogique.objects.get_or_create(
                titre='Visite du Musée des Civilisations Noires',
                defaults={
                    'description': 'Découverte de l\'histoire et de la culture africaine',
                    'classe': classe,
                    'destination': 'Musée des Civilisations Noires, Dakar',
                    'date_depart': timezone.now() + timedelta(days=14),
                    'date_retour': timezone.now() + timedelta(days=14, hours=4),
                    'cout_eleve': 5000.00
                }
            )
            if created:
                sortie.accompagnateurs.add(prof)
                self.stdout.write(f'✓ Sortie pédagogique créée: {sortie}')
        
        # Créer une association
        if Eleve.objects.exists() and Prof.objects.exists():
            eleve = Eleve.objects.first()
            prof = Prof.objects.first()
            
            association, created = Association.objects.get_or_create(
                nom='Association des Élèves Scientifiques',
                defaults={
                    'type_association': 'scientifique',
                    'description': 'Association pour promouvoir les sciences auprès des élèves',
                    'president': eleve,
                    'responsable_prof': prof,
                    'date_creation': date(2024, 9, 15),
                    'nombre_membres': 15
                }
            )
            if created:
                self.stdout.write(f'✓ Association créée: {association}')
        
        self.stdout.write(
            self.style.SUCCESS('✓ Base de données peuplée avec succès!')
        )
        self.stdout.write('Vous pouvez maintenant vous connecter avec:')
        self.stdout.write('- Username: admin@senecole.com')
        self.stdout.write('- Password: password123')
