#!/usr/bin/env python
"""
Script de déploiement pour la production
"""

import os
import subprocess
import sys

def run_command(command, description):
    """Exécute une commande et affiche le résultat"""
    print(f"\n🔄 {description}...")
    try:
        result = subprocess.run(command, shell=True, check=True, capture_output=True, text=True)
        print(f"✅ {description} terminé avec succès")
        if result.stdout:
            print(result.stdout)
        return True
    except subprocess.CalledProcessError as e:
        print(f"❌ Erreur lors de {description}: {e}")
        if e.stderr:
            print(f"Erreur: {e.stderr}")
        return False

def main():
    """Fonction principale de déploiement"""
    print("🚀 Début du déploiement de l'application...")
    
    # Vérifier que nous sommes dans le bon répertoire
    if not os.path.exists('manage.py'):
        print("❌ Erreur: Ce script doit être exécuté depuis le répertoire racine du projet")
        sys.exit(1)
    
    # Nettoyer l'application
    if not run_command('python cleanup.py', 'Nettoyage de l\'application'):
        sys.exit(1)
    
    # Collecter les fichiers statiques
    if not run_command('python manage.py collectstatic --noinput', 'Collecte des fichiers statiques'):
        sys.exit(1)
    
    # Vérifier la configuration
    if not run_command('python manage.py check --deploy', 'Vérification de la configuration de production'):
        sys.exit(1)
    
    # Appliquer les migrations
    if not run_command('python manage.py migrate', 'Application des migrations'):
        sys.exit(1)
    
    print("\n🎉 Déploiement terminé avec succès !")
    print("💡 Votre application est maintenant prête pour la production.")
    print("🔧 N'oubliez pas de configurer votre serveur web (nginx, apache, etc.)")

if __name__ == '__main__':
    main()
