-- =====================================================================
-- Données du jeu (mêmes données que db_init.py)
-- À lancer après schema.sql :  sqlite3 game.db < sql/data.sql
-- Fichier généré à partir de db_init.py.
-- =====================================================================

PRAGMA foreign_keys = ON;
BEGIN TRANSACTION;

-- Raretés
INSERT INTO rarities (id, name, drop_rate) VALUES
    (1, 'commune', 0.7),
    (2, 'rare', 0.25),
    (3, 'épique', 0.04),
    (4, 'légendaire', 0.01);

-- Objets (effect -> effect_hp, effect_attack, effect_defense)
INSERT INTO items (id, name, description, item_type, rarity_id, effect_hp, effect_attack, effect_defense, consumable) VALUES
    (1, 'Potion de soin', 'Une petite fiole rouge qui referme les blessures.', 'consommable', 1, 50, 0, 0, 1),
    (2, 'Épée en fer rouillée', 'Une vieille lame, mais elle coupe encore.', 'arme', 1, 0, 5, 0, 0),
    (3, 'Bouclier en bois', 'Un simple bouclier de planches.', 'armure', 1, 0, 0, 3, 0),
    (4, 'Anneau magique', 'Un anneau qui renforce son porteur.', 'accessoire', 2, 0, 10, 5, 0),
    (5, 'Bouclier en acier', 'Un bouclier solide forgé en acier.', 'armure', 2, 0, 0, 10, 0),
    (6, 'Arc long', 'Un grand arc qui tire loin et fort.', 'arme', 2, 0, 12, 0, 0),
    (7, 'Dague empoisonnée', 'Une lame enduite d''un poison mortel.', 'arme', 3, 0, 20, 0, 0),
    (8, 'Bouclier en mithril', 'Léger comme une plume, dur comme le diamant.', 'armure', 3, 0, 0, 20, 0),
    (9, 'Excalibur', 'L''épée légendaire, mais elle laisse la garde ouverte.', 'arme', 4, 0, 150, -50, 0),
    (10, 'Cape d''invisibilité', 'Les ennemis ont du mal à vous toucher.', 'armure', 3, 0, 0, 20, 0),
    (11, 'Bottes de vitesse', 'Pour frapper et esquiver plus vite.', 'armure', 2, 0, 5, 5, 0),
    (12, 'Lame Vorpaline', 'Une lame maudite qui laisse son porteur sans défense.', 'arme', 4, 0, 200, -500, 0),
    (13, 'Grande potion de soin', 'Une grande fiole qui soigne les blessures graves.', 'consommable', 2, 150, 0, 0, 1),
    (14, 'Élixir de force', 'Augmente l''attaque pour le reste de la partie.', 'consommable', 2, 0, 10, 0, 1),
    (15, 'Hache de guerre', 'Une lourde hache à deux mains.', 'arme', 2, 0, 15, 0, 0),
    (16, 'Casque en fer', 'Protège la tête des coups.', 'armure', 1, 0, 0, 4, 0),
    (17, 'Amulette du dragon', 'Une écaille de dragon qui donne force et protection.', 'accessoire', 3, 0, 15, 15, 0),
    (18, 'Bâton de l''archimage', 'Le bâton d''un grand mage, qui augmente aussi les PV max.', 'arme', 4, 50, 120, 0, 0);

-- Personnages
INSERT INTO characters (id, name, hp, attack, defense) VALUES
    (1, 'Guerrier', 100, 15, 10),
    (2, 'Mage', 80, 20, 5),
    (3, 'Archer', 90, 18, 7),
    (4, 'Voleur', 85, 22, 8),
    (5, 'Paladin', 110, 14, 12),
    (6, 'Sorcier', 70, 25, 3),
    (7, 'Chevalier', 120, 17, 15),
    (8, 'Moine', 95, 19, 9),
    (9, 'Berserker', 105, 23, 6),
    (10, 'Chasseur', 100, 16, 11),
    (11, 'Druide', 90, 18, 8),
    (12, 'Nécromancien', 75, 24, 4),
    (13, 'Barde', 85, 15, 6),
    (14, 'Samouraï', 100, 21, 10),
    (15, 'Templier', 115, 16, 14);

