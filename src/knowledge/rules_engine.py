"""
Moteur de règles pour Rôle'N Play
Charge et gère les règles du jeu depuis les fichiers YAML
"""

import yaml
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class DifficultyClass:
    """Classe de difficulté"""
    name: str
    value: int
    description: str


@dataclass
class Attribute:
    """Attribut de personnage"""
    name: str
    short_name: str
    description: str
    affects: List[str]


@dataclass
class CharacterClass:
    """Classe de personnage"""
    name: str
    hit_die: int
    primary_attributes: List[str]
    skills: List[str]
    starting_equipment: List[str]


class RulesEngine:
    """Moteur de règles du jeu"""
    
    def __init__(self, data_path: str = "data"):
        self.data_path = Path(data_path)
        self.rules_data: Dict[str, Any] = {}
        self.difficulty_classes: Dict[str, DifficultyClass] = {}
        self.attributes: Dict[str, Attribute] = {}
        self.character_classes: Dict[str, CharacterClass] = {}
        self.skills: Dict[str, Dict[str, Any]] = {}
        
        self._load_rules()
    
    def _load_rules(self):
        """Charge toutes les règles depuis le fichier unifié"""
        # Charger le fichier unifié
        rules_file = self.data_path / "rules" / "game_rules.yaml"
        if rules_file.exists():
            with open(rules_file, 'r', encoding='utf-8') as f:
                self.rules_data = yaml.safe_load(f)
                self._parse_rules_data()
        else:
            # Fallback vers l'ancien système
            mechanics_file = self.data_path / "rules" / "core_mechanics.yaml"
            if mechanics_file.exists():
                with open(mechanics_file, 'r', encoding='utf-8') as f:
                    self.rules_data = yaml.safe_load(f)
                    self._parse_rules_data()
    
    def _parse_rules_data(self):
        """Parse les données de règles chargées"""
        # Classes de difficulté
        if 'resolution' in self.rules_data and 'difficulty_classes' in self.rules_data['resolution']:
            dc_data = self.rules_data['resolution']['difficulty_classes']
            for name, value in dc_data.items():
                descriptions = {
                    'easy': 'Facile',
                    'medium': 'Moyen',
                    'hard': 'Difficile',
                    'very_hard': 'Très difficile',
                    'legendary': 'Légendaire'
                }
                self.difficulty_classes[name] = DifficultyClass(
                    name=name,
                    value=value,
                    description=descriptions.get(name, name)
                )
        elif 'resolution_system' in self.rules_data:
            # Fallback pour l'ancien format
            dc_data = self.rules_data['resolution_system']['difficulty_classes']
            for name, value in dc_data.items():
                descriptions = {
                    'easy': 'Facile',
                    'medium': 'Moyen',
                    'hard': 'Difficile',
                    'very_hard': 'Très difficile',
                    'legendary': 'Légendaire'
                }
                self.difficulty_classes[name] = DifficultyClass(
                    name=name,
                    value=value,
                    description=descriptions.get(name, name)
                )
        
        # Attributs
        if 'attributes' in self.rules_data:
            for attr_name, attr_data in self.rules_data['attributes'].items():
                self.attributes[attr_name] = Attribute(
                    name=attr_data['name'],
                    short_name=attr_name,
                    description=attr_data['description'],
                    affects=attr_data['affects']
                )
        
        # Classes de personnage
        if 'classes' in self.rules_data:
            for class_name, class_data in self.rules_data['classes'].items():
                self.character_classes[class_name] = CharacterClass(
                    name=class_data['name'],
                    hit_die=class_data['hit_die'],
                    primary_attributes=class_data['primary_attributes'],
                    skills=class_data['proficiencies']['skills'],
                    starting_equipment=class_data.get('equipment', {}).get('starting', [])
                )
        elif 'character_classes' in self.rules_data:
            # Fallback pour l'ancien format
            for class_name, class_data in self.rules_data['character_classes'].items():
                self.character_classes[class_name] = CharacterClass(
                    name=class_data['name'],
                    hit_die=class_data['hit_die'],
                    primary_attributes=class_data['primary_attributes'],
                    skills=class_data['skills'],
                    starting_equipment=class_data['starting_equipment']
                )
        
        # Compétences
        if 'skills' in self.rules_data:
            self.skills = self.rules_data['skills']
    
    def get_difficulty_class(self, name: str) -> Optional[DifficultyClass]:
        """Retourne une classe de difficulté par nom"""
        return self.difficulty_classes.get(name)
    
    def get_all_difficulty_classes(self) -> List[DifficultyClass]:
        """Retourne toutes les classes de difficulté"""
        return list(self.difficulty_classes.values())
    
    def get_attribute(self, name: str) -> Optional[Attribute]:
        """Retourne un attribut par nom"""
        return self.attributes.get(name)
    
    def get_all_attributes(self) -> List[Attribute]:
        """Retourne tous les attributs"""
        return list(self.attributes.values())
    
    def get_character_class(self, name: str) -> Optional[CharacterClass]:
        """Retourne une classe de personnage par nom"""
        return self.character_classes.get(name)
    
    def get_all_character_classes(self) -> List[CharacterClass]:
        """Retourne toutes les classes de personnage"""
        return list(self.character_classes.values())
    
    def get_skill(self, name: str) -> Optional[Dict[str, Any]]:
        """Retourne une compétence par nom"""
        return self.skills.get(name)
    
    def get_all_skills(self) -> Dict[str, Dict[str, Any]]:
        """Retourne toutes les compétences"""
        return self.skills
    
    def calculate_attribute_modifier(self, attribute_value: int) -> int:
        """Calcule le modificateur d'un attribut"""
        return (attribute_value - 10) // 2
    
    def get_proficiency_bonus(self, level: int) -> int:
        """Calcule le bonus de maîtrise selon le niveau"""
        if level <= 4:
            return 2
        elif level <= 8:
            return 3
        elif level <= 12:
            return 4
        elif level <= 16:
            return 5
        else:
            return 6
    
    def calculate_armor_class(self, dexterity_modifier: int, armor_bonus: int = 0, 
                            shield_bonus: int = 0) -> int:
        """Calcule la classe d'armure"""
        return 10 + dexterity_modifier + armor_bonus + shield_bonus
    
    def calculate_hit_points(self, level: int, hit_die: int, constitution_modifier: int) -> int:
        """Calcule les points de vie"""
        # Niveau 1 : dé complet + modificateur
        hp = hit_die + constitution_modifier
        
        # Niveaux suivants : dé moyen + modificateur
        if level > 1:
            hp += (level - 1) * (hit_die // 2 + 1 + constitution_modifier)
        
        return max(1, hp)  # Minimum 1 PV
    
    def get_experience_for_level(self, level: int) -> int:
        """Retourne l'XP nécessaire pour un niveau"""
        if level == 1:
            return 0
        elif level == 2:
            return 300
        elif level == 3:
            return 900
        elif level == 4:
            return 2700
        elif level == 5:
            return 6500
        else:
            # Progression approximative pour niveaux élevés
            return 6500 + (level - 5) * 2000
    
    def get_level_from_experience(self, experience: int) -> int:
        """Retourne le niveau basé sur l'XP"""
        if experience < 300:
            return 1
        elif experience < 900:
            return 2
        elif experience < 2700:
            return 3
        elif experience < 6500:
            return 4
        else:
            return 5 + (experience - 6500) // 2000
    
    def get_spell_slots(self, class_name: str, level: int, spell_level: int) -> int:
        """Retourne le nombre d'emplacements de sorts"""
        if 'magic_system' not in self.rules_data:
            return 0
        
        spell_slots_data = self.rules_data['magic_system']['spell_slots']
        level_key = f"level_{spell_level}"
        
        if level_key in spell_slots_data:
            slots = spell_slots_data[level_key]
            if level <= len(slots):
                return slots[level - 1]
        
        return 0
    
    def get_skill_modifier(self, skill_name: str, attribute_value: int, 
                          proficiency_bonus: int = 0, is_proficient: bool = False) -> int:
        """Calcule le modificateur d'une compétence"""
        if skill_name not in self.skills:
            return 0
        
        skill_data = self.skills[skill_name]
        attribute_name = skill_data['attribute']
        
        # Trouver l'attribut correspondant
        attribute_modifier = self.calculate_attribute_modifier(attribute_value)
        
        # Ajouter le bonus de maîtrise si compétent
        if is_proficient:
            return attribute_modifier + proficiency_bonus
        else:
            return attribute_modifier
    
    def get_combat_rules(self) -> Dict[str, Any]:
        """Retourne les règles de combat"""
        return self.rules_data.get('combat_rules', {})
    
    def get_magic_rules(self) -> Dict[str, Any]:
        """Retourne les règles de magie"""
        return self.rules_data.get('magic_system', {})
    
    def get_progression_rules(self) -> Dict[str, Any]:
        """Retourne les règles de progression"""
        return self.rules_data.get('progression', {})
    
    def validate_character(self, character_data: Dict[str, Any]) -> List[str]:
        """Valide les données d'un personnage"""
        errors = []
        
        # Vérifier les attributs
        if 'attributes' in character_data:
            for attr_name, value in character_data['attributes'].items():
                if not isinstance(value, int) or value < 1 or value > 20:
                    errors.append(f"Attribut {attr_name} invalide: {value}")
        
        # Vérifier la classe
        if 'class' in character_data:
            if character_data['class'] not in self.character_classes:
                errors.append(f"Classe inconnue: {character_data['class']}")
        
        # Vérifier le niveau
        if 'level' in character_data:
            level = character_data['level']
            if not isinstance(level, int) or level < 1 or level > 20:
                errors.append(f"Niveau invalide: {level}")
        
        return errors


# Instance globale du moteur de règles
rules_engine = RulesEngine()
