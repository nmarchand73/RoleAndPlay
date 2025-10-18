"""
Tests d'intégration pour le Maître de Jeu
"""

import pytest
import sys
import os
from unittest.mock import Mock, patch

# Ajouter le répertoire src au path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))

from src.core.game_master import GameMaster, GameMasterResponse


class TestGameMaster:
    """Tests pour le Maître de Jeu"""
    
    def setup_method(self):
        """Configuration avant chaque test"""
        self.game_master = GameMaster()
    
    def test_start_session(self):
        """Test de démarrage d'une session"""
        session_id = self.game_master.start_session("Test Campaign")
        
        assert session_id is not None
        assert self.game_master.current_session_id == session_id
        assert self.game_master.current_session_state is not None
        assert self.game_master.current_session_state.campaign_name == "Test Campaign"
    
    def test_load_session(self):
        """Test de chargement d'une session"""
        # Créer une session
        session_id = self.game_master.start_session("Test Campaign")
        
        # Créer un nouveau GameMaster et charger la session
        new_gm = GameMaster()
        success = new_gm.load_session(session_id)
        
        assert success == True
        assert new_gm.current_session_id == session_id
        assert new_gm.current_session_state is not None
    
    def test_roll_dice(self):
        """Test du lancement de dés manuel"""
        result = self.game_master.roll_dice("1d20", "Test roll")
        
        assert "formula" in result
        assert "total" in result
        assert "rolls" in result
        assert result["formula"] == "1d20"
        assert result["reason"] == "Test roll"
        assert 1 <= result["total"] <= 20
    
    def test_roll_dice_invalid_formula(self):
        """Test du lancement de dés avec formule invalide"""
        result = self.game_master.roll_dice("invalid", "Test roll")
        
        assert "error" in result
        assert "invalid" in result["error"].lower()
    
    @patch('core.game_master.get_llm_client')
    def test_process_player_input(self, mock_llm_client):
        """Test du traitement de l'input du joueur"""
        # Mock du client LLM
        mock_response = Mock()
        mock_response.content = '{"narrative": "Test response", "actions": [], "scene_data": {}}'
        mock_llm_client.return_value.chat_completion.return_value = mock_response
        mock_llm_client.return_value.parse_structured_response.return_value = {
            "narrative": "Test response",
            "actions": [],
            "scene_data": {}
        }
        
        # Démarrer une session
        session_id = self.game_master.start_session("Test Campaign")
        
        # Traiter un input
        response = self.game_master.process_player_input("Je regarde autour de moi")
        
        assert isinstance(response, GameMasterResponse)
        assert response.narrative == "Test response"
        assert response.actions == []
        assert response.scene_data == {}
    
    def test_add_character(self):
        """Test d'ajout d'un personnage"""
        # Démarrer une session
        session_id = self.game_master.start_session("Test Campaign")
        
        # Données du personnage
        character_data = {
            "name": "Test Hero",
            "race": "Humain",
            "class": "Guerrier",
            "level": 1,
            "attributes": {"Force": 15, "Dextérité": 14},
            "hp_current": 20,
            "hp_max": 20,
            "inventory": [],
            "equipment": {},
            "relationships": {}
        }
        
        # Ajouter le personnage
        success = self.game_master.add_character(character_data)
        
        assert success == True
    
    def test_add_npc(self):
        """Test d'ajout d'un PNJ"""
        # Démarrer une session
        session_id = self.game_master.start_session("Test Campaign")
        
        # Données du PNJ
        npc_data = {
            "name": "Test NPC",
            "role": "tavernier",
            "personality_traits": ["Bourru", "Honnête"],
            "voice_style": "Voix rauque",
            "motivations": ["Protéger ses clients"],
            "knowledge": ["Rumeurs locales"],
            "location": "Capitale Royale"
        }
        
        # Ajouter le PNJ
        success = self.game_master.add_npc(npc_data)
        
        assert success == True
    
    def test_get_session_state(self):
        """Test de récupération de l'état de session"""
        # Démarrer une session
        session_id = self.game_master.start_session("Test Campaign")
        
        # Récupérer l'état
        state = self.game_master.get_session_state()
        
        assert state is not None
        assert state.session_id == session_id
        assert state.campaign_name == "Test Campaign"
    
    def test_save_session(self):
        """Test de sauvegarde de session"""
        # Démarrer une session
        session_id = self.game_master.start_session("Test Campaign")
        
        # Sauvegarder
        success = self.game_master.save_session()
        
        assert success == True
    
    def test_generate_encounter(self):
        """Test de génération de rencontre"""
        # Démarrer une session
        session_id = self.game_master.start_session("Test Campaign")
        
        # Générer une rencontre
        encounter = self.game_master.generate_encounter("taverne", "medium")
        
        if encounter:  # Peut être None si pas de template disponible
            assert "encounter_id" in encounter
            assert "title" in encounter
            assert "description" in encounter
            assert "location" in encounter
            assert "difficulty" in encounter
    
    def test_get_session_summary(self):
        """Test de génération du résumé de session"""
        # Démarrer une session
        session_id = self.game_master.start_session("Test Campaign")
        
        # Obtenir le résumé
        summary = self.game_master.get_session_summary()
        
        assert isinstance(summary, str)
        assert "Test Campaign" in summary
        assert "Session:" in summary
    
    def test_detect_intentions(self):
        """Test de détection des intentions"""
        # Test intention de combat
        intentions = self.game_master._detect_intentions("J'attaque le gobelin")
        assert "combat" in intentions
        
        # Test intention sociale
        intentions = self.game_master._detect_intentions("Je parle au tavernier")
        assert "social" in intentions
        
        # Test intention d'exploration
        intentions = self.game_master._detect_intentions("J'explore la pièce")
        assert "exploration" in intentions
        
        # Test intention de magie
        intentions = self.game_master._detect_intentions("Je lance un sort")
        assert "magic" in intentions
    
    def test_build_game_context(self):
        """Test de construction du contexte de jeu"""
        # Démarrer une session
        session_id = self.game_master.start_session("Test Campaign")
        
        # Construire le contexte
        context = self.game_master._build_game_context()
        
        assert context.session_id == session_id
        assert context.campaign_name == "Test Campaign"
        assert context.current_location is not None
        assert context.current_scene is not None
    
    def test_handle_dice_roll(self):
        """Test de gestion des jets de dés"""
        # Démarrer une session
        session_id = self.game_master.start_session("Test Campaign")
        
        # Action de jet de dés
        action = {
            "type": "dice_roll",
            "formula": "1d20",
            "dc": 15,
            "reason": "Test roll"
        }
        
        result = self.game_master._handle_dice_roll(action)
        
        assert result is not None
        assert "formula" in result
        assert "total" in result
        assert "dc" in result
        assert "success" in result
        assert result["dc"] == 15
    
    def test_handle_npc_update(self):
        """Test de gestion des mises à jour de PNJ"""
        # Démarrer une session
        session_id = self.game_master.start_session("Test Campaign")
        
        # Action de mise à jour PNJ
        action = {
            "type": "update_npc",
            "npc_id": "test_npc",
            "relation": 5
        }
        
        result = self.game_master._handle_npc_update(action)
        
        assert result is not None
        assert result["npc_id"] == "test_npc"
        assert result["relation_change"] == 5
    
    def test_handle_world_update(self):
        """Test de gestion des mises à jour du monde"""
        # Démarrer une session
        session_id = self.game_master.start_session("Test Campaign")
        
        # Action de mise à jour du monde
        action = {
            "type": "update_world",
            "key": "weather",
            "value": "Pluvieux"
        }
        
        result = self.game_master._handle_world_update(action)
        
        assert result is not None
        assert result["key"] == "weather"
        assert result["value"] == "Pluvieux"
        assert result["updated"] == True


if __name__ == "__main__":
    pytest.main([__file__])
