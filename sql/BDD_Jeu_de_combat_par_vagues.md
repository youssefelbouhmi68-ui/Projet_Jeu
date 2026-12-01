```mermaid
erDiagram
	items }o--|| rarities : references
	monster_dropables }o--|| monsters : references
	monster_dropables }o--|| items : references
	vague_monsters }o--|| vagues : references
	vague_monsters }o--|| monsters : references
	save_equipe }o--|| saves : references
	save_equipe }o--|| characters : references
	save_equipement }o--|| save_equipe : references
	save_equipement }o--|| items : references
	save_monsters }o--|| saves : references
	save_monsters }o--|| monsters : references
	save_inventaire }o--|| saves : references
	save_inventaire }o--|| items : references

	rarities {
		INTEGER id
		TEXT name
		REAL drop_rate
	}

	items {
		INTEGER id
		TEXT name
		TEXT description
		TEXT item_type
		INTEGER rarity_id
		INTEGER effect_hp
		INTEGER effect_attack
		INTEGER effect_defense
		INTEGER consumable
	}

	characters {
		INTEGER id
		TEXT name
		INTEGER hp
		INTEGER attack
		INTEGER defense
	}

	monsters {
		INTEGER id
		TEXT name
		INTEGER hp
		INTEGER attack
		INTEGER defense
	}

	monster_dropables {
		INTEGER monster_id
		INTEGER item_id
	}

	vagues {
		INTEGER id
		INTEGER start_number
		INTEGER end_number
	}

	vague_monsters {
		INTEGER vague_id
		INTEGER monster_id
	}

	difficulty {
		INTEGER lap
		REAL health_multiplier
		REAL attack_multiplier
		REAL defense_multiplier
		REAL item_multiplier
	}

	scores {
		INTEGER id
		TEXT player_name
		INTEGER score
	}

	saves {
		INTEGER id
		TEXT player_name
		INTEGER score
	}

	save_equipe {
		INTEGER id
		INTEGER save_id
		INTEGER character_id
		INTEGER hp
		INTEGER attack
		INTEGER defense
	}

	save_equipement {
		INTEGER save_equipe_id
		INTEGER item_id
	}

	save_monsters {
		INTEGER id
		INTEGER save_id
		INTEGER monster_id
		INTEGER hp
	}

	save_inventaire {
		INTEGER save_id
		INTEGER item_id
		INTEGER quantity
	}
```
