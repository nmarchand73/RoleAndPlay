"""
Configuration des tests
Fixtures et utilitaires partagés
"""

import pytest
import tempfile
import os
import sys
from pathlib import Path

# Ajouter le répertoire src au path
sys.path.append(os.path.join(os.path.dirname(__file__), '..', 'src'))


@pytest.fixture
def temp_db():
    """Fixture pour une base de données temporaire"""
    with tempfile.NamedTemporaryFile(suffix='.db', delete=False) as tmp:
        db_path = tmp.name
    
    yield db_path
    
    # Nettoyage
    if os.path.exists(db_path):
        os.unlink(db_path)


@pytest.fixture
def temp_data_dir():
    """Fixture pour un répertoire de données temporaire"""
    with tempfile.TemporaryDirectory() as tmp_dir:
        # Créer la structure de dossiers
        data_dir = Path(tmp_dir) / "data"
        data_dir.mkdir()
        (data_dir / "rules").mkdir()
        (data_dir / "lore").mkdir()
        (data_dir / "sessions").mkdir()
        
        yield str(data_dir)


@pytest.fixture
def sample_character_data():
    """Fixture pour des données de personnage d'exemple"""
    return {
        "name": "Test Hero",
        "race": "Humain",
        "class": "Guerrier",
        "level": 1,
        "attributes": {
            "Force": 15,
            "Dextérité": 14,
            "Constitution": 13,
            "Intelligence": 12,
            "Sagesse": 11,
            "Charisme": 10
        },
        "hp_current": 20,
        "hp_max": 20,
        "inventory": [],
        "equipment": {},
        "relationships": {}
    }


@pytest.fixture
def sample_npc_data():
    """Fixture pour des données de PNJ d'exemple"""
    return {
        "name": "Test NPC",
        "role": "tavernier",
        "personality_traits": ["Bourru", "Honnête"],
        "voice_style": "Voix rauque",
        "motivations": ["Protéger ses clients"],
        "knowledge": ["Rumeurs locales"],
        "location": "Capitale Royale"
    }


@pytest.fixture
def sample_session_data():
    """Fixture pour des données de session d'exemple"""
    return {
        "campaign_name": "Test Campaign",
        "current_location": "Capitale Royale",
        "current_scene": "Taverne du Dragon",
        "story_context": "Une aventure épique commence",
        "world_state": {
            "day": 1,
            "weather": "Ensoleillé",
            "time": "Matin"
        }
    }


@pytest.fixture
def mock_llm_response():
    """Fixture pour une réponse LLM mockée"""
    return {
        "narrative": "Vous vous trouvez dans une taverne animée. L'air est chargé de fumée de pipe et de conversations bruyantes.",
        "actions": [
            {
                "type": "dice_roll",
                "formula": "1d20",
                "dc": 15,
                "reason": "Perception"
            }
        ],
        "scene_data": {
            "location": "taverne",
            "npcs": ["tavernier_01"]
        }
    }


@pytest.fixture
def sample_dice_roll():
    """Fixture pour un jet de dés d'exemple"""
    return {
        "formula": "1d20+3",
        "rolls": [12],
        "modifier": 3,
        "total": 15,
        "is_critical_success": False,
        "is_critical_failure": False,
        "reason": "Test roll"
    }


@pytest.fixture
def sample_encounter():
    """Fixture pour une rencontre d'exemple"""
    return {
        "encounter_id": "enc_1234",
        "encounter_type": "social",
        "title": "Marchand mystérieux",
        "description": "Un marchand aux allures étranges propose des objets rares",
        "location": "taverne",
        "difficulty": "easy",
        "participants": [
            {
                "name": "Marcus le Marchand",
                "role": "marchand",
                "personality_traits": ["Avenant", "Rusé"],
                "voice_style": "Voix douce et persuasive",
                "motivations": ["Faire du profit"],
                "knowledge": ["Prix des marchandises"]
            }
        ],
        "rewards": ["objets_magiques", "informations"],
        "consequences": ["Nouvelles alliances", "Informations obtenues"]
    }


@pytest.fixture
def sample_quest():
    """Fixture pour une quête d'exemple"""
    return {
        "quest_id": "quest_1234",
        "title": "Livraison urgente",
        "description": "Livrer un objet important à destination",
        "quest_type": "delivery",
        "difficulty": "medium",
        "objectives": [
            "Récupérer l'objet",
            "Se rendre à destination",
            "Livrer en sécurité"
        ],
        "rewards": ["argent", "réputation"],
        "time_limit": "3 jours",
        "location": "Variable"
    }
