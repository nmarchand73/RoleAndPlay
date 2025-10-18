"""
Gestionnaire de sessions de jeu
Interface haute niveau pour la gestion des sessions
"""

import uuid
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
import json
from pathlib import Path

from .database import DatabaseManager, GameSession, Message, Character, NPC, Quest
from mechanics.character_manager import CharacterManager, PlayerCharacter, NonPlayerCharacter
from knowledge.lore_database import LoreDatabase


@dataclass
class SessionState:
    """État d'une session de jeu"""
    session_id: str
    campaign_name: str
    current_location: str
    current_scene: str
    story_context: str
    world_state: Dict[str, Any]
    active_characters: List[Dict[str, Any]]
    present_npcs: List[Dict[str, Any]]
    recent_events: List[str]
    quest_log: List[Dict[str, Any]]


class SessionManager:
    """Gestionnaire de sessions de jeu"""
    
    def __init__(self):
        self.db_manager = DatabaseManager()
        self.character_manager = CharacterManager()
        self.lore_database = LoreDatabase()
        self.auto_save_frequency = 5  # Sauvegarde toutes les 5 interactions
        self.interaction_count = 0
    
    def create_session(self, campaign_name: str, initial_location: str = "Capitale Royale") -> str:
        """Crée une nouvelle session de jeu"""
        session_id = str(uuid.uuid4())
        now = datetime.now()
        
        # Créer la session en base
        session = GameSession(
            session_id=session_id,
            campaign_name=campaign_name,
            created_at=now,
            last_played=now,
            story_context=f"Nouvelle campagne: {campaign_name}",
            current_location=initial_location,
            current_scene="Introduction",
            world_state={
                "day": 1,
                "weather": "Ensoleillé",
                "time": "Matin",
                "events": []
            },
            is_active=True
        )
        
        if self.db_manager.create_session(session):
            return session_id
        else:
            raise Exception("Erreur lors de la création de la session")
    
    def load_session(self, session_id: str) -> Optional[SessionState]:
        """Charge une session existante"""
        session = self.db_manager.get_session(session_id)
        if not session:
            return None
        
        # Charger les personnages
        characters = self.db_manager.get_session_characters(session_id)
        active_characters = []
        for char in characters:
            active_characters.append({
                "id": char.character_id,
                "name": char.name,
                "race": char.race,
                "class": char.class_,
                "level": char.level,
                "hp_current": char.hp_current,
                "hp_max": char.hp_max,
                "attributes": char.attributes,
                "inventory": char.inventory,
                "equipment": char.equipment,
                "relationships": char.relationships
            })
        
        # Charger les PNJ
        npcs = self.db_manager.get_session_npcs(session_id)
        present_npcs = []
        for npc in npcs:
            present_npcs.append({
                "id": npc.npc_id,
                "name": npc.name,
                "role": npc.role,
                "personality_traits": npc.personality_traits,
                "voice_style": npc.voice_style,
                "motivations": npc.motivations,
                "relations_with_pcs": npc.relations_with_pcs,
                "knowledge": npc.knowledge,
                "location": npc.location
            })
        
        # Charger les messages récents
        messages = self.db_manager.get_session_messages(session_id, limit=10)
        recent_events = [msg.content for msg in messages if msg.role == "assistant"]
        
        return SessionState(
            session_id=session_id,
            campaign_name=session.campaign_name,
            current_location=session.current_location,
            current_scene=session.current_scene,
            story_context=session.story_context,
            world_state=session.world_state,
            active_characters=active_characters,
            present_npcs=present_npcs,
            recent_events=recent_events,
            quest_log=[]
        )
    
    def save_session(self, session_state: SessionState) -> bool:
        """Sauvegarde l'état d'une session"""
        session = GameSession(
            session_id=session_state.session_id,
            campaign_name=session_state.campaign_name,
            created_at=datetime.now(),  # Sera mis à jour par la DB
            last_played=datetime.now(),
            story_context=session_state.story_context,
            current_location=session_state.current_location,
            current_scene=session_state.current_scene,
            world_state=session_state.world_state,
            is_active=True
        )
        
        return self.db_manager.update_session(session)
    
    def add_message(self, session_id: str, role: str, content: str, metadata: Dict[str, Any] = None) -> bool:
        """Ajoute un message à une session"""
        message = Message(
            message_id=str(uuid.uuid4()),
            session_id=session_id,
            role=role,
            content=content,
            timestamp=datetime.now(),
            metadata=metadata or {}
        )
        
        success = self.db_manager.add_message(message)
        
        if success:
            self.interaction_count += 1
            # Auto-save si nécessaire
            if self.interaction_count % self.auto_save_frequency == 0:
                self._auto_save(session_id)
        
        return success
    
    def add_character(self, session_id: str, character_data: Dict[str, Any]) -> bool:
        """Ajoute un personnage à une session"""
        character = Character(
            character_id=str(uuid.uuid4()),
            session_id=session_id,
            name=character_data["name"],
            race=character_data["race"],
            class_=character_data["class"],
            level=character_data.get("level", 1),
            attributes=character_data.get("attributes", {}),
            hp_current=character_data.get("hp_current", 0),
            hp_max=character_data.get("hp_max", 0),
            inventory=character_data.get("inventory", []),
            equipment=character_data.get("equipment", {}),
            relationships=character_data.get("relationships", {}),
            created_at=datetime.now()
        )
        
        return self.db_manager.add_character(character)
    
    def add_npc(self, session_id: str, npc_data: Dict[str, Any]) -> bool:
        """Ajoute un PNJ à une session"""
        npc = NPC(
            npc_id=str(uuid.uuid4()),
            session_id=session_id,
            name=npc_data["name"],
            role=npc_data["role"],
            personality_traits=npc_data.get("personality_traits", []),
            voice_style=npc_data.get("voice_style", ""),
            motivations=npc_data.get("motivations", []),
            relations_with_pcs=npc_data.get("relations_with_pcs", {}),
            knowledge=npc_data.get("knowledge", []),
            location=npc_data.get("location", ""),
            created_at=datetime.now()
        )
        
        return self.db_manager.add_npc(npc)
    
    def get_session_history(self, session_id: str, limit: Optional[int] = None) -> List[Message]:
        """Récupère l'historique d'une session"""
        return self.db_manager.get_session_messages(session_id, limit)
    
    def get_all_sessions(self) -> List[GameSession]:
        """Retourne toutes les sessions"""
        return self.db_manager.get_all_sessions()
    
    def delete_session(self, session_id: str) -> bool:
        """Supprime une session"""
        return self.db_manager.delete_session(session_id)
    
    def export_session(self, session_id: str, export_path: str) -> bool:
        """Exporte une session vers un fichier JSON"""
        try:
            session_state = self.load_session(session_id)
            if not session_state:
                return False
            
            export_data = {
                "session_info": {
                    "session_id": session_state.session_id,
                    "campaign_name": session_state.campaign_name,
                    "current_location": session_state.current_location,
                    "current_scene": session_state.current_scene,
                    "story_context": session_state.story_context,
                    "world_state": session_state.world_state
                },
                "characters": session_state.active_characters,
                "npcs": session_state.present_npcs,
                "recent_events": session_state.recent_events,
                "quest_log": session_state.quest_log,
                "export_date": datetime.now().isoformat()
            }
            
            with open(export_path, 'w', encoding='utf-8') as f:
                json.dump(export_data, f, indent=2, ensure_ascii=False)
            
            return True
        except Exception as e:
            print(f"Erreur export session: {e}")
            return False
    
    def import_session(self, import_path: str) -> Optional[str]:
        """Importe une session depuis un fichier JSON"""
        try:
            with open(import_path, 'r', encoding='utf-8') as f:
                import_data = json.load(f)
            
            session_info = import_data["session_info"]
            session_id = self.create_session(
                campaign_name=session_info["campaign_name"],
                initial_location=session_info["current_location"]
            )
            
            # Mettre à jour l'état de la session
            session_state = self.load_session(session_id)
            if session_state:
                session_state.story_context = session_info["story_context"]
                session_state.world_state = session_info["world_state"]
                session_state.current_scene = session_info["current_scene"]
                
                # Ajouter les personnages
                for char_data in import_data.get("characters", []):
                    self.add_character(session_id, char_data)
                
                # Ajouter les PNJ
                for npc_data in import_data.get("npcs", []):
                    self.add_npc(session_id, npc_data)
                
                # Sauvegarder l'état final
                self.save_session(session_state)
                
                return session_id
            
        except Exception as e:
            print(f"Erreur import session: {e}")
        
        return None
    
    def _auto_save(self, session_id: str):
        """Sauvegarde automatique d'une session"""
        try:
            session_state = self.load_session(session_id)
            if session_state:
                self.save_session(session_state)
        except Exception as e:
            print(f"Erreur auto-save: {e}")
    
    def get_session_summary(self, session_id: str) -> str:
        """Génère un résumé d'une session"""
        session_state = self.load_session(session_id)
        if not session_state:
            return "Session non trouvée"
        
        summary = f"Session: {session_state.campaign_name}\n"
        summary += f"Lieu actuel: {session_state.current_location}\n"
        summary += f"Scène: {session_state.current_scene}\n"
        summary += f"Personnages: {len(session_state.active_characters)}\n"
        summary += f"PNJ présents: {len(session_state.present_npcs)}\n"
        summary += f"Contexte: {session_state.story_context}\n"
        
        return summary
    
    def update_world_state(self, session_id: str, key: str, value: Any) -> bool:
        """Met à jour l'état du monde"""
        session_state = self.load_session(session_id)
        if session_state:
            session_state.world_state[key] = value
            return self.save_session(session_state)
        return False
    
    def add_world_event(self, session_id: str, event: str) -> bool:
        """Ajoute un événement à l'état du monde"""
        session_state = self.load_session(session_id)
        if session_state:
            if "events" not in session_state.world_state:
                session_state.world_state["events"] = []
            session_state.world_state["events"].append({
                "event": event,
                "timestamp": datetime.now().isoformat()
            })
            return self.save_session(session_state)
        return False


# Instance globale du gestionnaire de sessions
session_manager = SessionManager()
