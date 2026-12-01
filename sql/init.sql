CREATE TABLE IF NOT EXISTS "rarities" (
	"id" INTEGER,
	"name" TEXT NOT NULL UNIQUE,
	"drop_rate" REAL NOT NULL CHECK("drop_rate" > 0 AND "drop_rate" <= 1),
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "items" (
	"id" INTEGER,
	"name" TEXT NOT NULL UNIQUE,
	"description" TEXT NOT NULL,
	"item_type" TEXT NOT NULL CHECK("item_type" IN ('consommable', 'arme', 'armure', 'accessoire')),
	"rarity_id" INTEGER NOT NULL,
	"effect_hp" INTEGER NOT NULL DEFAULT 0,
	"effect_attack" INTEGER NOT NULL DEFAULT 0,
	"effect_defense" INTEGER NOT NULL DEFAULT 0,
	"consumable" INTEGER NOT NULL CHECK("consumable" IN (0, 1)),
	PRIMARY KEY("id"),
	FOREIGN KEY ("rarity_id") REFERENCES "rarities"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "characters" (
	"id" INTEGER,
	"name" TEXT NOT NULL UNIQUE,
	"hp" INTEGER NOT NULL CHECK("hp" > 0),
	"attack" INTEGER NOT NULL CHECK("attack" >= 0),
	"defense" INTEGER NOT NULL CHECK("defense" >= 0),
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "monsters" (
	"id" INTEGER,
	"name" TEXT NOT NULL UNIQUE,
	"hp" INTEGER NOT NULL CHECK("hp" > 0),
	"attack" INTEGER NOT NULL CHECK("attack" >= 0),
	"defense" INTEGER NOT NULL CHECK("defense" >= 0),
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "monster_dropables" (
	"monster_id" INTEGER NOT NULL,
	"item_id" INTEGER NOT NULL,
	PRIMARY KEY("monster_id", "item_id"),
	FOREIGN KEY ("monster_id") REFERENCES "monsters"("id")
	ON UPDATE NO ACTION ON DELETE CASCADE,
	FOREIGN KEY ("item_id") REFERENCES "items"("id")
	ON UPDATE NO ACTION ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS "vagues" (
	"id" INTEGER,
	"start_number" INTEGER NOT NULL UNIQUE CHECK("start_number" >= 1),
	"end_number" INTEGER NOT NULL UNIQUE,
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "vague_monsters" (
	"vague_id" INTEGER NOT NULL,
	"monster_id" INTEGER NOT NULL,
	PRIMARY KEY("vague_id", "monster_id"),
	FOREIGN KEY ("vague_id") REFERENCES "vagues"("id")
	ON UPDATE NO ACTION ON DELETE CASCADE,
	FOREIGN KEY ("monster_id") REFERENCES "monsters"("id")
	ON UPDATE NO ACTION ON DELETE CASCADE
);

CREATE TABLE IF NOT EXISTS "difficulty" (
	"lap" INTEGER CHECK("lap" >= 1),
	"health_multiplier" REAL NOT NULL CHECK("health_multiplier" > 0),
	"attack_multiplier" REAL NOT NULL CHECK("attack_multiplier" > 0),
	"defense_multiplier" REAL NOT NULL CHECK("defense_multiplier" > 0),
	"item_multiplier" REAL NOT NULL CHECK("item_multiplier" > 0),
	PRIMARY KEY("lap")
);

CREATE TABLE IF NOT EXISTS "scores" (
	"id" INTEGER,
	"player_name" TEXT NOT NULL UNIQUE CHECK(length("player_name") BETWEEN 3 AND 20),
	"score" INTEGER NOT NULL DEFAULT 0 CHECK("score" >= 0),
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "saves" (
	"id" INTEGER,
	"player_name" TEXT NOT NULL UNIQUE CHECK(length("player_name") BETWEEN 3 AND 20),
	"score" INTEGER NOT NULL DEFAULT 0 CHECK("score" >= 0),
	PRIMARY KEY("id")
);

CREATE TABLE IF NOT EXISTS "save_equipe" (
	"id" INTEGER,
	"save_id" INTEGER NOT NULL,
	"character_id" INTEGER NOT NULL,
	"hp" INTEGER NOT NULL CHECK("hp" >= 0),
	"attack" INTEGER NOT NULL CHECK("attack" >= 0),
	"defense" INTEGER NOT NULL CHECK("defense" >= 0),
	PRIMARY KEY("id"),
	FOREIGN KEY ("save_id") REFERENCES "saves"("id")
	ON UPDATE NO ACTION ON DELETE CASCADE,
	FOREIGN KEY ("character_id") REFERENCES "characters"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION,
	CONSTRAINT "save_equipe_unique_0" UNIQUE ("save_id", "character_id")
);

CREATE TABLE IF NOT EXISTS "save_equipement" (
	"save_equipe_id" INTEGER NOT NULL,
	"item_id" INTEGER NOT NULL,
	PRIMARY KEY("save_equipe_id", "item_id"),
	FOREIGN KEY ("save_equipe_id") REFERENCES "save_equipe"("id")
	ON UPDATE NO ACTION ON DELETE CASCADE,
	FOREIGN KEY ("item_id") REFERENCES "items"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "save_monsters" (
	"id" INTEGER,
	"save_id" INTEGER NOT NULL,
	"monster_id" INTEGER NOT NULL,
	"hp" INTEGER NOT NULL CHECK("hp" >= 0),
	PRIMARY KEY("id"),
	FOREIGN KEY ("save_id") REFERENCES "saves"("id")
	ON UPDATE NO ACTION ON DELETE CASCADE,
	FOREIGN KEY ("monster_id") REFERENCES "monsters"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);

CREATE TABLE IF NOT EXISTS "save_inventaire" (
	"save_id" INTEGER NOT NULL,
	"item_id" INTEGER NOT NULL,
	"quantity" INTEGER NOT NULL DEFAULT 1 CHECK("quantity" > 0),
	PRIMARY KEY("save_id", "item_id"),
	FOREIGN KEY ("save_id") REFERENCES "saves"("id")
	ON UPDATE NO ACTION ON DELETE CASCADE,
	FOREIGN KEY ("item_id") REFERENCES "items"("id")
	ON UPDATE NO ACTION ON DELETE NO ACTION
);
