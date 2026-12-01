# ⚔️ Jeu de Combat par Vagues

Jeu en ligne de commande en Python orienté objet. Les personnages, les monstres, les objets, les vagues,
la difficulté, les scores et les sauvegardes sont stockés dans MongoDB.
Le joueur compose une équipe de 3 personnages et affronte des vagues de monstres jusqu'à la défaite.

La base de données existe aussi en SQL (SQLite) : scripts dans le dossier `sql/` et base prête à
l'emploi dans `db.db` (voir [Base de données SQL](#base-de-données-sql-sqlite)).

## Prérequis

- Python >= 3.8
- MongoDB démarré (par défaut sur `localhost:27017`)
- Les bibliothèques Python (pymongo, rich, InquirerPy) :

```bash
pip install -r requirements.txt
```

Pour utiliser un autre serveur MongoDB, définir la variable d'environnement `MONGO_URL`
(exemple : `mongodb://localhost:27017/`). Sans cette variable, `localhost:27017` est utilisé.

## Lancement

```bash
python db_init.py   # crée la base game_db (à faire une première fois)
python main.py      # lance le jeu
```

Si `main.py` affiche « La base game_db n'est pas remplie », c'est que `db_init.py` n'a pas été lancé
(ou qu'il a été lancé sur un autre serveur MongoDB).

> ⚠️ `db_init.py` supprime puis recrée **toutes** les collections, y compris les scores et les sauvegardes.
> Il faut le relancer après chaque mise à jour des données du jeu (monstres, objets, vagues...).

## Tests

```bash
python -m unittest discover tests
```

Les tests n'ont pas besoin de MongoDB.

## Structure du projet

```
Jeu_projet/
├── main.py                # Point d'entrée : lance Game().LaunchGame()
├── game.py                # Classe Game : menu, vagues, sauvegarde, chargement, leaderboard
├── vague.py               # Classe Vague : monstres de la vague et combat tour par tour
├── Player.py              # Classe Player : nom, score, équipe, inventaire
├── Entity.py              # Classe abstraite Entity : tout ce qui combat
├── character.py           # Classe Character (Entity) : personnage du joueur et son équipement
├── Enemy.py               # Classe Enemy (Entity) : monstre et son butin
├── item.py                # Classe abstraite Item
├── equipable.py           # Classe Equipable (Item) : arme, armure, accessoire
├── Consumable.py          # Classe Consumable (Item) : potion, élixir
├── Affichage.py           # Classe Affichage : efface l'écran et affiche les vues (rich)
├── vue.py                 # Fonctions de vue : chaque écran du jeu (rich + InquirerPy)
├── models.py              # Dataclasses des documents MongoDB (utilisées par db_init.py)
├── db_init.py             # Remplit la base game_db
├── uml.md                 # Diagramme de classes UML (Mermaid)
├── schema_jeu.excalidraw  # Schéma de la base de données et du déroulement
├── schema_jeu.png         # Image du schéma (visible directement sur GitHub)
├── tests/
│   └── test_models.py     # Tests unitaires (sans MongoDB)
├── sql/                   # Base de données en SQL (SQLite)
│   ├── schema.sql         # Création des 14 tables
│   ├── data.sql           # Données du jeu (mêmes données que db_init.py)
│   ├── init.sql           # Export SQL du diagramme drawDB
│   ├── BDD_Jeu_de_combat_par_vagues.md  # Diagramme des tables (Mermaid)
│   └── README.md          # Détail des tables et correspondance MongoDB -> SQL
├── db.db                  # Base SQLite créée avec sql/schema.sql et sql/data.sql
├── sqlite3.exe            # Programme SQLite pour Windows (ouvrir ou recréer db.db)
├── requirements.txt
└── README.md
```

## Base de données `game_db`

| Collection   | Champs                                                    | Contenu                                   |
|--------------|-----------------------------------------------------------|-------------------------------------------|
| `characters` | `name, hp, attack, defense`                               | 15 personnages jouables                   |
| `monsters`   | `name, hp, attack, defense, dropable`                     | 15 monstres (`dropable` = noms d'objets)  |
| `items`      | `name, description, item_type, rarity, effect, consumable` | 18 objets                                |
| `rarities`   | `name, drop_rate`                                         | commune 70 %, rare 25 %, épique 4 %, légendaire 1 % |
| `vagues`     | `start_number, end_number, monsters`                      | 6 groupes de vagues (vagues 1 à 30), les 15 monstres y sont |
| `difficulty` | `lap, health_multiplier, attack_multiplier, defense_multiplier, item_multiplier` | 10 tours |
| `scores`     | `player_name, score`                                      | meilleur score de chaque joueur (top 3 affiché) |
| `saves`      | `player_name, score, equipe, monsters, inventaire`        | une sauvegarde par partie en cours        |

Dans une sauvegarde, chaque personnage de `equipe` a `name, hp, attack, defense, equipement` :
`attack` et `defense` sont ses stats de base (avec l'Élixir de force s'il en a bu), sans l'équipement.

Schéma de la base de données et du déroulement d'une partie (source modifiable : `schema_jeu.excalidraw`,
à ouvrir sur [excalidraw.com](https://excalidraw.com)) :

![Schéma de la base de données et du déroulement](schema_jeu.png)

## Base de données SQL (SQLite)

La base `game_db` a été traduite en SQL : chaque collection devient une table, et chaque liste d'un
document (`dropable`, `monsters`, `equipe`, `equipement`, `inventaire`) devient une table de liaison.
Cela donne 14 tables reliées par des clés étrangères. Le jeu, lui, utilise toujours MongoDB.

- `db.db` : la base SQLite déjà remplie (14 tables, toutes les données du jeu).
- `sql/schema.sql` et `sql/data.sql` : les scripts qui créent et remplissent la base.
- `sql/README.md` : le détail des tables et le diagramme.

Ouvrir la base avec `sqlite3.exe` (Windows) :

```powershell
.\sqlite3.exe db.db
```

Recréer `db.db` à partir des scripts :

```powershell
.\sqlite3.exe db.db ".read sql/schema.sql" ".read sql/data.sql"
```

Le diagramme des tables est aussi dans drawDB : **Fichier → Importer depuis SQL**, puis `sql/schema.sql`.

## Déroulement d'une partie

1. **Menu principal** : Lancer Jeu / Charger Sauvegarde / Afficher LeaderBoard / Quitter.
2. **Nom du joueur** : 3 à 20 caractères affichables, pas déjà utilisé par un score ou une sauvegarde.
3. **Création de l'équipe** : le joueur choisit 3 personnages différents parmi les 15.
4. **Combat** : tous les monstres de la vague sont à battre.
   - Chaque personnage en vie joue : **Attaquer** (le joueur choisit le monstre) ou **Inventaire**
     (utiliser un objet sur un personnage).
   - Puis chaque monstre en vie attaque un personnage en vie au hasard.
   - Dégâts = ATK de l'attaquant − DEF de la cible (**minimum 1**). Les PV ne descendent pas sous 0.
5. **Victoire** : chaque monstre peut laisser tomber ses objets (chance = taux de la rareté × multiplicateur
   d'objets du tour), le score augmente de 1 et la vague suivante commence. Les PV ne sont pas rendus entre les vagues.
6. **Défaite** (tous les personnages à 0 PV) : le score final est affiché et enregistré
   (on garde le meilleur score du joueur), puis la sauvegarde de la partie est supprimée.

La partie est **sauvegardée automatiquement au début de chaque vague**. `Ctrl+C` quitte le jeu :
on reprend ensuite avec **Charger Sauvegarde**.

### Objets

L'inventaire affiche pour chaque objet sa rareté, sa description et ses effets.

- **Consumable** (potions, élixir) : utilisé une fois puis retiré de l'inventaire.
  `hp` soigne (sans dépasser les PV max) ; une potion peut aussi **relever un personnage K.O.**
  `attack` / `defense` augmentent la stat du personnage pour le reste de la partie (c'est sauvegardé).
- **Equipable** : un seul objet par emplacement (`arme`, `armure`, `accessoire`).
  Équiper un objet à la place d'un autre renvoie l'ancien dans l'inventaire.
  L'attaque, la défense et les PV max d'un personnage sont calculés : stat de base + bonus de son équipement.
  Un bonus `hp` sur un objet équipé (Bâton de l'archimage) augmente les PV max, pas les PV actuels.

| Objet                 | Type        | Rareté     | Effet                | Lâché par                                  |
|-----------------------|-------------|------------|----------------------|--------------------------------------------|
| Potion de soin        | consommable | commune    | PV +50               | Goblin, Zombie, Squelette, Araignée géante |
| Grande potion de soin | consommable | rare       | PV +150              | Minotaure                                  |
| Élixir de force       | consommable | rare       | ATK +10              | Liche                                      |
| Épée en fer rouillée  | arme        | commune    | ATK +5               | Goblin, Orc, Troll, Squelette              |
| Arc long              | arme        | rare       | ATK +12              | Vampire                                    |
| Hache de guerre       | arme        | rare       | ATK +15              | Minotaure                                  |
| Dague empoisonnée     | arme        | épique     | ATK +20              | Vampire, Loup-Garou                        |
| Excalibur             | arme        | légendaire | ATK +150, DEF -50    | Dragon, Hydre                              |
| Lame Vorpaline        | arme        | légendaire | ATK +200, DEF -500   | Dragon                                     |
| Bâton de l'archimage  | arme        | légendaire | ATK +120, PV max +50 | Liche                                      |
| Bouclier en bois      | armure      | commune    | DEF +3               | Orc, Dragon, Zombie                        |
| Casque en fer         | armure      | commune    | DEF +4               | Araignée géante, Gargouille                |
| Bottes de vitesse     | armure      | rare       | DEF +5, ATK +5       | Loup-Garou                                 |
| Bouclier en acier     | armure      | rare       | DEF +10              | Troll, Golem, Gargouille                   |
| Bouclier en mithril   | armure      | épique     | DEF +20              | Golem                                      |
| Cape d'invisibilité   | armure      | épique     | DEF +20              | Spectre                                    |
| Anneau magique        | accessoire  | rare       | ATK +10, DEF +5      | Spectre                                    |
| Amulette du dragon    | accessoire  | épique     | ATK +15, DEF +15     | Hydre                                      |

### Vagues

Après la vague 30, on recommence à la vague 1 avec le **tour** suivant : les PV, l'attaque et la défense
des monstres sont multipliés selon la collection `difficulty` (le tour 10 reste appliqué au-delà de la vague 300).

| Vagues   | Monstres (PV / ATK / DEF)                                                        |
|----------|----------------------------------------------------------------------------------|
| 1 à 5    | Goblin (50 / 10 / 5) + Orc (120 / 20 / 8)                                        |
| 6 à 10   | Zombie (70 / 12 / 6) + Squelette (90 / 15 / 7) + Araignée géante (80 / 14 / 6)   |
| 11 à 15  | Troll (200 / 25 / 15) + Spectre (100 / 18 / 10) + Gargouille (160 / 20 / 22)     |
| 16 à 20  | Golem (250 / 30 / 25) + Vampire (150 / 22 / 12)                                  |
| 21 à 25  | Loup-Garou (180 / 28 / 18) + Minotaure (220 / 27 / 16) + Liche (200 / 32 / 14)   |
| 26 à 30  | Dragon (300 / 35 / 20) + Hydre (280 / 33 / 19)                                   |

| Tour | Vagues     | PV   | ATK  | DEF   | Objets |
|------|------------|------|------|-------|--------|
| 1    | 1 à 30     | x1.0 | x1.0 | x1.0  | x1.0   |
| 2    | 31 à 60    | x1.2 | x1.1 | x1.1  | x1.0   |
| 3    | 61 à 90    | x1.5 | x1.3 | x1.2  | x1.0   |
| 4    | 91 à 120   | x1.8 | x1.5 | x1.35 | x1.1   |
| 5    | 121 à 150  | x2.2 | x1.8 | x1.5  | x1.2   |
| 6    | 151 à 180  | x2.7 | x2.1 | x1.7  | x1.3   |
| 7    | 181 à 210  | x3.3 | x2.5 | x1.9  | x1.4   |
| 8    | 211 à 240  | x4.0 | x3.0 | x2.2  | x1.5   |
| 9    | 241 à 270  | x5.0 | x3.6 | x2.5  | x1.6   |
| 10   | 271 à 300  | x6.0 | x4.2 | x2.8  | x1.8   |

## Personnages

| Nom          | PV  | ATK | DEF |
|--------------|-----|-----|-----|
| Guerrier     | 100 | 15  | 10  |
| Mage         | 80  | 20  | 5   |
| Archer       | 90  | 18  | 7   |
| Voleur       | 85  | 22  | 8   |
| Paladin      | 110 | 14  | 12  |
| Sorcier      | 70  | 25  | 3   |
| Chevalier    | 120 | 17  | 15  |
| Moine        | 95  | 19  | 9   |
| Berserker    | 105 | 23  | 6   |
| Chasseur     | 100 | 16  | 11  |
| Druide       | 90  | 18  | 8   |
| Nécromancien | 75  | 24  | 4   |
| Barde        | 85  | 15  | 6   |
| Samouraï     | 100 | 21  | 10  |
| Templier     | 115 | 16  | 14  |
