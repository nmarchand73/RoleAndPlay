"""
Script pour exécuter tous les tests
"""

import pytest
import sys
import os
from pathlib import Path

# Ajouter le répertoire src au path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))


def run_all_tests():
    """Exécute tous les tests"""
    # Répertoire des tests
    test_dir = Path(__file__).parent
    
    # Arguments pour pytest
    args = [
        str(test_dir),
        "-v",  # Verbose
        "--tb=short",  # Traceback court
        "--cov=src",  # Coverage
        "--cov-report=html",  # Rapport HTML
        "--cov-report=term-missing",  # Rapport terminal
        "--cov-fail-under=70"  # Minimum 70% de coverage
    ]
    
    # Exécuter les tests
    exit_code = pytest.main(args)
    
    if exit_code == 0:
        print("\n✅ Tous les tests sont passés !")
    else:
        print("\n[ERREUR] Certains tests ont echoue.")
    
    return exit_code


def run_specific_tests(test_pattern: str):
    """Exécute des tests spécifiques"""
    test_dir = Path(__file__).parent
    
    args = [
        str(test_dir),
        "-k", test_pattern,
        "-v",
        "--tb=short"
    ]
    
    exit_code = pytest.main(args)
    return exit_code


if __name__ == "__main__":
    import argparse
    
    parser = argparse.ArgumentParser(description="Exécuter les tests")
    parser.add_argument("--pattern", "-k", help="Pattern de tests à exécuter")
    parser.add_argument("--file", "-f", help="Fichier de test spécifique")
    
    args = parser.parse_args()
    
    if args.file:
        # Exécuter un fichier spécifique
        exit_code = pytest.main([args.file, "-v", "--tb=short"])
    elif args.pattern:
        # Exécuter des tests avec un pattern
        exit_code = run_specific_tests(args.pattern)
    else:
        # Exécuter tous les tests
        exit_code = run_all_tests()
    
    sys.exit(exit_code)
