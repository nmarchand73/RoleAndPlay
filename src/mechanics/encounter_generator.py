"""
Générateur procédural de rencontres, quêtes et PNJ
Crée du contenu dynamique pour les sessions de jeu
"""

import random
from typing import Dict, List, Any, Optional, Tuple
from dataclasses import dataclass
from knowledge.lore_database import LoreDatabase
from .character_manager import NonPlayerCharacter, CharacterManager


@dataclass
class Encounter:
    """Rencontre générée"""
    encounter_id: str
    encounter_type: str
    title: str
    description: str
    location: str
    difficulty: str
    participants: List[Dict[str, Any]]
    rewards: List[str]
    consequences: List[str]


@dataclass
class Quest:
    """Quête générée"""
    quest_id: str
    title: str
    description: str
    quest_type: str
    difficulty: str
    objectives: List[str]
    rewards: List[str]
    time_limit: Optional[str]
    location: str


@dataclass
class GeneratedNPC:
    """PNJ généré"""
    name: str
    role: str
    personality_traits: List[str]
    voice_style: str
    motivations: List[str]
    knowledge: List[str]
    location: str


class EncounterGenerator:
    """Générateur de contenu procédural"""
    
    def __init__(self):
        self.lore_database = LoreDatabase()
        self.character_manager = CharacterManager()
        
        # Templates de rencontres
        self.encounter_templates = {
            "taverne": [
                {
                    "type": "social",
                    "title": "Marchand mystérieux",
                    "description": "Un marchand aux allures étranges propose des objets rares",
                    "difficulty": "easy",
                    "npcs": ["marchand_mystérieux"],
                    "rewards": ["objets_magiques", "informations"]
                },
                {
                    "type": "social",
                    "title": "Rixe de taverne",
                    "description": "Une bagarre éclate entre deux groupes rivaux",
                    "difficulty": "medium",
                    "npcs": ["bagarreurs", "tavernier"],
                    "rewards": ["réputation", "alliances"]
                },
                {
                    "type": "information",
                    "title": "Rumeurs locales",
                    "description": "Les clients discutent d'événements récents",
                    "difficulty": "easy",
                    "npcs": ["clients_locaux"],
                    "rewards": ["informations", "pistes_quêtes"]
                }
            ],
            "forêt": [
                {
                    "type": "combat",
                    "title": "Attaque de loups",
                    "description": "Une meute de loups affamés bloque le chemin",
                    "difficulty": "medium",
                    "npcs": ["loups"],
                    "rewards": ["peaux", "viande"]
                },
                {
                    "type": "exploration",
                    "title": "Ruines anciennes",
                    "description": "D'anciennes ruines émergent de la végétation",
                    "difficulty": "hard",
                    "npcs": ["esprits", "pièges"],
                    "rewards": ["artefacts", "connaissances"]
                },
                {
                    "type": "social",
                    "title": "Druide solitaire",
                    "description": "Un druide garde les secrets de la forêt",
                    "difficulty": "easy",
                    "npcs": ["druide"],
                    "rewards": ["sorts", "conseils"]
                }
            ],
            "ville": [
                {
                    "type": "social",
                    "title": "Marché animé",
                    "description": "Le marché regorge d'opportunités et de dangers",
                    "difficulty": "easy",
                    "npcs": ["marchands", "voleurs", "guards"],
                    "rewards": ["objets", "informations", "argent"]
                },
                {
                    "type": "mystery",
                    "title": "Crime mystérieux",
                    "description": "Un crime récent nécessite une enquête",
                    "difficulty": "hard",
                    "npcs": ["témoins", "suspects", "guards"],
                    "rewards": ["réputation", "argent", "alliances"]
                }
            ],
            "donjon": [
                {
                    "type": "combat",
                    "title": "Gardiens antiques",
                    "description": "Des gardiens magiques protègent les trésors",
                    "difficulty": "very_hard",
                    "npcs": ["gardiens_magiques"],
                    "rewards": ["trésors", "artefacts"]
                },
                {
                    "type": "puzzle",
                    "title": "Énigme ancienne",
                    "description": "Une énigme complexe bloque l'accès",
                    "difficulty": "hard",
                    "npcs": ["pièges", "mécanismes"],
                    "rewards": ["connaissances", "accès_trésors"]
                }
            ]
        }
        
        # Templates de quêtes
        self.quest_templates = {
            "delivery": {
                "title": "Livraison urgente",
                "description": "Livrer un objet important à destination",
                "objectives": ["Récupérer l'objet", "Se rendre à destination", "Livrer en sécurité"],
                "rewards": ["argent", "réputation"]
            },
            "investigation": {
                "title": "Enquête mystérieuse",
                "description": "Élucider un mystère ou un crime",
                "objectives": ["Collecter des preuves", "Interroger des témoins", "Résoudre l'énigme"],
                "rewards": ["argent", "réputation", "alliances"]
            },
            "rescue": {
                "title": "Sauvetage périlleux",
                "description": "Sauver quelqu'un en danger",
                "objectives": ["Localiser la victime", "Surmonter les obstacles", "Sauver la victime"],
                "rewards": ["réputation", "alliances", "objets"]
            },
            "exploration": {
                "title": "Exploration dangereuse",
                "description": "Explorer un lieu inconnu et dangereux",
                "objectives": ["Pénétrer le lieu", "Survivre aux dangers", "Découvrir les secrets"],
                "rewards": ["trésors", "connaissances", "artefacts"]
            }
        }
        
        # Templates de PNJ
        self.npc_templates = {
            "tavernier": {
                "personality_traits": ["Bourru", "Honnête", "Protecteur"],
                "voice_style": "Voix rauque et directe",
                "motivations": ["Protéger ses clients", "Faire du profit", "Maintenir l'ordre"],
                "knowledge": ["Rumeurs locales", "Clients réguliers", "Événements récents"]
            },
            "marchand": {
                "personality_traits": ["Avenant", "Rusé", "Opportuniste"],
                "voice_style": "Voix douce et persuasive",
                "motivations": ["Faire du profit", "Établir des contacts", "Obtenir des informations"],
                "knowledge": ["Prix des marchandises", "Routes commerciales", "Nouvelles du monde"]
            },
            "guards": {
                "personality_traits": ["Loyal", "Méfiant", "Protecteur"],
                "voice_style": "Voix autoritaire et claire",
                "motivations": ["Maintenir l'ordre", "Protéger la ville", "Servir la loi"],
                "knowledge": ["Règlements locaux", "Criminels connus", "Événements de sécurité"]
            },
            "druide": {
                "personality_traits": ["Sage", "Mystérieux", "Protecteur de la nature"],
                "voice_style": "Voix calme et mélodieuse",
                "motivations": ["Protéger la nature", "Partager la sagesse", "Maintenir l'équilibre"],
                "knowledge": ["Secrets de la nature", "Créatures sauvages", "Magie naturelle"]
            }
        }
    
    def generate_encounter(self, location: str, difficulty: str = "medium", 
                         encounter_type: str = None) -> Optional[Encounter]:
        """Génère une rencontre pour un lieu donné"""
        if location not in self.encounter_templates:
            return None
        
        available_encounters = self.encounter_templates[location]
        
        # Filtrer par type si spécifié
        if encounter_type:
            available_encounters = [e for e in available_encounters if e["type"] == encounter_type]
        
        # Filtrer par difficulté si possible
        if difficulty:
            available_encounters = [e for e in available_encounters if e["difficulty"] == difficulty]
        
        if not available_encounters:
            return None
        
        # Sélectionner aléatoirement
        template = random.choice(available_encounters)
        
        # Générer les PNJ
        participants = []
        for npc_type in template["npcs"]:
            npc = self.generate_npc(npc_type, location)
            if npc:
                participants.append({
                    "name": npc.name,
                    "role": npc.role,
                    "personality_traits": npc.personality_traits,
                    "voice_style": npc.voice_style,
                    "motivations": npc.motivations,
                    "knowledge": npc.knowledge
                })
        
        return Encounter(
            encounter_id=f"enc_{random.randint(1000, 9999)}",
            encounter_type=template["type"],
            title=template["title"],
            description=template["description"],
            location=location,
            difficulty=template["difficulty"],
            participants=participants,
            rewards=template["rewards"],
            consequences=self._generate_consequences(template["type"], template["difficulty"])
        )
    
    def generate_quest(self, quest_type: str = None, difficulty: str = "medium", 
                      location: str = None) -> Optional[Quest]:
        """Génère une quête"""
        if quest_type and quest_type in self.quest_templates:
            template = self.quest_templates[quest_type]
        else:
            # Sélectionner aléatoirement
            quest_type = random.choice(list(self.quest_templates.keys()))
            template = self.quest_templates[quest_type]
        
        # Adapter selon la difficulté
        objectives = template["objectives"].copy()
        rewards = template["rewards"].copy()
        
        if difficulty == "hard":
            objectives.append("Surmonter des obstacles supplémentaires")
            rewards.append("Récompenses exceptionnelles")
        elif difficulty == "easy":
            objectives = objectives[:2]  # Moins d'objectifs pour les quêtes faciles
        
        return Quest(
            quest_id=f"quest_{random.randint(1000, 9999)}",
            title=template["title"],
            description=template["description"],
            quest_type=quest_type,
            difficulty=difficulty,
            objectives=objectives,
            rewards=rewards,
            time_limit=self._generate_time_limit(difficulty),
            location=location or "Variable"
        )
    
    def generate_npc(self, npc_type: str, location: str = None) -> Optional[GeneratedNPC]:
        """Génère un PNJ"""
        if npc_type in self.npc_templates:
            template = self.npc_templates[npc_type]
        else:
            # Générer un PNJ générique
            template = {
                "personality_traits": ["Neutre", "Curieux"],
                "voice_style": "Voix normale",
                "motivations": ["Survivre", "Aider"],
                "knowledge": ["Connaissances générales"]
            }
        
        # Générer un nom
        name = self._generate_npc_name(npc_type)
        
        # Adapter selon le lieu
        if location:
            if location == "forêt":
                template["knowledge"].append("Secrets de la forêt")
                template["motivations"].append("Protéger la nature")
            elif location == "ville":
                template["knowledge"].append("Nouvelles de la ville")
                template["motivations"].append("Faire du commerce")
        
        return GeneratedNPC(
            name=name,
            role=npc_type,
            personality_traits=template["personality_traits"],
            voice_style=template["voice_style"],
            motivations=template["motivations"],
            knowledge=template["knowledge"],
            location=location or "Inconnu"
        )
    
    def generate_random_event(self, location: str) -> str:
        """Génère un événement aléatoire pour un lieu"""
        events = {
            "taverne": [
                "Un barde commence à chanter une ballade épique",
                "Des marchands discutent d'une route commerciale fermée",
                "Un étranger mystérieux observe les clients",
                "Une dispute éclate entre deux groupes",
                "Un messager arrive avec des nouvelles importantes"
            ],
            "forêt": [
                "Le vent apporte des sons étranges",
                "Des traces d'animaux récents sont visibles",
                "Un arbre ancien semble observer le groupe",
                "Des lumières mystérieuses dansent entre les branches",
                "Un ruisseau cristallin coule paisiblement"
            ],
            "ville": [
                "Des gardes patrouillent les rues",
                "Un crieur public annonce les nouvelles",
                "Des enfants jouent dans les rues",
                "Un marchand ambulant propose ses services",
                "Des mendiants demandent l'aumône"
            ]
        }
        
        if location in events:
            return random.choice(events[location])
        else:
            return "Un événement inattendu se produit"
    
    def _generate_consequences(self, encounter_type: str, difficulty: str) -> List[str]:
        """Génère les conséquences possibles d'une rencontre"""
        consequences = []
        
        if encounter_type == "combat":
            consequences.extend([
                "Possibles blessures",
                "Perte d'équipement",
                "Gain d'expérience",
                "Réputation modifiée"
            ])
        elif encounter_type == "social":
            consequences.extend([
                "Nouvelles alliances",
                "Informations obtenues",
                "Réputation modifiée",
                "Nouvelles opportunités"
            ])
        elif encounter_type == "exploration":
            consequences.extend([
                "Découvertes importantes",
                "Nouveaux dangers",
                "Trésors cachés",
                "Connaissances anciennes"
            ])
        
        # Adapter selon la difficulté
        if difficulty == "hard":
            consequences.append("Conséquences durables")
        elif difficulty == "easy":
            consequences.append("Conséquences mineures")
        
        return consequences
    
    def _generate_time_limit(self, difficulty: str) -> Optional[str]:
        """Génère une limite de temps pour une quête"""
        time_limits = {
            "easy": ["1 jour", "2 jours"],
            "medium": ["3 jours", "1 semaine"],
            "hard": ["2 jours", "3 jours"],
            "very_hard": ["1 jour", "2 jours"]
        }
        
        if difficulty in time_limits:
            return random.choice(time_limits[difficulty])
        return None
    
    def _generate_npc_name(self, npc_type: str) -> str:
        """Génère un nom pour un PNJ"""
        name_templates = {
            "tavernier": ["Gareth", "Borin", "Thorin", "Grimm", "Haldor"],
            "marchand": ["Marcus", "Lucius", "Aurelius", "Quintus", "Severus"],
            "guards": ["Captain", "Sergeant", "Lieutenant", "Commander", "Chief"],
            "druide": ["Sage", "Elder", "Keeper", "Guardian", "Warden"]
        }
        
        if npc_type in name_templates:
            return random.choice(name_templates[npc_type])
        else:
            return f"NPC_{random.randint(100, 999)}"
    
    def get_encounter_suggestions(self, location: str, party_level: int) -> List[Dict[str, Any]]:
        """Retourne des suggestions de rencontres pour un lieu et niveau"""
        suggestions = []
        
        if location in self.encounter_templates:
            for encounter in self.encounter_templates[location]:
                # Adapter la difficulté selon le niveau de la troupe
                difficulty = self._adjust_difficulty_for_level(encounter["difficulty"], party_level)
                
                suggestions.append({
                    "type": encounter["type"],
                    "title": encounter["title"],
                    "description": encounter["description"],
                    "difficulty": difficulty,
                    "recommended_level": party_level
                })
        
        return suggestions
    
    def _adjust_difficulty_for_level(self, base_difficulty: str, party_level: int) -> str:
        """Ajuste la difficulté selon le niveau de la troupe"""
        if party_level <= 2:
            if base_difficulty == "hard":
                return "medium"
            elif base_difficulty == "very_hard":
                return "hard"
        elif party_level >= 8:
            if base_difficulty == "easy":
                return "medium"
            elif base_difficulty == "medium":
                return "hard"
        
        return base_difficulty


# Instance globale du générateur
encounter_generator = EncounterGenerator()
