# Base de données en SQL

Traduction en SQL (SQLite) de la base MongoDB `game_db` décrite dans le README du projet.

| Fichier      | Contenu                                                                 |
|--------------|-------------------------------------------------------------------------|
| `schema.sql` | Création des 14 tables (`CREATE TABLE`), clés primaires et étrangères, contraintes |
| `data.sql`   | Les données du jeu (mêmes données que `db_init.py`) : personnages, monstres, objets, vagues... |
| `init.sql`   | Export SQL du diagramme drawDB : les mêmes tables, créées avec `CREATE TABLE IF NOT EXISTS` (ne supprime rien) |
| `BDD_Jeu_de_combat_par_vagues.md` | Diagramme des tables exporté depuis drawDB (Mermaid, affiché directement par GitHub) |

## Utilisation

```bash
sqlite3 game.db < sql/schema.sql   # crée (ou recrée) les tables
sqlite3 game.db < sql/data.sql     # insère les données
```

Sans l'outil `sqlite3`, avec Python :

```python
import sqlite3
con = sqlite3.connect("game.db")
con.executescript(open("sql/schema.sql", encoding="utf-8").read())
con.executescript(open("sql/data.sql", encoding="utf-8").read())
```

SQLite ne vérifie les clés étrangères (et les `ON DELETE CASCADE`) que si la connexion lance
`PRAGMA foreign_keys = ON;`.

## Diagramme drawDB

Le diagramme s'appelle **BDD Jeu de combat par vagues** dans drawDB (base SQLite).
Pour le recréer : dans drawDB, **Fichier → Importer depuis SQL**, puis choisir `schema.sql`.

## De MongoDB à SQL

Chaque collection devient une table. Chaque liste rangée dans un document devient une table de liaison,
et les liens par nom deviennent des clés étrangères vers l'`id` de la table visée.

| MongoDB                              | SQL                                                  |
|--------------------------------------|------------------------------------------------------|
| `rarities`                           | `rarities`                                           |
| `items` (`rarity`, `effect`)         | `items` (`rarity_id` → `rarities`, `effect_hp`, `effect_attack`, `effect_defense`) |
| `characters`                         | `characters`                                         |
| `monsters` (`dropable`)              | `monsters` + `monster_dropables`                     |
| `vagues` (`monsters`)                | `vagues` + `vague_monsters`                          |
| `difficulty`                         | `difficulty` (clé primaire : `lap`)                  |
| `scores`                             | `scores`                                             |
| `saves` (`equipe`, `monsters`, `inventaire`) | `saves` + `save_equipe` + `save_monsters` + `save_inventaire` |
| `saves.equipe[].equipement`          | `save_equipement`                                    |

Supprimer une sauvegarde (Game Over) supprime aussi son équipe, son équipement, ses monstres et
son inventaire (`ON DELETE CASCADE`). Dans l'inventaire, un objet présent plusieurs fois a une `quantity`.

```mermaid
erDiagram
    rarities ||--o{ items : "rarity_id"
    monsters ||--o{ monster_dropables : "monster_id"
    items ||--o{ monster_dropables : "item_id"
    vagues ||--o{ vague_monsters : "vague_id"
    monsters ||--o{ vague_monsters : "monster_id"
    saves ||--o{ save_equipe : "save_id"
    characters ||--o{ save_equipe : "character_id"
    save_equipe ||--o{ save_equipement : "save_equipe_id"
    items ||--o{ save_equipement : "item_id"
    saves ||--o{ save_monsters : "save_id"
    monsters ||--o{ save_monsters : "monster_id"
    saves ||--o{ save_inventaire : "save_id"
    items ||--o{ save_inventaire : "item_id"

    rarities {
        INTEGER id PK
        TEXT name UK
        REAL drop_rate
    }
    items {
        INTEGER id PK
        TEXT name UK
        TEXT description
        TEXT item_type "consommable, arme, armure, accessoire"
        INTEGER rarity_id FK
        INTEGER effect_hp
        INTEGER effect_attack
        INTEGER effect_defense
        INTEGER consumable "0 ou 1"
    }
    characters {
        INTEGER id PK
        TEXT name UK
        INTEGER hp
        INTEGER attack
        INTEGER defense
    }
    monsters {
        INTEGER id PK
        TEXT name UK
        INTEGER hp
        INTEGER attack
        INTEGER defense
    }
    monster_dropables {
        INTEGER monster_id PK, FK
        INTEGER item_id PK, FK
    }
    vagues {
        INTEGER id PK
        INTEGER start_number UK
        INTEGER end_number UK
    }
    vague_monsters {
        INTEGER vague_id PK, FK
        INTEGER monster_id PK, FK
    }
    difficulty {
        INTEGER lap PK
        REAL health_multiplier
        REAL attack_multiplier
        REAL defense_multiplier
        REAL item_multiplier
    }
    scores {
        INTEGER id PK
        TEXT player_name UK
        INTEGER score
    }
    saves {
        INTEGER id PK
        TEXT player_name UK
        INTEGER score
    }
    save_equipe {
        INTEGER id PK
        INTEGER save_id FK
        INTEGER character_id FK
        INTEGER hp "PV actuels"
        INTEGER attack "stat de base"
        INTEGER defense "stat de base"
    }
    save_equipement {
        INTEGER save_equipe_id PK, FK
        INTEGER item_id PK, FK
    }
    save_monsters {
        INTEGER id PK
        INTEGER save_id FK
        INTEGER monster_id FK
        INTEGER hp "PV actuels"
    }
    save_inventaire {
        INTEGER save_id PK, FK
        INTEGER item_id PK, FK
        INTEGER quantity
    }
```
