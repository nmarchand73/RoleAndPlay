"""
Orchestrateur principal du Maître de Jeu
Coordonne tous les composants pour gérer une session de jeu
"""

import json
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from dataclasses import dataclass

from .llm_client import get_llm_client, LLMResponse
from .prompt_templates import PromptTemplates, GameContext
from mechanics.dice_system import dice_system, DifficultyCheck
from mechanics.character_manager import CharacterManager, PlayerCharacter, NonPlayerCharacter
from knowledge.rules_engine import rules_engine
from knowledge.lore_database import lore_database
from storage.session_manager import session_manager, SessionState
from mechanics.encounter_generator import encounter_generator


@dataclass
class GameMasterResponse:
    """Réponse du Maître de Jeu"""
    narrative: str
    actions: List[Dict[str, Any]]
    scene_data: Dict[str, Any]
    dice_rolls: List[Dict[str, Any]]
    npc_updates: List[Dict[str, Any]]
    world_updates: List[Dict[str, Any]]


class GameMaster:
    """Maître de Jeu principal"""
    
    def __init__(self):
        self.llm_client = get_llm_client()
        self.prompt_templates = PromptTemplates()
        self.character_manager = CharacterManager()
        self.session_manager = session_manager
        self.encounter_generator = encounter_generator
        self.rules_engine = rules_engine
        self.lore_database = lore_database
        
        # État de la session actuelle
        self.current_session_id: Optional[str] = None
        self.current_session_state: Optional[SessionState] = None
    
    def start_session(self, campaign_name: str, initial_location: str = "Capitale Royale") -> str:
        """Démarre une nouvelle session"""
        session_id = self.session_manager.create_session(campaign_name, initial_location)
        self.current_session_id = session_id
        self.current_session_state = self.session_manager.load_session(session_id)
        
        # Générer une introduction
        introduction = self._generate_session_introduction(campaign_name, initial_location)
        
        # Ajouter le message d'introduction
        self.session_manager.add_message(
            session_id, 
            "assistant", 
            introduction,
            {"type": "session_start", "location": initial_location}
        )
        
        return session_id
    
    def load_session(self, session_id: str) -> bool:
        """Charge une session existante"""
        session_state = self.session_manager.load_session(session_id)
        if session_state:
            self.current_session_id = session_id
            self.current_session_state = session_state
            return True
        return False
    
    def process_player_input(self, user_input: str) -> GameMasterResponse:
        """Traite l'input du joueur et retourne la réponse du MJ"""
        if not self.current_session_state:
            raise Exception("Aucune session active")
        
        # Détecter les intentions du joueur
        intentions = self._detect_intentions(user_input)
        
        # Construire le contexte de jeu
        game_context = self._build_game_context()
        
        # Créer le prompt pour le LLM
        messages = self.prompt_templates.create_game_master_prompt(user_input, game_context)
        
        # Appeler le LLM
        try:
            response = self.llm_client.chat_completion(messages, self.prompt_templates.system_prompt)
            structured_response = self.llm_client.parse_structured_response(response.content)
        except Exception as e:
            # Fallback en cas d'erreur LLM
            structured_response = {
                "narrative": f"Je comprends que vous voulez {user_input}. Que souhaitez-vous faire exactement ?",
                "actions": [],
                "scene_data": {}
            }
        
        # Traiter les actions système
        dice_rolls = []
        npc_updates = []
        world_updates = []
        
        for action in structured_response.get("actions", []):
            if action["type"] == "dice_roll":
                dice_result = self._handle_dice_roll(action)
                if dice_result:
                    dice_rolls.append(dice_result)
            elif action["type"] == "update_npc":
                npc_update = self._handle_npc_update(action)
                if npc_update:
                    npc_updates.append(npc_update)
            elif action["type"] == "update_world":
                world_update = self._handle_world_update(action)
                if world_update:
                    world_updates.append(world_update)
        
        # Créer la réponse du MJ
        gm_response = GameMasterResponse(
            narrative=structured_response.get("narrative", ""),
            actions=structured_response.get("actions", []),
            scene_data=structured_response.get("scene_data", {}),
            dice_rolls=dice_rolls,
            npc_updates=npc_updates,
            world_updates=world_updates
        )
        
        # Sauvegarder les messages
        self._save_interaction(user_input, gm_response)
        
        return gm_response
    
    def add_character(self, character_data: Dict[str, Any]) -> bool:
        """Ajoute un personnage à la session"""
        if not self.current_session_id:
            return False
        
        return self.session_manager.add_character(self.current_session_id, character_data)
    
    def add_npc(self, npc_data: Dict[str, Any]) -> bool:
        """Ajoute un PNJ à la session"""
        if not self.current_session_id:
            return False
        
        return self.session_manager.add_npc(self.current_session_id, npc_data)
    
    def roll_dice(self, formula: str, reason: str = "") -> Dict[str, Any]:
        """Lance des dés manuellement"""
        try:
            roll_result = dice_system.roll_dice(formula)
            return {
                "formula": formula,
                "rolls": roll_result.rolls,
                "modifier": roll_result.modifier,
                "total": roll_result.total,
                "is_critical_success": roll_result.is_critical_success,
                "is_critical_failure": roll_result.is_critical_failure,
                "reason": reason
            }
        except Exception as e:
            return {"error": str(e)}
    
    def get_session_state(self) -> Optional[SessionState]:
        """Retourne l'état actuel de la session"""
        return self.current_session_state
    
    def save_session(self) -> bool:
        """Sauvegarde la session actuelle"""
        if self.current_session_state:
            return self.session_manager.save_session(self.current_session_state)
        return False
    
    def _detect_intentions(self, user_input: str) -> List[str]:
        """Détecte les intentions du joueur"""
        intentions = []
        input_lower = user_input.lower()
        
        # Détecter les actions de combat
        combat_keywords = ["attaque", "combat", "frappe", "tire", "lance", "sorts"]
        if any(keyword in input_lower for keyword in combat_keywords):
            intentions.append("combat")
        
        # Détecter les actions sociales
        social_keywords = ["parle", "discute", "demande", "négocie", "persuade", "intimide"]
        if any(keyword in input_lower for keyword in social_keywords):
            intentions.append("social")
        
        # Détecter les actions d'exploration
        exploration_keywords = ["explore", "cherche", "examine", "fouille", "regarde"]
        if any(keyword in input_lower for keyword in exploration_keywords):
            intentions.append("exploration")
        
        # Détecter les actions de magie
        magic_keywords = ["sorts", "magie", "incantation", "enchantement"]
        if any(keyword in input_lower for keyword in magic_keywords):
            intentions.append("magic")
        
        return intentions
    
    def _build_game_context(self) -> GameContext:
        """Construit le contexte de jeu pour le LLM"""
        if not self.current_session_state:
            raise Exception("Aucune session active")
        
        return GameContext(
            session_id=self.current_session_state.session_id,
            campaign_name=self.current_session_state.campaign_name,
            current_location=self.current_session_state.current_location,
            current_scene=self.current_session_state.current_scene,
            story_context=self.current_session_state.story_context,
            active_characters=self.current_session_state.active_characters,
            present_npcs=self.current_session_state.present_npcs,
            recent_events=self.current_session_state.recent_events,
            world_state=self.current_session_state.world_state
        )
    
    def _handle_dice_roll(self, action: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Gère un jet de dés demandé par le LLM"""
        try:
            # Construire la formule de dés
            formula = action.get("formula", "1d20")
            if "modifier" in action:
                formula += f"+{action['modifier']}"
            
            # Lancer les dés
            roll_result = dice_system.roll_dice(formula)
            
            # Vérifier contre la difficulté si spécifiée
            dc = action.get("dc")
            if dc:
                success = roll_result.total >= dc
                return {
                    "formula": formula,
                    "rolls": roll_result.rolls,
                    "modifier": roll_result.modifier,
                    "total": roll_result.total,
                    "dc": dc,
                    "success": success,
                    "reason": action.get("reason", ""),
                    "is_critical_success": roll_result.is_critical_success,
                    "is_critical_failure": roll_result.is_critical_failure
                }
            else:
                return {
                    "formula": formula,
                    "rolls": roll_result.rolls,
                    "modifier": roll_result.modifier,
                    "total": roll_result.total,
                    "reason": action.get("reason", ""),
                    "is_critical_success": roll_result.is_critical_success,
                    "is_critical_failure": roll_result.is_critical_failure
                }
        except Exception as e:
            return {"error": f"Erreur jet de dés: {str(e)}"}
    
    def _handle_npc_update(self, action: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Gère une mise à jour de PNJ"""
        npc_id = action.get("npc_id")
        if not npc_id:
            return None
        
        # Mettre à jour la relation si spécifiée
        relation_change = action.get("relation")
        if relation_change is not None:
            # Logique de mise à jour des relations
            return {
                "npc_id": npc_id,
                "relation_change": relation_change,
                "new_relation": "updated"
            }
        
        return None
    
    def _handle_world_update(self, action: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Gère une mise à jour du monde"""
        key = action.get("key")
        value = action.get("value")
        
        if key and value is not None:
            # Mettre à jour l'état du monde
            if self.current_session_state:
                self.current_session_state.world_state[key] = value
                return {
                    "key": key,
                    "value": value,
                    "updated": True
                }
        
        return None
    
    def _save_interaction(self, user_input: str, gm_response: GameMasterResponse):
        """Sauvegarde l'interaction dans la session"""
        if not self.current_session_id:
            return
        
        # Sauvegarder l'input du joueur
        self.session_manager.add_message(
            self.current_session_id,
            "user",
            user_input,
            {"timestamp": datetime.now().isoformat()}
        )
        
        # Sauvegarder la réponse du MJ
        self.session_manager.add_message(
            self.current_session_id,
            "assistant",
            gm_response.narrative,
            {
                "actions": gm_response.actions,
                "dice_rolls": gm_response.dice_rolls,
                "npc_updates": gm_response.npc_updates,
                "world_updates": gm_response.world_updates,
                "timestamp": datetime.now().isoformat()
            }
        )
        
        # Mettre à jour l'état de la session
        if self.current_session_state:
            # Mettre à jour la scène si nécessaire
            if gm_response.scene_data:
                if "location" in gm_response.scene_data:
                    self.current_session_state.current_location = gm_response.scene_data["location"]
                if "scene" in gm_response.scene_data:
                    self.current_session_state.current_scene = gm_response.scene_data["scene"]
            
            # Ajouter aux événements récents
            self.current_session_state.recent_events.append(gm_response.narrative)
            if len(self.current_session_state.recent_events) > 10:
                self.current_session_state.recent_events = self.current_session_state.recent_events[-10:]
            
            # Sauvegarder l'état
            self.session_manager.save_session(self.current_session_state)
    
    def _generate_session_introduction(self, campaign_name: str, location: str) -> str:
        """Génère une introduction pour une nouvelle session"""
        # Obtenir le contexte du monde
        world_context = self.lore_database.get_world_context()
        
        # Générer une introduction immersive
        introduction = f"""Bienvenue dans l'univers de Pangée, {campaign_name} !

{world_context}

Vous vous trouvez actuellement à {location}. L'air est chargé de mystère et d'aventure. Des rumeurs circulent sur les conflits qui secouent le continent, et des opportunités s'offrent à ceux qui osent les saisir.

Que souhaitez-vous faire pour commencer votre aventure ?"""
        
        return introduction
    
    def generate_encounter(self, location: str = None, difficulty: str = "medium") -> Optional[Dict[str, Any]]:
        """Génère une rencontre pour la session actuelle"""
        if not self.current_session_state:
            return None
        
        target_location = location or self.current_session_state.current_location
        encounter = self.encounter_generator.generate_encounter(target_location, difficulty)
        
        if encounter:
            # Ajouter les PNJ de la rencontre à la session
            for participant in encounter.participants:
                npc_data = {
                    "name": participant["name"],
                    "role": participant["role"],
                    "personality_traits": participant["personality_traits"],
                    "voice_style": participant["voice_style"],
                    "motivations": participant["motivations"],
                    "knowledge": participant["knowledge"],
                    "location": target_location
                }
                self.add_npc(npc_data)
            
            return {
                "encounter_id": encounter.encounter_id,
                "title": encounter.title,
                "description": encounter.description,
                "location": encounter.location,
                "difficulty": encounter.difficulty,
                "participants": encounter.participants,
                "rewards": encounter.rewards,
                "consequences": encounter.consequences
            }
        
        return None
    
    def get_session_summary(self) -> str:
        """Retourne un résumé de la session actuelle"""
        if not self.current_session_state:
            return "Aucune session active"
        
        return self.session_manager.get_session_summary(self.current_session_state.session_id)


# Instance globale du Maître de Jeu
game_master = GameMaster()