-- Monstres
INSERT INTO monsters (id, name, hp, attack, defense) VALUES
    (1, 'Goblin', 50, 10, 5),
    (2, 'Orc', 120, 20, 8),
    (3, 'Dragon', 300, 35, 20),
    (4, 'Zombie', 70, 12, 6),
    (5, 'Troll', 200, 25, 15),
    (6, 'Spectre', 100, 18, 10),
    (7, 'Golem', 250, 30, 25),
    (8, 'Vampire', 150, 22, 12),
    (9, 'Loup-Garou', 180, 28, 18),
    (10, 'Squelette', 90, 15, 7),
    (11, 'Araignée géante', 80, 14, 6),
    (12, 'Minotaure', 220, 27, 16),
    (13, 'Liche', 200, 32, 14),
    (14, 'Hydre', 280, 33, 19),
    (15, 'Gargouille', 160, 20, 22);

-- Butin de chaque monstre
INSERT INTO monster_dropables (monster_id, item_id) VALUES
    (1, 1),  -- Goblin -> Potion de soin
    (1, 2),  -- Goblin -> Épée en fer rouillée
    (2, 2),  -- Orc -> Épée en fer rouillée
    (2, 3),  -- Orc -> Bouclier en bois
    (3, 3),  -- Dragon -> Bouclier en bois
    (3, 9),  -- Dragon -> Excalibur
    (3, 12),  -- Dragon -> Lame Vorpaline
    (4, 1),  -- Zombie -> Potion de soin
    (4, 3),  -- Zombie -> Bouclier en bois
    (5, 2),  -- Troll -> Épée en fer rouillée
    (5, 5),  -- Troll -> Bouclier en acier
    (6, 4),  -- Spectre -> Anneau magique
    (6, 10),  -- Spectre -> Cape d'invisibilité
    (7, 5),  -- Golem -> Bouclier en acier
    (7, 8),  -- Golem -> Bouclier en mithril
    (8, 6),  -- Vampire -> Arc long
    (8, 7),  -- Vampire -> Dague empoisonnée
    (9, 7),  -- Loup-Garou -> Dague empoisonnée
    (9, 11),  -- Loup-Garou -> Bottes de vitesse
    (10, 1),  -- Squelette -> Potion de soin
    (10, 2),  -- Squelette -> Épée en fer rouillée
    (11, 1),  -- Araignée géante -> Potion de soin
    (11, 16),  -- Araignée géante -> Casque en fer
    (12, 15),  -- Minotaure -> Hache de guerre
    (12, 13),  -- Minotaure -> Grande potion de soin
    (13, 14),  -- Liche -> Élixir de force
    (13, 18),  -- Liche -> Bâton de l'archimage
    (14, 17),  -- Hydre -> Amulette du dragon
    (14, 9),  -- Hydre -> Excalibur
    (15, 5),  -- Gargouille -> Bouclier en acier
    (15, 16);  -- Gargouille -> Casque en fer

-- Groupes de vagues
INSERT INTO vagues (id, start_number, end_number) VALUES
    (1, 1, 5),
    (2, 6, 10),
    (3, 11, 15),
    (4, 16, 20),
    (5, 21, 25),
    (6, 26, 30);

-- Monstres de chaque groupe de vagues
INSERT INTO vague_monsters (vague_id, monster_id) VALUES
    (1, 1),  -- vagues 1-5 -> Goblin
    (1, 2),  -- vagues 1-5 -> Orc
    (2, 4),  -- vagues 6-10 -> Zombie
    (2, 10),  -- vagues 6-10 -> Squelette
    (2, 11),  -- vagues 6-10 -> Araignée géante
    (3, 5),  -- vagues 11-15 -> Troll
    (3, 6),  -- vagues 11-15 -> Spectre
    (3, 15),  -- vagues 11-15 -> Gargouille
    (4, 7),  -- vagues 16-20 -> Golem
    (4, 8),  -- vagues 16-20 -> Vampire
    (5, 9),  -- vagues 21-25 -> Loup-Garou
    (5, 12),  -- vagues 21-25 -> Minotaure
    (5, 13),  -- vagues 21-25 -> Liche
    (6, 3),  -- vagues 26-30 -> Dragon
    (6, 14);  -- vagues 26-30 -> Hydre

