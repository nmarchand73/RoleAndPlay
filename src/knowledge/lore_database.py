"""
Base de données du lore de Pangée
Charge et gère les informations sur l'univers du jeu
"""

import yaml
import os
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from pathlib import Path


@dataclass
class Location:
    """Lieu dans l'univers"""
    name: str
    description: str
    region: str
    inhabitants: List[str]
    climate: str
    notable_features: List[str]


@dataclass
class Faction:
    """Faction ou organisation"""
    name: str
    type: str
    allegiance: str
    description: str
    goals: List[str]


@dataclass
class Race:
    """Race jouable"""
    name: str
    description: str
    lifespan: str
    size: str
    speed: str
    traits: List[Dict[str, str]]
    cultural_info: Dict[str, Any]


class LoreDatabase:
    """Base de données du lore"""
    
    def __init__(self, data_path: str = "data"):
        self.data_path = Path(data_path)
        self.world_data: Dict[str, Any] = {}
        self.races_data: Dict[str, Any] = {}
        self.locations: Dict[str, Location] = {}
        self.factions: Dict[str, Faction] = {}
        self.races: Dict[str, Race] = {}
        
        self._load_lore()
    
    def _load_lore(self):
        """Charge toutes les données de lore"""
        # Charger les données du monde
        world_file = self.data_path / "lore" / "pangee_world.yaml"
        if world_file.exists():
            with open(world_file, 'r', encoding='utf-8') as f:
                self.world_data = yaml.safe_load(f)
                self._parse_world_data()
        
        # Charger les races
        races_file = self.data_path / "lore" / "races.yaml"
        if races_file.exists():
            with open(races_file, 'r', encoding='utf-8') as f:
                self.races_data = yaml.safe_load(f)
                self._parse_races_data()
    
    def _parse_world_data(self):
        """Parse les données du monde"""
        # Lieux
        if 'geography' in self.world_data and 'regions' in self.world_data['geography']:
            for region_name, region_data in self.world_data['geography']['regions'].items():
                location = Location(
                    name=region_data['name'],
                    description=region_data['description'],
                    region=region_name,
                    inhabitants=region_data.get('inhabitants', []),
                    climate=region_data.get('climate', ''),
                    notable_features=region_data.get('major_cities', [])
                )
                self.locations[region_name] = location
        
        # Factions
        if 'factions' in self.world_data:
            for faction_name, faction_data in self.world_data['factions'].items():
                faction = Faction(
                    name=faction_data['name'],
                    type=faction_data['type'],
                    allegiance=faction_data['allegiance'],
                    description=faction_data['description'],
                    goals=faction_data.get('goals', [])
                )
                self.factions[faction_name] = faction
    
    def _parse_races_data(self):
        """Parse les données des races"""
        if 'races' in self.races_data:
            for race_name, race_data in self.races_data['races'].items():
                race = Race(
                    name=race_data['name'],
                    description=race_data['description'],
                    lifespan=race_data['lifespan'],
                    size=race_data['size'],
                    speed=race_data['speed'],
                    traits=race_data.get('traits', []),
                    cultural_info=race_data.get('cultural_info', {})
                )
                self.races[race_name] = race
    
    def get_location(self, name: str) -> Optional[Location]:
        """Retourne un lieu par nom"""
        return self.locations.get(name)
    
    def get_all_locations(self) -> List[Location]:
        """Retourne tous les lieux"""
        return list(self.locations.values())
    
    def get_locations_by_region(self, region: str) -> List[Location]:
        """Retourne les lieux d'une région"""
        return [loc for loc in self.locations.values() if loc.region == region]
    
    def get_faction(self, name: str) -> Optional[Faction]:
        """Retourne une faction par nom"""
        return self.factions.get(name)
    
    def get_all_factions(self) -> List[Faction]:
        """Retourne toutes les factions"""
        return list(self.factions.values())
    
    def get_factions_by_type(self, faction_type: str) -> List[Faction]:
        """Retourne les factions d'un type"""
        return [faction for faction in self.factions.values() if faction.type == faction_type]
    
    def get_race(self, name: str) -> Optional[Race]:
        """Retourne une race par nom"""
        return self.races.get(name)
    
    def get_all_races(self) -> List[Race]:
        """Retourne toutes les races"""
        return list(self.races.values())
    
    def get_world_info(self) -> Dict[str, Any]:
        """Retourne les informations générales du monde"""
        return self.world_data.get('world_info', {})
    
    def get_geography(self) -> Dict[str, Any]:
        """Retourne les informations géographiques"""
        return self.world_data.get('geography', {})
    
    def get_history(self) -> Dict[str, Any]:
        """Retourne les informations historiques"""
        return self.world_data.get('history', {})
    
    def get_current_conflict(self) -> Dict[str, Any]:
        """Retourne les informations sur le conflit actuel"""
        return self.world_data.get('current_conflict', {})
    
    def get_creatures(self) -> Dict[str, Any]:
        """Retourne les informations sur les créatures"""
        return self.world_data.get('creatures', {})
    
    def get_magic_info(self) -> Dict[str, Any]:
        """Retourne les informations sur la magie"""
        return self.world_data.get('magic', {})
    
    def get_economy_info(self) -> Dict[str, Any]:
        """Retourne les informations économiques"""
        return self.world_data.get('economy', {})
    
    def get_religions(self) -> Dict[str, Any]:
        """Retourne les informations religieuses"""
        return self.world_data.get('religions', {})
    
    def search_lore(self, query: str) -> List[Dict[str, Any]]:
        """Recherche dans le lore"""
        results = []
        query_lower = query.lower()
        
        # Rechercher dans les lieux
        for location in self.locations.values():
            if (query_lower in location.name.lower() or 
                query_lower in location.description.lower()):
                results.append({
                    'type': 'location',
                    'name': location.name,
                    'description': location.description,
                    'region': location.region
                })
        
        # Rechercher dans les factions
        for faction in self.factions.values():
            if (query_lower in faction.name.lower() or 
                query_lower in faction.description.lower()):
                results.append({
                    'type': 'faction',
                    'name': faction.name,
                    'description': faction.description,
                    'type': faction.type
                })
        
        # Rechercher dans les races
        for race in self.races.values():
            if (query_lower in race.name.lower() or 
                query_lower in race.description.lower()):
                results.append({
                    'type': 'race',
                    'name': race.name,
                    'description': race.description
                })
        
        return results
    
    def get_random_location(self) -> Optional[Location]:
        """Retourne un lieu aléatoire"""
        import random
        if self.locations:
            return random.choice(list(self.locations.values()))
        return None
    
    def get_random_faction(self) -> Optional[Faction]:
        """Retourne une faction aléatoire"""
        import random
        if self.factions:
            return random.choice(list(self.factions.values()))
        return None
    
    def get_race_traits(self, race_name: str) -> List[Dict[str, str]]:
        """Retourne les traits d'une race"""
        race = self.get_race(race_name)
        if race:
            return race.traits
        return []
    
    def get_race_cultural_info(self, race_name: str) -> Dict[str, Any]:
        """Retourne les informations culturelles d'une race"""
        race = self.get_race(race_name)
        if race:
            return race.cultural_info
        return {}
    
    def get_world_context(self) -> str:
        """Retourne un résumé du contexte du monde"""
        world_info = self.get_world_info()
        current_conflict = self.get_current_conflict()
        
        context = f"Monde: {world_info.get('name', 'Pangée')}\n"
        context += f"Description: {world_info.get('description', '')}\n"
        context += f"Ère: {world_info.get('era', 'Médiéval-fantastique')}\n"
        
        if current_conflict:
            context += f"\nConflit actuel: {current_conflict.get('name', '')}\n"
            context += f"Description: {current_conflict.get('description', '')}\n"
            context += f"Statut: {current_conflict.get('current_status', '')}\n"
        
        return context


# Instance globale de la base de lore
lore_database = LoreDatabase()
