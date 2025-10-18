"""
Système de gestion des jets de dés pour Rôle'N Play
Gère le parsing, l'exécution et l'analyse des jets de dés
"""

import re
import random
from typing import List, Dict, Any, Optional
from dataclasses import dataclass
from enum import Enum


class DifficultyLevel(Enum):
    """Niveaux de difficulté standard"""
    EASY = 10
    MEDIUM = 15
    HARD = 20
    VERY_HARD = 25


@dataclass
class DiceRoll:
    """Représente un jet de dés avec tous ses détails"""
    formula: str
    rolls: List[int]
    modifier: int
    total: int
    is_critical_success: bool
    is_critical_failure: bool
    dice_type: int  # Type de dé principal (d20, d6, etc.)
    num_dice: int   # Nombre de dés


@dataclass
class DifficultyCheck:
    """Représente un test de difficulté complet"""
    dc: int
    roll_result: DiceRoll
    success: bool
    margin: int  # Degré de réussite/échec
    difficulty_level: str


class DiceSystem:
    """Système de gestion des jets de dés"""
    
    def __init__(self):
        self.roll_history: List[DiceRoll] = []
    
    def parse_dice_formula(self, formula: str) -> Dict[str, int]:
        """
        Parse une formule de dés (ex: "1d20+3", "2d6", "3d10+5")
        Retourne un dict avec num_dice, dice_type, modifier
        """
        # Pattern pour matcher les formules de dés
        pattern = r'(\d+)d(\d+)([+-]\d+)?'
        match = re.match(pattern, formula.strip())
        
        if not match:
            raise ValueError(f"Formule de dés invalide: {formula}")
        
        num_dice = int(match.group(1))
        dice_type = int(match.group(2))
        modifier = int(match.group(3)) if match.group(3) else 0
        
        return {
            'num_dice': num_dice,
            'dice_type': dice_type,
            'modifier': modifier
        }
    
    def roll_dice(self, formula: str) -> DiceRoll:
        """
        Lance des dés selon une formule et retourne le résultat
        """
        try:
            parsed = self.parse_dice_formula(formula)
        except ValueError as e:
            raise e
        
        # Lancer les dés
        rolls = [random.randint(1, parsed['dice_type']) for _ in range(parsed['num_dice'])]
        total = sum(rolls) + parsed['modifier']
        
        # Détecter les critiques (pour d20)
        is_critical_success = False
        is_critical_failure = False
        
        if parsed['dice_type'] == 20 and parsed['num_dice'] == 1:
            if rolls[0] == 20:
                is_critical_success = True
            elif rolls[0] == 1:
                is_critical_failure = True
        
        result = DiceRoll(
            formula=formula,
            rolls=rolls,
            modifier=parsed['modifier'],
            total=total,
            is_critical_success=is_critical_success,
            is_critical_failure=is_critical_failure,
            dice_type=parsed['dice_type'],
            num_dice=parsed['num_dice']
        )
        
        self.roll_history.append(result)
        return result
    
    def difficulty_check(self, formula: str, dc: int) -> DifficultyCheck:
        """
        Effectue un test de difficulté
        """
        roll_result = self.roll_dice(formula)
        success = roll_result.total >= dc
        margin = roll_result.total - dc
        
        # Déterminer le niveau de difficulté
        if dc <= DifficultyLevel.EASY.value:
            difficulty_level = "facile"
        elif dc <= DifficultyLevel.MEDIUM.value:
            difficulty_level = "moyen"
        elif dc <= DifficultyLevel.HARD.value:
            difficulty_level = "difficile"
        else:
            difficulty_level = "très difficile"
        
        return DifficultyCheck(
            dc=dc,
            roll_result=roll_result,
            success=success,
            margin=margin,
            difficulty_level=difficulty_level
        )
    
    def get_roll_history(self, limit: Optional[int] = None) -> List[DiceRoll]:
        """Retourne l'historique des jets"""
        if limit:
            return self.roll_history[-limit:]
        return self.roll_history
    
    def clear_history(self):
        """Efface l'historique des jets"""
        self.roll_history.clear()
    
    def get_statistics(self) -> Dict[str, Any]:
        """Retourne des statistiques sur les jets"""
        if not self.roll_history:
            return {"message": "Aucun jet enregistré"}
        
        totals = [roll.total for roll in self.roll_history]
        return {
            "total_rolls": len(self.roll_history),
            "average": sum(totals) / len(totals),
            "min": min(totals),
            "max": max(totals),
            "critical_successes": sum(1 for roll in self.roll_history if roll.is_critical_success),
            "critical_failures": sum(1 for roll in self.roll_history if roll.is_critical_failure)
        }


# Instance globale du système de dés
dice_system = DiceSystem()