-- Multiplicateurs de chaque tour
INSERT INTO difficulty (lap, health_multiplier, attack_multiplier, defense_multiplier, item_multiplier) VALUES
    (1, 1.0, 1.0, 1.0, 1.0),
    (2, 1.2, 1.1, 1.1, 1.0),
    (3, 1.5, 1.3, 1.2, 1.0),
    (4, 1.8, 1.5, 1.35, 1.1),
    (5, 2.2, 1.8, 1.5, 1.2),
    (6, 2.7, 2.1, 1.7, 1.3),
    (7, 3.3, 2.5, 1.9, 1.4),
    (8, 4.0, 3.0, 2.2, 1.5),
    (9, 5.0, 3.6, 2.5, 1.6),
    (10, 6.0, 4.2, 2.8, 1.8);

-- Scores d'exemple
INSERT INTO scores (id, player_name, score) VALUES
    (1, 'Player1', 100),
    (2, 'Player2', 200),
    (3, 'Player3', 150);

-- Sauvegardes d'exemple
INSERT INTO saves (id, player_name, score) VALUES
    (1, 'Player4', 100),
    (2, 'Player5', 200),
    (3, 'Player6', 150);

-- Équipe de chaque sauvegarde (hp = PV actuels, attack/defense = stats de base)
INSERT INTO save_equipe (id, save_id, character_id, hp, attack, defense) VALUES
    (1, 1, 1, 100, 15, 10),  -- Player4 : Guerrier
    (2, 1, 2, 80, 20, 5),  -- Player4 : Mage
    (3, 1, 3, 90, 18, 7),  -- Player4 : Archer
    (4, 2, 5, 110, 14, 12),  -- Player5 : Paladin
    (5, 2, 6, 60, 25, 3),  -- Player5 : Sorcier
    (6, 2, 4, 85, 22, 8),  -- Player5 : Voleur
    (7, 3, 7, 120, 17, 15),  -- Player6 : Chevalier
    (8, 3, 11, 90, 18, 8),  -- Player6 : Druide
    (9, 3, 8, 95, 19, 9);  -- Player6 : Moine

-- Équipement des personnages sauvegardés
INSERT INTO save_equipement (save_equipe_id, item_id) VALUES
    (1, 2),  -- Player4 / Guerrier : Épée en fer rouillée
    (1, 3),  -- Player4 / Guerrier : Bouclier en bois
    (2, 4),  -- Player4 / Mage : Anneau magique
    (3, 6),  -- Player4 / Archer : Arc long
    (4, 5),  -- Player5 / Paladin : Bouclier en acier
    (5, 17),  -- Player5 / Sorcier : Amulette du dragon
    (6, 7),  -- Player5 / Voleur : Dague empoisonnée
    (7, 8),  -- Player6 / Chevalier : Bouclier en mithril
    (7, 15),  -- Player6 / Chevalier : Hache de guerre
    (8, 11);  -- Player6 / Druide : Bottes de vitesse

-- Monstres de la vague en cours (PV actuels)
INSERT INTO save_monsters (save_id, monster_id, hp) VALUES
    (1, 5, 360),  -- Player4 : Troll
    (1, 6, 180),  -- Player4 : Spectre
    (1, 15, 288),  -- Player4 : Gargouille
    (2, 9, 594),  -- Player5 : Loup-Garou
    (2, 12, 726),  -- Player5 : Minotaure
    (2, 13, 660),  -- Player5 : Liche
    (3, 1, 135),  -- Player6 : Goblin
    (3, 2, 324);  -- Player6 : Orc

-- Inventaire de chaque sauvegarde
INSERT INTO save_inventaire (save_id, item_id, quantity) VALUES
    (1, 1, 2),  -- Player4 : 2 x Potion de soin
    (2, 13, 1),  -- Player5 : 1 x Grande potion de soin
    (2, 14, 1),  -- Player5 : 1 x Élixir de force
    (3, 1, 1);  -- Player6 : 1 x Potion de soin

COMMIT;
