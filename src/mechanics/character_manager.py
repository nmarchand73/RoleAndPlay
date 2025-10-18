"""
Gestion des personnages joueurs et PNJ
Modèles de données et logique métier pour les personnages
"""

from typing import Dict, List, Optional, Any
from dataclasses import dataclass, field
from datetime import datetime
from enum import Enum


class Attribute(Enum):
    """Attributs de personnage"""
    STRENGTH = "Force"
    DEXTERITY = "Dextérité"
    CONSTITUTION = "Constitution"
    INTELLIGENCE = "Intelligence"
    WISDOM = "Sagesse"
    CHARISMA = "Charisme"


class Race(Enum):
    """Races jouables dans Pangée"""
    HUMAN = "Humain"
    ELF = "Elfe"
    DWARF = "Nain"
    ORC = "Orc"
    HALFLING = "Halfelin"


class CharacterClass(Enum):
    """Classes de personnage"""
    WARRIOR = "Guerrier"
    MAGE = "Mage"
    ROGUE = "Voleur"
    CLERIC = "Clerc"
    RANGER = "Rôdeur"


@dataclass
class Item:
    """Objet dans l'inventaire"""
    name: str
    description: str
    weight: float = 0.0
    value: int = 0
    item_type: str = "general"  # weapon, armor, tool, consumable, etc.
    properties: Dict[str, Any] = field(default_factory=dict)


@dataclass
class Spell:
    """Sort ou capacité magique"""
    name: str
    level: int
    description: str
    range: str = "Contact"
    duration: str = "Instantané"
    components: List[str] = field(default_factory=list)


@dataclass
class PlayerCharacter:
    """Personnage joueur"""
    id: str
    name: str
    race: Race
    class_: CharacterClass
    level: int = 1
    attributes: Dict[Attribute, int] = field(default_factory=dict)
    hp_current: int = 0
    hp_max: int = 0
    inventory: List[Item] = field(default_factory=list)
    equipment: Dict[str, Item] = field(default_factory=dict)  # slot -> item
    spells: List[Spell] = field(default_factory=list)
    relationships: Dict[str, int] = field(default_factory=dict)  # NPC_ID -> relation score
    experience_points: int = 0
    created_at: datetime = field(default_factory=datetime.now)
    
    def get_attribute_modifier(self, attribute: Attribute) -> int:
        """Retourne le modificateur d'un attribut"""
        value = self.attributes.get(attribute, 10)
        return (value - 10) // 2
    
    def get_armor_class(self) -> int:
        """Calcule la classe d'armure"""
        base_ac = 10
        dex_mod = self.get_attribute_modifier(Attribute.DEXTERITY)
        
        # Bonus d'armure (à implémenter selon les règles)
        armor_bonus = 0
        if "armor" in self.equipment:
            armor_bonus = self.equipment["armor"].properties.get("ac_bonus", 0)
        
        return base_ac + dex_mod + armor_bonus
    
    def add_item(self, item: Item):
        """Ajoute un objet à l'inventaire"""
        self.inventory.append(item)
    
    def remove_item(self, item_name: str) -> Optional[Item]:
        """Retire un objet de l'inventaire"""
        for i, item in enumerate(self.inventory):
            if item.name == item_name:
                return self.inventory.pop(i)
        return None
    
    def equip_item(self, item: Item, slot: str):
        """Équipe un objet"""
        if item in self.inventory:
            self.equipment[slot] = item
            self.inventory.remove(item)
    
    def take_damage(self, damage: int):
        """Inflige des dégâts"""
        self.hp_current = max(0, self.hp_current - damage)
    
    def heal(self, healing: int):
        """Soigne des points de vie"""
        self.hp_current = min(self.hp_max, self.hp_current + healing)
    
    def is_alive(self) -> bool:
        """Vérifie si le personnage est vivant"""
        return self.hp_current > 0


