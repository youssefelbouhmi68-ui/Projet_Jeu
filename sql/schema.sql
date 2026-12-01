-- =====================================================================
-- Jeu de combat par vagues : base de données en SQL (SQLite)
--
-- Traduction de la base MongoDB game_db (voir db_init.py et README.md) :
--   * chaque collection devient une table ;
--   * chaque liste rangée dans un document (dropable, monsters, equipe,
--     equipement, inventaire) devient une table de liaison ;
--   * les liens par nom (rarity, dropable, noms d'objets...) deviennent
--     des clés étrangères vers l'id de la table visée.
--
-- Création :   sqlite3 game.db < sql/schema.sql
-- Données :    sqlite3 game.db < sql/data.sql
-- drawDB :     Fichier > Importer depuis SQL > ce fichier (base SQLite)
--
-- SQLite ne vérifie les clés étrangères que si chaque connexion lance
-- PRAGMA foreign_keys = ON; (data.sql le fait).
-- =====================================================================

DROP TABLE IF EXISTS save_inventaire;
DROP TABLE IF EXISTS save_monsters;
DROP TABLE IF EXISTS save_equipement;
DROP TABLE IF EXISTS save_equipe;
DROP TABLE IF EXISTS saves;
DROP TABLE IF EXISTS scores;
DROP TABLE IF EXISTS difficulty;
DROP TABLE IF EXISTS vague_monsters;
DROP TABLE IF EXISTS vagues;
DROP TABLE IF EXISTS monster_dropables;
DROP TABLE IF EXISTS monsters;
DROP TABLE IF EXISTS characters;
DROP TABLE IF EXISTS items;
DROP TABLE IF EXISTS rarities;


-- ---------------------------------------------------------------------
-- Données du jeu (remplies une fois, comme db_init.py)
-- ---------------------------------------------------------------------

-- Raretés des objets : drop_rate = chance de butin (0.70 = 70 %)
CREATE TABLE rarities (
    id        INTEGER PRIMARY KEY,
    name      TEXT    NOT NULL UNIQUE,
    drop_rate REAL    NOT NULL CHECK (drop_rate > 0 AND drop_rate <= 1)
);

-- Objets. L'ancien champ effect {"hp", "attack", "defense"} est rangé
-- dans trois colonnes (0 = pas de bonus). consumable vaut 1 seulement
-- pour les objets de type 'consommable'.
CREATE TABLE items (
    id             INTEGER PRIMARY KEY,
    name           TEXT    NOT NULL UNIQUE,
    description    TEXT    NOT NULL,
    item_type      TEXT    NOT NULL CHECK (item_type IN ('consommable', 'arme', 'armure', 'accessoire')),
    rarity_id      INTEGER NOT NULL,
    effect_hp      INTEGER NOT NULL DEFAULT 0,
    effect_attack  INTEGER NOT NULL DEFAULT 0,
    effect_defense INTEGER NOT NULL DEFAULT 0,
    consumable     INTEGER NOT NULL CHECK (consumable IN (0, 1)),
    CHECK (consumable = (item_type = 'consommable')),
    FOREIGN KEY (rarity_id) REFERENCES rarities (id)
);

-- Personnages jouables
CREATE TABLE characters (
    id      INTEGER PRIMARY KEY,
    name    TEXT    NOT NULL UNIQUE,
    hp      INTEGER NOT NULL CHECK (hp > 0),
    attack  INTEGER NOT NULL CHECK (attack >= 0),
    defense INTEGER NOT NULL CHECK (defense >= 0)
);

-- Monstres (stats du tour 1, avant les multiplicateurs de difficulty)
CREATE TABLE monsters (
    id      INTEGER PRIMARY KEY,
    name    TEXT    NOT NULL UNIQUE,
    hp      INTEGER NOT NULL CHECK (hp > 0),
    attack  INTEGER NOT NULL CHECK (attack >= 0),
    defense INTEGER NOT NULL CHECK (defense >= 0)
);

-- Butin possible de chaque monstre (ancien champ monsters.dropable)
CREATE TABLE monster_dropables (
    monster_id INTEGER NOT NULL,
    item_id    INTEGER NOT NULL,
    PRIMARY KEY (monster_id, item_id),
    FOREIGN KEY (monster_id) REFERENCES monsters (id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES items (id) ON DELETE CASCADE
);

-- Groupes de vagues : les vagues start_number à end_number (1 à 30)
CREATE TABLE vagues (
    id           INTEGER PRIMARY KEY,
    start_number INTEGER NOT NULL UNIQUE CHECK (start_number >= 1),
    end_number   INTEGER NOT NULL UNIQUE,
    CHECK (end_number >= start_number)
);

-- Monstres de chaque groupe de vagues (ancien champ vagues.monsters)
CREATE TABLE vague_monsters (
    vague_id   INTEGER NOT NULL,
    monster_id INTEGER NOT NULL,
    PRIMARY KEY (vague_id, monster_id),
    FOREIGN KEY (vague_id) REFERENCES vagues (id) ON DELETE CASCADE,
    FOREIGN KEY (monster_id) REFERENCES monsters (id) ON DELETE CASCADE
);

-- Multiplicateurs de chaque tour (tour 1 = vagues 1 à 30, tour 2 = 31 à 60...)
CREATE TABLE difficulty (
    lap                INTEGER PRIMARY KEY CHECK (lap >= 1),
    health_multiplier  REAL    NOT NULL CHECK (health_multiplier > 0),
    attack_multiplier  REAL    NOT NULL CHECK (attack_multiplier > 0),
    defense_multiplier REAL    NOT NULL CHECK (defense_multiplier > 0),
    item_multiplier    REAL    NOT NULL CHECK (item_multiplier > 0)
);


-- ---------------------------------------------------------------------
-- Données des joueurs (écrites pendant les parties)
-- ---------------------------------------------------------------------

-- Meilleur score de chaque joueur (top 3 dans le LeaderBoard)
CREATE TABLE scores (
    id          INTEGER PRIMARY KEY,
    player_name TEXT    NOT NULL UNIQUE CHECK (length(player_name) BETWEEN 3 AND 20),
    score       INTEGER NOT NULL DEFAULT 0 CHECK (score >= 0)
);

-- Une sauvegarde par partie en cours, faite au début de chaque vague
-- (vague en cours = score + 1). Supprimer la sauvegarde au Game Over
-- supprime aussi son équipe, ses monstres et son inventaire (CASCADE).
CREATE TABLE saves (
    id          INTEGER PRIMARY KEY,
    player_name TEXT    NOT NULL UNIQUE CHECK (length(player_name) BETWEEN 3 AND 20),
    score       INTEGER NOT NULL DEFAULT 0 CHECK (score >= 0)
);

-- Les 3 personnages de l'équipe sauvegardée (ancien champ saves.equipe).
-- hp = PV actuels ; attack et defense = stats de base du personnage
-- (avec l'Élixir de force s'il en a bu), sans l'équipement.
CREATE TABLE save_equipe (
    id           INTEGER PRIMARY KEY,
    save_id      INTEGER NOT NULL,
    character_id INTEGER NOT NULL,
    hp           INTEGER NOT NULL CHECK (hp >= 0),
    attack       INTEGER NOT NULL CHECK (attack >= 0),
    defense      INTEGER NOT NULL CHECK (defense >= 0),
    UNIQUE (save_id, character_id),
    FOREIGN KEY (save_id) REFERENCES saves (id) ON DELETE CASCADE,
    FOREIGN KEY (character_id) REFERENCES characters (id)
);

-- Objets équipés par un personnage sauvegardé (ancien champ equipe.equipement).
-- Le jeu n'autorise qu'un objet par emplacement (arme, armure, accessoire).
CREATE TABLE save_equipement (
    save_equipe_id INTEGER NOT NULL,
    item_id        INTEGER NOT NULL,
    PRIMARY KEY (save_equipe_id, item_id),
    FOREIGN KEY (save_equipe_id) REFERENCES save_equipe (id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES items (id)
);

-- Monstres de la vague en cours et leurs PV actuels (ancien champ saves.monsters).
-- L'attaque et la défense sont recalculées avec la table difficulty au chargement.
CREATE TABLE save_monsters (
    id         INTEGER PRIMARY KEY,
    save_id    INTEGER NOT NULL,
    monster_id INTEGER NOT NULL,
    hp         INTEGER NOT NULL CHECK (hp >= 0),
    FOREIGN KEY (save_id) REFERENCES saves (id) ON DELETE CASCADE,
    FOREIGN KEY (monster_id) REFERENCES monsters (id)
);

-- Inventaire de la partie (ancien champ saves.inventaire).
-- Un même objet peut être présent plusieurs fois : quantity.
CREATE TABLE save_inventaire (
    save_id  INTEGER NOT NULL,
    item_id  INTEGER NOT NULL,
    quantity INTEGER NOT NULL DEFAULT 1 CHECK (quantity > 0),
    PRIMARY KEY (save_id, item_id),
    FOREIGN KEY (save_id) REFERENCES saves (id) ON DELETE CASCADE,
    FOREIGN KEY (item_id) REFERENCES items (id)
);
