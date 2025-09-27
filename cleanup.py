#!/usr/bin/env python
"""
Script de nettoyage automatique pour l'application Django
Supprime les fichiers de cache et de développement non nécessaires
"""

import os
import shutil
import glob

def cleanup_pycache():
    """Supprime tous les dossiers __pycache__"""
    pycache_dirs = []
    for root, dirs, files in os.walk('.'):
        for dir_name in dirs:
            if dir_name == '__pycache__':
                pycache_dirs.append(os.path.join(root, dir_name))
    
    for pycache_dir in pycache_dirs:
        try:
            shutil.rmtree(pycache_dir)
            print(f"✓ Supprimé: {pycache_dir}")
        except Exception as e:
            print(f"✗ Erreur lors de la suppression de {pycache_dir}: {e}")

def cleanup_pyc_files():
    """Supprime tous les fichiers .pyc"""
    pyc_files = glob.glob('**/*.pyc', recursive=True)
    for pyc_file in pyc_files:
        try:
            os.remove(pyc_file)
            print(f"✓ Supprimé: {pyc_file}")
        except Exception as e:
            print(f"✗ Erreur lors de la suppression de {pyc_file}: {e}")

def cleanup_temp_files():
    """Supprime les fichiers temporaires"""
    temp_patterns = [
        '**/*.tmp',
        '**/*.temp',
        '**/*.log',
        '**/*.bak',
        '**/*.swp',
        '**/*.swo'
    ]
    
    for pattern in temp_patterns:
        temp_files = glob.glob(pattern, recursive=True)
        for temp_file in temp_files:
            try:
                os.remove(temp_file)
                print(f"✓ Supprimé: {temp_file}")
            except Exception as e:
                print(f"✗ Erreur lors de la suppression de {temp_file}: {e}")

def main():
    """Fonction principale de nettoyage"""
    print("🧹 Début du nettoyage de l'application...")
    
    cleanup_pycache()
    cleanup_pyc_files()
    cleanup_temp_files()
    
    print("\n✨ Nettoyage terminé !")
    print("💡 Conseil: Exécutez ce script régulièrement pour maintenir l'application légère.")

if __name__ == '__main__':
    main()
