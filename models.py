from dataclasses import dataclass
from typing import Dict, List


@dataclass
class CharacterDB:
    name: str
    hp: int
    defense: int
    attack: int

    def to_dict(self):
        return {
            "name": self.name,
            "hp": self.hp,
            "defense": self.defense,
            "attack": self.attack
        }


@dataclass
class MonsterDB:
    name: str
    hp: int
    defense: int
    attack: int
    dropable: List["Item"]

    def to_dict(self):
        return {
            "name": self.name,
            "hp": self.hp,
            "defense": self.defense,
            "attack": self.attack,
            "dropable": [item.name for item in self.dropable]
        }


@dataclass
class ScoreDB:
    player_name: str
    score: int

    def to_dict(self):
        return {
            "player_name": self.player_name,
            "score": self.score
        }


# attack et defense = stats de base du personnage, sans l'équipement (l'Élixir de force les augmente)
@dataclass
class CharacterSaveDB:
    name: str
    hp: int
    attack: int
    defense: int
    equipement: List["Item"]

    def to_dict(self):
        return {
            "name": self.name,
            "hp": self.hp,
            "attack": self.attack,
            "defense": self.defense,
            "equipement": [item.name for item in self.equipement]
        }


@dataclass
class MonsterSaveDB:
    name: str
    hp: int

    def to_dict(self):
        return {
            "name": self.name,
            "hp": self.hp
        }


@dataclass
class SaveDB:
    player_name: str
    score: int
    equipe: List[CharacterSaveDB]
    monsters: List[MonsterSaveDB]
    inventaire: List["Item"]

    def to_dict(self):
        return {
            "player_name": self.player_name,
            "score": self.score,
            "equipe": [char.to_dict() for char in self.equipe],
            "monsters": [mon.to_dict() for mon in self.monsters],
            "inventaire": [item.name for item in self.inventaire]
        }


@dataclass
class Item:
    name: str
    description: str
    item_type: str
    rarity: str
    effect: Dict[str, int]
    consumable: bool

    def to_dict(self):
        return {
            "name": self.name,
            "description": self.description,
            "item_type": self.item_type,
            "rarity": self.rarity,
            "effect": self.effect,
            "consumable": self.consumable
        }


@dataclass
class VagueDB:
    start_number: int
    end_number: int
    monsters: List[MonsterDB]

    def to_dict(self):
        return {
            "start_number": self.start_number,
            "end_number": self.end_number,
            "monsters": [mon.to_dict() for mon in self.monsters]
        }


@dataclass
class Difficulty:
    lap: int
    health_multiplier: float
    attack_multiplier: float
    defense_multiplier: float
    item_multiplier: float

    def to_dict(self):
        return {
            "lap": self.lap,
            "health_multiplier": self.health_multiplier,
            "attack_multiplier": self.attack_multiplier,
            "defense_multiplier": self.defense_multiplier,
            "item_multiplier": self.item_multiplier
        }


@dataclass
class Rarity:
    name: str
    drop_rate: float

    def to_dict(self):
        return {
            "name": self.name,
            "drop_rate": self.drop_rate
        }
