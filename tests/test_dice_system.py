"""
Tests unitaires pour le système de dés
"""

import pytest
import sys
import os

# Ajouter le répertoire src au path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.mechanics.dice_system import DiceSystem, DiceRoll, DifficultyCheck, DifficultyLevel


class TestDiceSystem:
    """Tests pour le système de dés"""
    
    def setup_method(self):
        """Configuration avant chaque test"""
        self.dice_system = DiceSystem()
    
    def test_parse_dice_formula(self):
        """Test du parsing des formules de dés"""
        # Test formule simple
        result = self.dice_system.parse_dice_formula("1d20")
        assert result['num_dice'] == 1
        assert result['dice_type'] == 20
        assert result['modifier'] == 0
        
        # Test formule avec modificateur
        result = self.dice_system.parse_dice_formula("2d6+3")
        assert result['num_dice'] == 2
        assert result['dice_type'] == 6
        assert result['modifier'] == 3
        
        # Test formule avec modificateur négatif
        result = self.dice_system.parse_dice_formula("1d20-2")
        assert result['num_dice'] == 1
        assert result['dice_type'] == 20
        assert result['modifier'] == -2
        
        # Test formule invalide
        with pytest.raises(ValueError):
            self.dice_system.parse_dice_formula("invalid")
    
    def test_roll_dice(self):
        """Test du lancement de dés"""
        # Test formule simple
        result = self.dice_system.roll_dice("1d20")
        assert isinstance(result, DiceRoll)
        assert result.formula == "1d20"
        assert result.num_dice == 1
        assert result.dice_type == 20
        assert result.modifier == 0
        assert len(result.rolls) == 1
        assert 1 <= result.rolls[0] <= 20
        assert result.total == result.rolls[0]
        
        # Test formule avec modificateur
        result = self.dice_system.roll_dice("2d6+3")
        assert result.num_dice == 2
        assert result.dice_type == 6
        assert result.modifier == 3
        assert len(result.rolls) == 2
        assert result.total == sum(result.rolls) + 3
    
    def test_critical_detection(self):
        """Test de la détection des critiques"""
        # Forcer un résultat critique (nécessite de mocker random)
        import random
        original_randint = random.randint
        
        def mock_randint(a, b):
            if a == 1 and b == 20:
                return 20  # Critique
            return original_randint(a, b)
        
        random.randint = mock_randint
        result = self.dice_system.roll_dice("1d20")
        assert result.is_critical_success == True
        assert result.is_critical_failure == False
        
        # Restaurer random
        random.randint = original_randint
    
    def test_difficulty_check(self):
        """Test des tests de difficulté"""
        # Test avec DC facile
        result = self.dice_system.difficulty_check("1d20+5", 10)
        assert isinstance(result, DifficultyCheck)
        assert result.dc == 10
        assert result.difficulty_level == "facile"
        
        # Test avec DC difficile
        result = self.dice_system.difficulty_check("1d20+5", 20)
        assert result.dc == 20
        assert result.difficulty_level == "difficile"
    
    def test_roll_history(self):
        """Test de l'historique des jets"""
        # Vider l'historique
        self.dice_system.clear_history()
        assert len(self.dice_system.get_roll_history()) == 0
        
        # Faire quelques jets
        self.dice_system.roll_dice("1d20")
        self.dice_system.roll_dice("2d6")
        
        # Vérifier l'historique
        history = self.dice_system.get_roll_history()
        assert len(history) == 2
        
        # Test avec limite
        limited_history = self.dice_system.get_roll_history(limit=1)
        assert len(limited_history) == 1
    
    def test_statistics(self):
        """Test des statistiques"""
        # Vider l'historique
        self.dice_system.clear_history()
        
        # Faire quelques jets
        for _ in range(5):
            self.dice_system.roll_dice("1d20")
        
        stats = self.dice_system.get_statistics()
        assert stats["total_rolls"] == 5
        assert "average" in stats
        assert "min" in stats
        assert "max" in stats


if __name__ == "__main__":
    pytest.main([__file__])
