"""
Modèles de base de données pour les sessions de jeu
SQLite avec SQLAlchemy pour la persistance
"""

import sqlite3
from datetime import datetime
from typing import Dict, List, Any, Optional
from dataclasses import dataclass, asdict
import json
from pathlib import Path


@dataclass
class GameSession:
    """Session de jeu"""
    session_id: str
    campaign_name: str
    created_at: datetime
    last_played: datetime
    story_context: str
    current_location: str
    current_scene: str
    world_state: Dict[str, Any]
    is_active: bool = True


@dataclass
class Message:
    """Message dans une session"""
    message_id: str
    session_id: str
    role: str  # 'user', 'assistant', 'system'
    content: str
    timestamp: datetime
    metadata: Dict[str, Any] = None


@dataclass
class Character:
    """Personnage dans une session"""
    character_id: str
    session_id: str
    name: str
    race: str
    class_: str
    level: int
    attributes: Dict[str, int]
    hp_current: int
    hp_max: int
    inventory: List[Dict[str, Any]]
    equipment: Dict[str, Any]
    relationships: Dict[str, int]
    created_at: datetime


@dataclass
class NPC:
    """PNJ dans une session"""
    npc_id: str
    session_id: str
    name: str
    role: str
    personality_traits: List[str]
    voice_style: str
    motivations: List[str]
    relations_with_pcs: Dict[str, int]
    knowledge: List[str]
    location: str
    created_at: datetime


@dataclass
class Quest:
    """Quête dans une session"""
    quest_id: str
    session_id: str
    title: str
    description: str
    status: str  # 'active', 'completed', 'failed'
    rewards: List[str]
    created_at: datetime