@dataclass
class NonPlayerCharacter:
    """Personnage non-joueur"""
    id: str
    name: str
    role: str  # tavernier, marchand, noble, etc.
    personality_traits: List[str] = field(default_factory=list)
    voice_style: str = ""  # Description du ton/manière de parler
    motivations: List[str] = field(default_factory=list)
    relations_with_pcs: Dict[str, int] = field(default_factory=dict)  # PC_ID -> relation score
    knowledge: List[str] = field(default_factory=list)  # Ce qu'il sait
    location: str = ""
    hp_current: int = 0
    hp_max: int = 0
    attributes: Dict[Attribute, int] = field(default_factory=dict)
    created_at: datetime = field(default_factory=datetime.now)
    
    def get_relation_with_pc(self, pc_id: str) -> int:
        """Retourne le score de relation avec un PJ"""
        return self.relations_with_pcs.get(pc_id, 0)
    
    def modify_relation_with_pc(self, pc_id: str, change: int):
        """Modifie la relation avec un PJ"""
        current = self.relations_with_pcs.get(pc_id, 0)
        self.relations_with_pcs[pc_id] = max(-10, min(10, current + change))
    
    def get_relation_description(self, pc_id: str) -> str:
        """Retourne une description de la relation"""
        score = self.get_relation_with_pc(pc_id)
        if score >= 8:
            return "Très amical"
        elif score >= 5:
            return "Amical"
        elif score >= 2:
            return "Neutre positif"
        elif score >= -1:
            return "Neutre"
        elif score >= -4:
            return "Méfiant"
        elif score >= -7:
            return "Hostile"
        else:
            return "Très hostile"


class CharacterManager:
    """Gestionnaire des personnages"""
    
    def __init__(self):
        self.player_characters: Dict[str, PlayerCharacter] = {}
        self.npcs: Dict[str, NonPlayerCharacter] = {}
    
    def create_player_character(self, name: str, race: Race, class_: CharacterClass, 
                              attributes: Dict[Attribute, int]) -> PlayerCharacter:
        """Crée un nouveau personnage joueur"""
        pc_id = f"pc_{len(self.player_characters) + 1}"
        
        # Calculer les PV selon la classe et la constitution
        con_mod = (attributes.get(Attribute.CONSTITUTION, 10) - 10) // 2
        if class_ == CharacterClass.WARRIOR:
            hp_max = 8 + con_mod
        elif class_ == CharacterClass.CLERIC:
            hp_max = 6 + con_mod
        else:
            hp_max = 4 + con_mod
        
        pc = PlayerCharacter(
            id=pc_id,
            name=name,
            race=race,
            class_=class_,
            attributes=attributes,
            hp_current=hp_max,
            hp_max=hp_max
        )
        
        self.player_characters[pc_id] = pc
        return pc
    
    def create_npc(self, name: str, role: str, personality_traits: List[str] = None,
                   voice_style: str = "", motivations: List[str] = None) -> NonPlayerCharacter:
        """Crée un nouveau PNJ"""
        npc_id = f"npc_{len(self.npcs) + 1}"
        
        npc = NonPlayerCharacter(
            id=npc_id,
            name=name,
            role=role,
            personality_traits=personality_traits or [],
            voice_style=voice_style,
            motivations=motivations or []
        )
        
        self.npcs[npc_id] = npc
        return npc
    
    def get_character(self, character_id: str) -> Optional[PlayerCharacter]:
        """Récupère un personnage joueur par ID"""
        return self.player_characters.get(character_id)
    
    def get_npc(self, npc_id: str) -> Optional[NonPlayerCharacter]:
        """Récupère un PNJ par ID"""
        return self.npcs.get(npc_id)
    
    def get_all_pcs(self) -> List[PlayerCharacter]:
        """Retourne tous les personnages joueurs"""
        return list(self.player_characters.values())
    
    def get_all_npcs(self) -> List[NonPlayerCharacter]:
        """Retourne tous les PNJ"""
        return list(self.npcs.values())
    
    def get_npcs_by_location(self, location: str) -> List[NonPlayerCharacter]:
        """Retourne les PNJ présents à un endroit"""
        return [npc for npc in self.npcs.values() if npc.location == location]
    
    def remove_character(self, character_id: str) -> bool:
        """Supprime un personnage"""
        if character_id in self.player_characters:
            del self.player_characters[character_id]
            return True
        return False
    
    def remove_npc(self, npc_id: str) -> bool:
        """Supprime un PNJ"""
        if npc_id in self.npcs:
            del self.npcs[npc_id]
            return True
        return False
