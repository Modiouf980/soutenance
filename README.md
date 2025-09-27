# Application de Gestion Scolaire

## Description
Application Django complète pour la gestion d'un établissement scolaire avec différents rôles utilisateurs (administrateurs, enseignants, comptables, etc.).

## Installation

1. **Cloner le projet**
```bash
git clone <repository-url>
cd soutenance
```

2. **Créer un environnement virtuel**
```bash
python -m venv .venv
source .venv/bin/activate  # Linux/Mac
# ou
.venv\Scripts\activate     # Windows
```

3. **Installer les dépendances**
```bash
pip install -r requirements.txt
```

4. **Appliquer les migrations**
```bash
python manage.py migrate
```

5. **Créer un super utilisateur**
```bash
python manage.py createsuperuser
```

6. **Lancer le serveur**
```bash
python manage.py runserver
```

## Structure du Projet

- `ecole/` - Configuration Django principale
- `application/` - Application principale avec modèles, vues et templates
- `manage.py` - Script de gestion Django

## Fonctionnalités Principales

- Gestion des utilisateurs et rôles
- Gestion des inscriptions
- Gestion des programmes et évaluations
- Gestion des emplois du temps
- Gestion des certificats
- Gestion des budgets et règlements
- Tableaux de bord personnalisés par rôle

## Accès
- Interface d'administration : `/admin/`
- Page d'accueil : `/`
- Connexion unifiée : `/connexion/`

## Support
Pour toute question ou problème, contactez l'équipe de développement.