class DatabaseManager:
    """Gestionnaire de base de données"""
    
    def __init__(self, db_path: str = "data/sessions.db"):
        self.db_path = Path(db_path)
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_database()
    
    def _init_database(self):
        """Initialise la base de données avec les tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Table des sessions
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS game_sessions (
                session_id TEXT PRIMARY KEY,
                campaign_name TEXT NOT NULL,
                created_at TIMESTAMP NOT NULL,
                last_played TIMESTAMP NOT NULL,
                story_context TEXT,
                current_location TEXT,
                current_scene TEXT,
                world_state TEXT,
                is_active BOOLEAN DEFAULT 1
            )
        ''')
        
        # Table des messages
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS messages (
                message_id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                role TEXT NOT NULL,
                content TEXT NOT NULL,
                timestamp TIMESTAMP NOT NULL,
                metadata TEXT,
                FOREIGN KEY (session_id) REFERENCES game_sessions (session_id)
            )
        ''')
        
        # Table des personnages
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS characters (
                character_id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                name TEXT NOT NULL,
                race TEXT NOT NULL,
                class TEXT NOT NULL,
                level INTEGER NOT NULL,
                attributes TEXT NOT NULL,
                hp_current INTEGER NOT NULL,
                hp_max INTEGER NOT NULL,
                inventory TEXT,
                equipment TEXT,
                relationships TEXT,
                created_at TIMESTAMP NOT NULL,
                FOREIGN KEY (session_id) REFERENCES game_sessions (session_id)
            )
        ''')
        
        # Table des PNJ
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS npcs (
                npc_id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                name TEXT NOT NULL,
                role TEXT NOT NULL,
                personality_traits TEXT,
                voice_style TEXT,
                motivations TEXT,
                relations_with_pcs TEXT,
                knowledge TEXT,
                location TEXT,
                created_at TIMESTAMP NOT NULL,
                FOREIGN KEY (session_id) REFERENCES game_sessions (session_id)
            )
        ''')
        
        # Table des quêtes
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS quests (
                quest_id TEXT PRIMARY KEY,
                session_id TEXT NOT NULL,
                title TEXT NOT NULL,
                description TEXT NOT NULL,
                status TEXT NOT NULL,
                rewards TEXT,
                created_at TIMESTAMP NOT NULL,
                FOREIGN KEY (session_id) REFERENCES game_sessions (session_id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def create_session(self, session: GameSession) -> bool:
        """Crée une nouvelle session"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO game_sessions 
                (session_id, campaign_name, created_at, last_played, story_context, 
                 current_location, current_scene, world_state, is_active)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                session.session_id,
                session.campaign_name,
                session.created_at,
                session.last_played,
                session.story_context,
                session.current_location,
                session.current_scene,
                json.dumps(session.world_state),
                session.is_active
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Erreur création session: {e}")
            return False
    
    def get_session(self, session_id: str) -> Optional[GameSession]:
        """Récupère une session par ID"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT * FROM game_sessions WHERE session_id = ?
            ''', (session_id,))
            
            row = cursor.fetchone()
            conn.close()
            
            if row:
                return GameSession(
                    session_id=row[0],
                    campaign_name=row[1],
                    created_at=datetime.fromisoformat(row[2]),
                    last_played=datetime.fromisoformat(row[3]),
                    story_context=row[4],
                    current_location=row[5],
                    current_scene=row[6],
                    world_state=json.loads(row[7]) if row[7] else {},
                    is_active=bool(row[8])
                )
        except Exception as e:
            print(f"Erreur récupération session: {e}")
        
        return None
    
    def update_session(self, session: GameSession) -> bool:
        """Met à jour une session"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                UPDATE game_sessions SET
                campaign_name = ?, last_played = ?, story_context = ?,
                current_location = ?, current_scene = ?, world_state = ?, is_active = ?
                WHERE session_id = ?
            ''', (
                session.campaign_name,
                session.last_played,
                session.story_context,
                session.current_location,
                session.current_scene,
                json.dumps(session.world_state),
                session.is_active,
                session.session_id
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Erreur mise à jour session: {e}")
            return False
    
    def get_all_sessions(self) -> List[GameSession]:
        """Retourne toutes les sessions"""
        sessions = []
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM game_sessions ORDER BY last_played DESC')
            rows = cursor.fetchall()
            conn.close()
            
            for row in rows:
                sessions.append(GameSession(
                    session_id=row[0],
                    campaign_name=row[1],
                    created_at=datetime.fromisoformat(row[2]),
                    last_played=datetime.fromisoformat(row[3]),
                    story_context=row[4],
                    current_location=row[5],
                    current_scene=row[6],
                    world_state=json.loads(row[7]) if row[7] else {},
                    is_active=bool(row[8])
                ))
        except Exception as e:
            print(f"Erreur récupération sessions: {e}")
        
        return sessions
    
    def add_message(self, message: Message) -> bool:
        """Ajoute un message à une session"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO messages 
                (message_id, session_id, role, content, timestamp, metadata)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (
                message.message_id,
                message.session_id,
                message.role,
                message.content,
                message.timestamp,
                json.dumps(message.metadata) if message.metadata else None
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Erreur ajout message: {e}")
            return False
    
    def get_session_messages(self, session_id: str, limit: Optional[int] = None) -> List[Message]:
        """Récupère les messages d'une session"""
        messages = []
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            query = 'SELECT * FROM messages WHERE session_id = ? ORDER BY timestamp'
            params = [session_id]
            
            if limit:
                query += ' LIMIT ?'
                params.append(limit)
            
            cursor.execute(query, params)
            rows = cursor.fetchall()
            conn.close()
            
            for row in rows:
                messages.append(Message(
                    message_id=row[0],
                    session_id=row[1],
                    role=row[2],
                    content=row[3],
                    timestamp=datetime.fromisoformat(row[4]),
                    metadata=json.loads(row[5]) if row[5] else {}
                ))
        except Exception as e:
            print(f"Erreur récupération messages: {e}")
        
        return messages
    
    def add_character(self, character: Character) -> bool:
        """Ajoute un personnage à une session"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO characters 
                (character_id, session_id, name, race, class, level, attributes,
                 hp_current, hp_max, inventory, equipment, relationships, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                character.character_id,
                character.session_id,
                character.name,
                character.race,
                character.class_,
                character.level,
                json.dumps(character.attributes),
                character.hp_current,
                character.hp_max,
                json.dumps(character.inventory),
                json.dumps(character.equipment),
                json.dumps(character.relationships),
                character.created_at
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Erreur ajout personnage: {e}")
            return False
    
    def get_session_characters(self, session_id: str) -> List[Character]:
        """Récupère les personnages d'une session"""
        characters = []
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM characters WHERE session_id = ?', (session_id,))
            rows = cursor.fetchall()
            conn.close()
            
            for row in rows:
                characters.append(Character(
                    character_id=row[0],
                    session_id=row[1],
                    name=row[2],
                    race=row[3],
                    class_=row[4],
                    level=row[5],
                    attributes=json.loads(row[6]),
                    hp_current=row[7],
                    hp_max=row[8],
                    inventory=json.loads(row[9]) if row[9] else [],
                    equipment=json.loads(row[10]) if row[10] else {},
                    relationships=json.loads(row[11]) if row[11] else {},
                    created_at=datetime.fromisoformat(row[12])
                ))
        except Exception as e:
            print(f"Erreur récupération personnages: {e}")
        
        return characters
    
    def add_npc(self, npc: NPC) -> bool:
        """Ajoute un PNJ à une session"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('''
                INSERT INTO npcs 
                (npc_id, session_id, name, role, personality_traits, voice_style,
                 motivations, relations_with_pcs, knowledge, location, created_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            ''', (
                npc.npc_id,
                npc.session_id,
                npc.name,
                npc.role,
                json.dumps(npc.personality_traits),
                npc.voice_style,
                json.dumps(npc.motivations),
                json.dumps(npc.relations_with_pcs),
                json.dumps(npc.knowledge),
                npc.location,
                npc.created_at
            ))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Erreur ajout PNJ: {e}")
            return False
    
    def get_session_npcs(self, session_id: str) -> List[NPC]:
        """Récupère les PNJ d'une session"""
        npcs = []
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            cursor.execute('SELECT * FROM npcs WHERE session_id = ?', (session_id,))
            rows = cursor.fetchall()
            conn.close()
            
            for row in rows:
                npcs.append(NPC(
                    npc_id=row[0],
                    session_id=row[1],
                    name=row[2],
                    role=row[3],
                    personality_traits=json.loads(row[4]) if row[4] else [],
                    voice_style=row[5],
                    motivations=json.loads(row[6]) if row[6] else [],
                    relations_with_pcs=json.loads(row[7]) if row[7] else {},
                    knowledge=json.loads(row[8]) if row[8] else [],
                    location=row[9],
                    created_at=datetime.fromisoformat(row[10])
                ))
        except Exception as e:
            print(f"Erreur récupération PNJ: {e}")
        
        return npcs
    
    def delete_session(self, session_id: str) -> bool:
        """Supprime une session et toutes ses données"""
        try:
            conn = sqlite3.connect(self.db_path)
            cursor = conn.cursor()
            
            # Supprimer dans l'ordre (contraintes de clés étrangères)
            cursor.execute('DELETE FROM messages WHERE session_id = ?', (session_id,))
            cursor.execute('DELETE FROM characters WHERE session_id = ?', (session_id,))
            cursor.execute('DELETE FROM npcs WHERE session_id = ?', (session_id,))
            cursor.execute('DELETE FROM quests WHERE session_id = ?', (session_id,))
            cursor.execute('DELETE FROM game_sessions WHERE session_id = ?', (session_id,))
            
            conn.commit()
            conn.close()
            return True
        except Exception as e:
            print(f"Erreur suppression session: {e}")
            return False


# Instance globale du gestionnaire de base de données
db_manager = DatabaseManager()
