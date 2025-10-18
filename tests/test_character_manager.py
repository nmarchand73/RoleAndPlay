"""
Tests unitaires pour le gestionnaire de personnages
"""

import pytest
import sys
import os

# Ajouter le répertoire src au path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.mechanics.character_manager import CharacterManager, PlayerCharacter, NonPlayerCharacter, Race, CharacterClass, Attribute, Item


class TestCharacterManager:
    """Tests pour le gestionnaire de personnages"""
    
    def setup_method(self):
        """Configuration avant chaque test"""
        self.character_manager = CharacterManager()
    
    def test_create_player_character(self):
        """Test de création d'un personnage joueur"""
        attributes = {
            Attribute.STRENGTH: 15,
            Attribute.DEXTERITY: 14,
            Attribute.CONSTITUTION: 13,
            Attribute.INTELLIGENCE: 12,
            Attribute.WISDOM: 11,
            Attribute.CHARISMA: 10
        }
        
        pc = self.character_manager.create_player_character(
            name="Test Hero",
            race=Race.HUMAN,
            class_=CharacterClass.WARRIOR,
            attributes=attributes
        )
        
        assert isinstance(pc, PlayerCharacter)
        assert pc.name == "Test Hero"
        assert pc.race == Race.HUMAN
        assert pc.class_ == CharacterClass.WARRIOR
        assert pc.attributes == attributes
        assert pc.level == 1
        assert pc.hp_max > 0
        assert pc.hp_current == pc.hp_max
    
    def test_create_npc(self):
        """Test de création d'un PNJ"""
        npc = self.character_manager.create_npc(
            name="Test NPC",
            role="tavernier",
            personality_traits=["Bourru", "Honnête"],
            voice_style="Voix rauque",
            motivations=["Protéger ses clients"]
        )
        
        assert isinstance(npc, NonPlayerCharacter)
        assert npc.name == "Test NPC"
        assert npc.role == "tavernier"
        assert "Bourru" in npc.personality_traits
        assert npc.voice_style == "Voix rauque"
        assert "Protéger ses clients" in npc.motivations
    
    def test_character_attributes(self):
        """Test des attributs de personnage"""
        attributes = {
            Attribute.STRENGTH: 16,
            Attribute.DEXTERITY: 14,
            Attribute.CONSTITUTION: 15,
            Attribute.INTELLIGENCE: 12,
            Attribute.WISDOM: 13,
            Attribute.CHARISMA: 10
        }
        
        pc = PlayerCharacter(
            id="test_pc",
            name="Test PC",
            race=Race.HUMAN,
            class_=CharacterClass.WARRIOR,
            attributes=attributes
        )
        
        # Test des modificateurs
        assert pc.get_attribute_modifier(Attribute.STRENGTH) == 3  # (16-10)/2
        assert pc.get_attribute_modifier(Attribute.DEXTERITY) == 2  # (14-10)/2
        assert pc.get_attribute_modifier(Attribute.CONSTITUTION) == 2  # (15-10)/2
        
        # Test de la classe d'armure
        ac = pc.get_armor_class()
        assert ac == 12  # 10 + 2 (dex) + 0 (armure)
    
    def test_character_health(self):
        """Test de la gestion des PV"""
        pc = PlayerCharacter(
            id="test_pc",
            name="Test PC",
            race=Race.HUMAN,
            class_=CharacterClass.WARRIOR,
            attributes={Attribute.CONSTITUTION: 14}
        )
        pc.hp_max = 20
        pc.hp_current = 20
        
        # Test des dégâts
        pc.take_damage(5)
        assert pc.hp_current == 15
        assert pc.is_alive() == True
        
        # Test de la guérison
        pc.heal(3)
        assert pc.hp_current == 18
        
        # Test de la mort
        pc.take_damage(20)
        assert pc.hp_current == 0
        assert pc.is_alive() == False
    
    def test_character_inventory(self):
        """Test de la gestion de l'inventaire"""
        pc = PlayerCharacter(
            id="test_pc",
            name="Test PC",
            race=Race.HUMAN,
            class_=CharacterClass.WARRIOR
        )
        
        # Créer un objet
        sword = Item(
            name="Épée",
            description="Une épée en acier",
            weight=3.0,
            value=10,
            item_type="weapon"
        )
        
        # Ajouter l'objet
        pc.add_item(sword)
        assert len(pc.inventory) == 1
        assert pc.inventory[0].name == "Épée"
        
        # Retirer l'objet
        removed_item = pc.remove_item("Épée")
        assert removed_item is not None
        assert removed_item.name == "Épée"
        assert len(pc.inventory) == 0
        
        # Test retrait d'objet inexistant
        removed_item = pc.remove_item("Objet inexistant")
        assert removed_item is None
    
    def test_npc_relations(self):
        """Test des relations PNJ"""
        npc = NonPlayerCharacter(
            id="test_npc",
            name="Test NPC",
            role="tavernier"
        )
        
        # Test relation initiale
        assert npc.get_relation_with_pc("pc1") == 0
        
        # Test modification de relation
        npc.modify_relation_with_pc("pc1", 3)
        assert npc.get_relation_with_pc("pc1") == 3
        
        # Test limite de relation
        npc.modify_relation_with_pc("pc1", 10)
        assert npc.get_relation_with_pc("pc1") == 10  # Max 10
        
        npc.modify_relation_with_pc("pc1", -15)
        assert npc.get_relation_with_pc("pc1") == -5  # Min -10
    
    def test_npc_relation_description(self):
        """Test de la description des relations"""
        npc = NonPlayerCharacter(
            id="test_npc",
            name="Test NPC",
            role="tavernier"
        )
        
        # Test différentes relations
        npc.relations_with_pcs["pc1"] = 8
        assert npc.get_relation_description("pc1") == "Très amical"
        
        npc.relations_with_pcs["pc2"] = 5
        assert npc.get_relation_description("pc2") == "Amical"
        
        npc.relations_with_pcs["pc3"] = 0
        assert npc.get_relation_description("pc3") == "Neutre"
        
        npc.relations_with_pcs["pc4"] = -5
        assert npc.get_relation_description("pc4") == "Hostile"
    
    def test_character_manager_methods(self):
        """Test des méthodes du gestionnaire"""
        # Créer un personnage
        pc = self.character_manager.create_player_character(
            name="Test Hero",
            race=Race.HUMAN,
            class_=CharacterClass.WARRIOR,
            attributes={Attribute.STRENGTH: 15}
        )
        
        # Test récupération
        retrieved_pc = self.character_manager.get_character(pc.id)
        assert retrieved_pc is not None
        assert retrieved_pc.name == "Test Hero"
        
        # Test liste des personnages
        all_pcs = self.character_manager.get_all_pcs()
        assert len(all_pcs) == 1
        assert all_pcs[0].name == "Test Hero"
        
        # Test suppression
        success = self.character_manager.remove_character(pc.id)
        assert success == True
        
        # Vérifier suppression
        retrieved_pc = self.character_manager.get_character(pc.id)
        assert retrieved_pc is None


if __name__ == "__main__":
    pytest.main([__file__])
