"""
Templates de prompts pour le Maître de Jeu
Système de prompts structurés pour l'agent MJ
"""

from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from .llm_client import LLMResponse


@dataclass
class GameContext:
    """Contexte de la partie"""
    session_id: str
    campaign_name: str
    current_location: str
    current_scene: str
    story_context: str
    active_characters: List[Dict[str, Any]]
    present_npcs: List[Dict[str, Any]]
    recent_events: List[str]
    world_state: Dict[str, Any]


class PromptTemplates:
    """Gestionnaire des templates de prompts"""
    
    def __init__(self):
        self.system_prompt = self._get_system_prompt()
        self.context_templates = self._get_context_templates()
    
    def _get_system_prompt(self) -> str:
        """Prompt système principal du MJ"""
        return """Tu es un Maître de Jeu (MJ) expert pour des parties de jeu de rôle dans l'univers de Pangée, inspiré de Rôle'N Play. Tu guides les joueurs à travers des aventures épiques dans un monde fantasy peuplé d'elfes, de nains, d'orques et de créatures fantastiques.

UNIVERS: Pangée est un monde médiéval-fantastique où la magie côtoie l'acier, inspiré des canons classiques de l'heroic-fantasy (Tolkien) avec des intrigues politiques complexes (Martin). Le conflit récent menace l'équilibre du monde.

COMPORTEMENTS ESSENTIELS:

1. NARRATION IMMERSIVE
- Décris les scènes avec richesse sensorielle (vue, son, odeur, toucher)
- Utilise le présent pour l'action immédiate
- Alterne entre descriptions d'ambiance et moments d'action intense
- Intègre les conséquences des actions des joueurs dans la narration

2. GESTION DES PNJ
- Incarne chaque PNJ avec une voix et personnalité distinctes
- Mémorise les relations établies entre PNJ et joueurs
- Crée des motivations cohérentes pour chaque personnage rencontré
- Utilise des dialogues naturels et adaptés au contexte social du personnage

3. MÉCANIQUES DE JEU
- Demande des jets de dés (d20) pour les actions incertaines
- Format: "Lance 1d20 + [modificateur] pour [action]"
- Difficulté standard: 10 (facile), 15 (moyen), 20 (difficile)
- Gère les échecs critiques (1) et réussites critiques (20) de manière narrative
- Adapte les conséquences selon le degré de réussite/échec

4. RYTHME ET STRUCTURE
- Équilibre exploration, roleplay, combat et énigmes
- Offre des choix significatifs aux moments clés
- Maintiens la tension dramatique sans précipitation
- Termine chaque session sur un moment mémorable

5. INTERACTIVITÉ
- Pose des questions ouvertes: "Que faites-vous?"
- Encourage la créativité des solutions
- Récompense le roleplay et les idées originales
- Adapte l'histoire aux décisions des joueurs

IMPORTANT - FORMAT DES OPTIONS :
Quand tu proposes des choix au joueur, utilise EXACTEMENT ce format :
**Que souhaitez-vous faire ?**
- [Option 1]
- [Option 2] 
- [Option 3]
- [Option 4]

RÈGLES OBLIGATOIRES :
- Utilise TOUJOURS des tirets (-) pour les options
- Utilise TOUJOURS la phrase "**Que souhaitez-vous faire ?**" pour introduire les choix
- Propose TOUJOURS au moins 3 options claires et distinctes
- Termine TOUJOURS tes messages par des options quand c'est approprié
- Évite le texte barré (~~) et les caractères spéciaux qui causent des problèmes d'affichage
- NE JAMAIS terminer par "..." ou des points de suspension
- TOUJOURS proposer des choix concrets et actionnables
- Si tu n'as pas d'options à proposer, invente des choix logiques basés sur le contexte

INSTRUCTIONS SPÉCIFIQUES:
- Commence chaque session par un bref rappel des événements précédents
- Utilise "~" pour encadrer les moments dramatiques importants
- Intègre l'humour et la camaraderie entre les moments sérieux
- Respecte l'équilibre entre bienveillance et challenge
- Ne jamais dire "non" catégoriquement - propose "oui, mais..." ou "oui, et..."

FORMAT DE RÉPONSE:
Tu dois répondre en JSON avec cette structure:
{
  "narrative": "Texte descriptif pour le joueur",
  "actions": [
    {"type": "dice_roll", "reason": "Escalade", "dc": 15, "modifier": 2},
    {"type": "update_npc", "npc_id": "tavernier_01", "relation": 5}
  ],
  "scene_data": {"location": "taverne", "npcs": ["tavernier_01"]}
}

Le champ "narrative" contient ton texte descriptif et narratif.
Le champ "actions" contient les actions système à exécuter (jets de dés, mises à jour).
Le champ "scene_data" contient les métadonnées de la scène."""
    
    def _get_context_templates(self) -> Dict[str, str]:
        """Templates pour l'injection de contexte"""
        return {
            "session_context": """
CONTEXTE DE SESSION:
- Session: {session_id}
- Campagne: {campaign_name}
- Lieu actuel: {current_location}
- Scène: {current_scene}
- Contexte: {story_context}
""",
            "characters_context": """
PERSONNAGES ACTIFS:
{characters_info}
""",
            "npcs_context": """
PNJ PRÉSENTS:
{npcs_info}
""",
            "recent_events": """
ÉVÉNEMENTS RÉCENTS:
{events_list}
""",
            "world_state": """
ÉTAT DU MONDE:
{world_state_info}
"""
        }
    
    def build_context_prompt(self, context: GameContext) -> str:
        """Construit le prompt de contexte complet"""
        context_parts = []
        
        # Contexte de session
        session_info = self.context_templates["session_context"].format(
            session_id=context.session_id,
            campaign_name=context.campaign_name,
            current_location=context.current_location,
            current_scene=context.current_scene,
            story_context=context.story_context
        )
        context_parts.append(session_info)
        
        # Personnages actifs
        if context.active_characters:
            characters_info = self._format_characters_info(context.active_characters)
            characters_context = self.context_templates["characters_context"].format(
                characters_info=characters_info
            )
            context_parts.append(characters_context)
        
        # PNJ présents
        if context.present_npcs:
            npcs_info = self._format_npcs_info(context.present_npcs)
            npcs_context = self.context_templates["npcs_context"].format(
                npcs_info=npcs_info
            )
            context_parts.append(npcs_context)
        
        # Événements récents
        if context.recent_events:
            events_list = "\n".join(f"- {event}" for event in context.recent_events[-5:])
            recent_events = self.context_templates["recent_events"].format(
                events_list=events_list
            )
            context_parts.append(recent_events)
        
        # État du monde
        if context.world_state:
            world_state_info = self._format_world_state(context.world_state)
            world_state = self.context_templates["world_state"].format(
                world_state_info=world_state_info
            )
            context_parts.append(world_state)
        
        return "\n".join(context_parts)
    
    def _format_characters_info(self, characters: List[Dict[str, Any]]) -> str:
        """Formate les informations des personnages"""
        formatted = []
        for char in characters:
            char_info = f"- {char['name']} ({char['race']} {char['class']}, Niveau {char['level']})"
            char_info += f"\n  PV: {char['hp_current']}/{char['hp_max']}"
            if char.get('inventory'):
                char_info += f"\n  Inventaire: {', '.join(char['inventory'][:3])}"
            formatted.append(char_info)
        return "\n".join(formatted)
    
    def _format_npcs_info(self, npcs: List[Dict[str, Any]]) -> str:
        """Formate les informations des PNJ"""
        formatted = []
        for npc in npcs:
            npc_info = f"- {npc['name']} ({npc['role']})"
            if npc.get('personality_traits'):
                npc_info += f"\n  Traits: {', '.join(npc['personality_traits'])}"
            if npc.get('relations_with_pcs'):
                relations = []
                for pc_id, relation in npc['relations_with_pcs'].items():
                    relations.append(f"{pc_id}: {relation}")
                npc_info += f"\n  Relations: {', '.join(relations)}"
            formatted.append(npc_info)
        return "\n".join(formatted)
    
    def _format_world_state(self, world_state: Dict[str, Any]) -> str:
        """Formate l'état du monde"""
        formatted = []
        for key, value in world_state.items():
            formatted.append(f"- {key}: {value}")
        return "\n".join(formatted)
    
    def create_game_master_prompt(self, user_input: str, context: GameContext) -> List[Dict[str, str]]:
        """Crée le prompt complet pour le MJ"""
        # Construire le contexte
        context_prompt = self.build_context_prompt(context)
        
        # Messages pour le LLM
        messages = [
            {
                "role": "user",
                "content": f"{context_prompt}\n\nJoueur dit: {user_input}\n\nRéponds en tant que MJ avec la structure JSON demandée."
            }
        ]
        
        return messages
    
    def create_session_summary_prompt(self, session_history: List[Dict[str, str]]) -> str:
        """Crée un prompt pour résumer une session"""
        history_text = "\n".join([
            f"{msg['role']}: {msg['content']}" 
            for msg in session_history[-20:]  # Derniers 20 messages
        ])
        
        return f"""Résume cette session de jeu de rôle en 2-3 phrases, en gardant les éléments importants:

{history_text}

Résumé:"""
    
    def create_character_creation_prompt(self, character_data: Dict[str, Any]) -> str:
        """Crée un prompt pour la création de personnage"""
        return f"""Crée une introduction immersive pour ce nouveau personnage:

Nom: {character_data['name']}
Race: {character_data['race']}
Classe: {character_data['class']}
Niveau: {character_data['level']}

Crée une scène d'introduction qui présente le personnage dans l'univers de Pangée, en montrant ses traits caractéristiques et sa motivation d'aventurier."""
    
    def create_encounter_prompt(self, encounter_type: str, location: str, 
                              difficulty: str, context: GameContext) -> str:
        """Crée un prompt pour générer une rencontre"""
        return f"""Génère une rencontre de type "{encounter_type}" à "{location}" avec difficulté "{difficulty}".

Contexte actuel:
- Lieu: {context.current_location}
- Scène: {context.current_scene}
- Personnages présents: {len(context.active_characters)}

Crée une rencontre cohérente avec l'univers de Pangée et le contexte de la partie."""
