"""
Tests unitaires (aucune base MongoDB nécessaire).
    python -m unittest discover tests
"""

import contextlib
import io
import os
import runpy
import sys
import unittest
from unittest import mock

sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

from Entity import Entity  # noqa: E402
from character import Character  # noqa: E402
from Enemy import Enemy  # noqa: E402
from item import Item  # noqa: E402
from equipable import Equipable  # noqa: E402
from Consumable import Consumable  # noqa: E402
from Player import Player, TEAM_SIZE  # noqa: E402
from vague import Vague, en_vie  # noqa: E402
import game  # noqa: E402
import vue  # noqa: E402


def equipable(name, slot, stats, dropRate=100):
	return Equipable(name, "", dropRate, "commune", slot, stats)


def consommable(name, stats):
	return Consumable(name, "", 100, "commune", "consommable", stats)


# Fausse collection MongoDB : find(), find_one(filtre) et find_one(sort=...)
class FausseCollection:

	def __init__(self, docs):
		self.docs = docs

	def find(self):
		return list(self.docs)

	def count_documents(self, filtre):
		return len(self.docs)

	def insert_one(self, doc):
		self.docs.append(doc)

	def delete_one(self, filtre):
		doc = self.find_one(filtre)
		if doc is not None:
			self.docs.remove(doc)

	def find_one(self, filtre=None, sort=None):
		docs = []
		for doc in self.docs:
			if all(doc.get(cle) == valeur for cle, valeur in (filtre or {}).items()):
				docs.append(doc)
		if sort:
			cle, sens = sort[0]
			docs.sort(key=lambda doc: doc[cle], reverse=sens < 0)
		return docs[0] if docs else None


class TestEntity(unittest.TestCase):

	def test_heritage(self):
		self.assertTrue(issubclass(Character, Entity))
		self.assertTrue(issubclass(Enemy, Entity))
		self.assertTrue(issubclass(Equipable, Item))
		self.assertTrue(issubclass(Consumable, Item))

	def test_playturn_abstraite(self):
		with self.assertRaises(NotImplementedError):
			Entity("x", 10, 1, 1).PlayTurn(None)

	def test_degats_minimum_1_et_pv_entre_0_et_max(self):
		perso = Character("Guerrier", 100, 15, 10)
		monstre = Enemy("Goblin", 50, 10, 5, [])
		perso.PlayTurn(monstre)
		self.assertEqual(monstre.hp, 40)
		monstre.PlayTurn(perso)
		self.assertEqual(perso.hp, 99)
		perso.TakeDamage(500)
		self.assertEqual(perso.hp, 0)
		self.assertFalse(perso.IsAlive())
		perso.Heal(500)
		self.assertEqual(perso.hp, perso.maxHp)


class TestCharacter(unittest.TestCase):

	def test_attack_defense_derivees(self):
		perso = Character("Guerrier", 100, 15, 10)
		epee = equipable("Épée", "arme", {"attack": 5})
		bouclier = equipable("Bouclier", "armure", {"defense": 3})
		perso.EquipItem(epee)
		perso.EquipItem(bouclier)
		self.assertEqual(perso.attack, 20)
		self.assertEqual(perso.defense, 13)
		perso.UnequipItem(epee)
		self.assertEqual(perso.attack, 15)

	def test_un_objet_par_emplacement(self):
		perso = Character("Guerrier", 100, 15, 10)
		epee = equipable("Épée", "arme", {"attack": 5})
		perso.EquipItem(epee)
		perso.EquipItem(equipable("Arc", "arme", {"attack": 12}))
		self.assertEqual(perso.equipement, [epee])
		self.assertFalse(perso.IsSlotAvailable("arme"))
		self.assertTrue(perso.IsSlotAvailable("armure"))
		self.assertIs(perso.GetEquipment("arme"), epee)
		self.assertIsNone(perso.GetEquipment("armure"))

	def test_elixir_sur_perso_equipe(self):
		perso = Character("Guerrier", 100, 15, 10)
		epee = equipable("Épée", "arme", {"attack": 5})
		perso.EquipItem(epee)
		consommable("Élixir de force", {"attack": 10}).Use(perso)
		self.assertEqual(perso.attack, 30)
		perso.UnequipItem(epee)
		self.assertEqual(perso.attack, 25)

	def test_pv_max_derives(self):
		perso = Character("Mage", 80, 20, 5)
		baton = equipable("Bâton", "arme", {"attack": 120, "hp": 50})
		perso.TakeDamage(30)
		perso.EquipItem(baton)
		self.assertEqual((perso.hp, perso.maxHp, perso.attack), (50, 130, 140))
		perso.Heal(500)
		self.assertEqual(perso.hp, 130)
		perso.UnequipItem(baton)
		self.assertEqual((perso.hp, perso.maxHp), (80, 80))

	def test_project_damage(self):
		perso = Character("Mage", 80, 20, 5)
		self.assertEqual(perso.ProjectDamage(Enemy("Golem", 250, 30, 25, [])), 1)
		self.assertEqual(perso.ProjectDamage(Enemy("Goblin", 50, 10, 5, [])), 15)


class TestPlayer(unittest.TestCase):

	def test_equipe_complete(self):
		joueur = Player("Bob")
		joueur.CreateTeam()
		for i in range(TEAM_SIZE):
			joueur.PickCharacter(Character(f"P{i}", 10, 1, 1))
		self.assertIsNone(joueur.PickCharacter(Character("En trop", 10, 1, 1)))
		self.assertEqual(len(joueur.team), TEAM_SIZE)
		self.assertTrue(joueur.IsTeamAlive())
		for perso in joueur.team:
			perso.TakeDamage(100)
		self.assertFalse(joueur.IsTeamAlive())

	def test_useitem_consommable(self):
		joueur = Player("Bob")
		perso = Character("Mage", 80, 20, 5)
		potion = consommable("Potion", {"hp": 50})
		joueur.inventory = [potion]
		perso.TakeDamage(60)
		joueur.UseItem(potion, perso)
		self.assertEqual(perso.hp, 70)
		self.assertEqual(joueur.CheckInventory(), [])

	def test_useitem_equipable_echange(self):
		joueur = Player("Bob")
		perso = Character("Mage", 80, 20, 5)
		epee = equipable("Épée", "arme", {"attack": 5})
		arc = equipable("Arc", "arme", {"attack": 12})
		joueur.inventory = [epee, arc]
		joueur.UseItem(epee, perso)
		joueur.UseItem(arc, perso)
		self.assertEqual(perso.equipement, [arc])
		self.assertEqual(perso.attack, 32)
		self.assertEqual(joueur.inventory, [epee])


class TestEnemy(unittest.TestCase):

	def test_droploot(self):
		toujours = equipable("A", "arme", {}, dropRate=100)
		jamais = equipable("B", "arme", {}, dropRate=0)
		monstre = Enemy("Goblin", 50, 10, 5, [toujours, jamais])
		for _ in range(100):
			self.assertEqual(monstre.DropLoot(), [toujours])

	def test_droploot_multiplicateur(self):
		objet = equipable("A", "arme", {}, dropRate=50)
		monstre = Enemy("Goblin", 50, 10, 5, [objet])
		for _ in range(100):
			self.assertEqual(monstre.DropLoot(2), [objet])


class TestVague(unittest.TestCase):

	def test_pickenemies(self):
		vague = Vague()
		vague.PickEnemies({"start_number": 1, "end_number": 5, "monsters": [
			{"name": "Goblin", "hp": 50, "attack": 10, "defense": 5, "dropable": []},
			{"name": "Orc", "hp": 120, "attack": 20, "defense": 8, "dropable": []}]})
		self.assertEqual([monstre.name for monstre in vague.monsters], ["Goblin", "Orc"])
		vague.monsters[0].TakeDamage(999)
		self.assertEqual(en_vie(vague.monsters), [vague.monsters[1]])

	def test_getdifficulty(self):
		vague = Vague()
		for numero, lap in [(1, 1), (30, 1), (31, 2), (60, 2), (61, 3)]:
			vague.vague_actuel = numero
			self.assertEqual(vague.GetDifficulty(), lap)

	# Le joueur attaque toujours le premier monstre en vie (aucune saisie clavier)
	@mock.patch("Affichage.os.system")
	@mock.patch("vue.VueInfoTour")
	@mock.patch("vue.VueChoixCible", side_effect=lambda team, perso, ennemis: ennemis[0])
	@mock.patch("vue.VueTourJoueur", return_value=1)
	def test_playvague(self, *mocks):
		joueur = Player("Bob")
		joueur.team = [Character("Guerrier", 100, 15, 10), Character("Mage", 80, 20, 5)]
		vague = Vague()
		vague.monsters = [Enemy("Goblin", 50, 10, 5, []), Enemy("Orc", 120, 20, 8, [])]
		self.assertTrue(vague.PlayVague(joueur))
		self.assertEqual(en_vie(vague.monsters), [])

		vague.monsters = [Enemy("Dragon", 3000, 500, 500, [])]
		self.assertFalse(vague.PlayVague(joueur))
		self.assertFalse(joueur.IsTeamAlive())


class TestGame(unittest.TestCase):

	def setUp(self):
		self.db = {
			"rarities": FausseCollection([{"name": "commune", "drop_rate": 0.7},
										  {"name": "rare", "drop_rate": 0.25}]),
			"items": FausseCollection([
				{"name": "Potion de soin", "item_type": "consommable", "rarity": "commune",
				 "effect": {"hp": 50}, "consumable": True},
				{"name": "Arc long", "item_type": "arme", "rarity": "rare",
				 "effect": {"attack": 12}, "consumable": False}]),
			"difficulty": FausseCollection([
				{"lap": 1, "health_multiplier": 1.0, "attack_multiplier": 1.0,
				 "defense_multiplier": 1.0, "item_multiplier": 1.0},
				{"lap": 2, "health_multiplier": 1.2, "attack_multiplier": 1.1,
				 "defense_multiplier": 1.1, "item_multiplier": 1.0}]),
			"scores": FausseCollection([{"player_name": "Alice", "score": 4}]),
			"saves": FausseCollection([{"player_name": "Paul", "score": 2}]),
		}

	def test_creer_items(self):
		items = game.creer_items(self.db)
		self.assertIsInstance(items["Potion de soin"], Consumable)
		self.assertIsInstance(items["Arc long"], Equipable)
		self.assertEqual(items["Potion de soin"].dropRate, 70)
		self.assertEqual(items["Arc long"].dropRate, 25)
		self.assertEqual(items["Arc long"].stats, {"attack": 12})

	def test_difficulte(self):
		self.assertEqual(game.get_difficulte(self.db, 2)["lap"], 2)
		self.assertEqual(game.get_difficulte(self.db, 50)["lap"], 2)
		monstre = {"name": "Goblin", "hp": 50, "attack": 10, "defense": 5}
		game.appliquer_difficulte(monstre, game.get_difficulte(self.db, 2))
		self.assertEqual((monstre["hp"], monstre["attack"], monstre["defense"]), (60, 11, 6))

	def test_collections_vides(self):
		self.assertEqual(game.collections_vides({nom: FausseCollection([{"x": 1}]) for nom in game.COLLECTIONS}), [])
		base_vide = {nom: FausseCollection([]) for nom in game.COLLECTIONS}
		self.assertEqual(game.collections_vides(base_vide), game.COLLECTIONS)

	def test_nom_valide(self):
		self.assertTrue(game.nom_valide(self.db, "Bob"))
		self.assertFalse(game.nom_valide(self.db, "Bo"))
		self.assertFalse(game.nom_valide(self.db, "B" * 21))
		self.assertFalse(game.nom_valide(self.db, "\x1b[B"))
		self.assertFalse(game.nom_valide(self.db, "Alice"))
		self.assertFalse(game.nom_valide(self.db, "Paul"))


class TestSauvegarde(unittest.TestCase):

	def setUp(self):
		self.db = {
			"rarities": FausseCollection([{"name": "commune", "drop_rate": 0.7},
										  {"name": "légendaire", "drop_rate": 0.01}]),
			"items": FausseCollection([
				{"name": "Élixir de force", "description": "Force", "item_type": "consommable",
				 "rarity": "commune", "effect": {"attack": 10}, "consumable": True},
				{"name": "Bâton de l'archimage", "description": "Bâton", "item_type": "arme",
				 "rarity": "légendaire", "effect": {"attack": 120, "hp": 50}, "consumable": False},
				{"name": "Potion de soin", "description": "Soin", "item_type": "consommable",
				 "rarity": "commune", "effect": {"hp": 50}, "consumable": True}]),
			"characters": FausseCollection([{"name": "Mage", "hp": 80, "attack": 20, "defense": 5},
											{"name": "Moine", "hp": 95, "attack": 19, "defense": 9}]),
			"monsters": FausseCollection([{"name": "Goblin", "hp": 50, "attack": 10, "defense": 5,
										   "dropable": ["Potion de soin"]}]),
			"difficulty": FausseCollection([
				{"lap": 1, "health_multiplier": 1.0, "attack_multiplier": 1.0,
				 "defense_multiplier": 1.0, "item_multiplier": 1.0},
				{"lap": 2, "health_multiplier": 1.2, "attack_multiplier": 1.1,
				 "defense_multiplier": 1.1, "item_multiplier": 1.0}]),
			"saves": FausseCollection([]),
		}

	# Sauvegarder puis recharger redonne exactement la même partie (élixir, équipement, PV, monstres)
	@mock.patch("game.pymongo.MongoClient")
	@mock.patch("Affichage.os.system")
	@mock.patch("vue.VueChargerSauvegarde", return_value=0)
	def test_aller_retour(self, *mocks):
		items = game.creer_items(self.db)
		jeu = game.Game()
		jeu.mongoClient = {"game_db": self.db}
		joueur = Player("Bob")
		mage, moine = Character("Mage", 80, 20, 5), Character("Moine", 95, 19, 9)
		joueur.team = [mage, moine]
		joueur.inventory = [items["Élixir de force"], items["Bâton de l'archimage"], items["Potion de soin"]]
		joueur.UseItem(items["Élixir de force"], mage)
		joueur.UseItem(items["Bâton de l'archimage"], mage)
		mage.Heal(500)
		moine.TakeDamage(40)
		joueur.score = 31
		jeu.player = joueur
		jeu.vague = Vague()
		jeu.vague.vague_actuel = 32
		jeu.vague.monsters = [Enemy("Goblin", 60, 11, 6, [])]
		jeu.vague.monsters[0].TakeDamage(20)

		jeu.SaveGame()
		jeu.player, jeu.vague = None, None
		jeu.LoadGame()

		mage, moine = jeu.player.team
		self.assertEqual((mage.attack, mage.defense, mage.hp, mage.maxHp), (150, 5, 130, 130))
		self.assertEqual([item.name for item in mage.equipement], ["Bâton de l'archimage"])
		self.assertEqual((moine.hp, moine.maxHp, moine.attack), (55, 95, 19))
		self.assertEqual([item.name for item in jeu.player.inventory], ["Potion de soin"])
		self.assertEqual((jeu.player.score, jeu.vague.vague_actuel), (31, 32))
		goblin = jeu.vague.monsters[0]
		self.assertEqual((goblin.hp, goblin.maxHp, goblin.attack, goblin.defense), (40, 60, 11, 6))
		self.assertEqual(goblin.dropables[0].name, "Potion de soin")


class TestVue(unittest.TestCase):

	def test_message_objet(self):
		baton = Equipable("Bâton", "Un bâton.", 1, "légendaire", "arme", {"attack": 120, "hp": 50})
		potion = Consumable("Potion", "Une fiole.", 70, "commune", "consommable", {"hp": 50})
		self.assertEqual(vue.create_item_message(baton), "Bâton (légendaire) - Un bâton. [ATK +120, PV max +50]")
		self.assertEqual(vue.create_item_message(potion), "Potion (commune) - Une fiole. [PV +50]")


# python Consumable.py et python equipable.py affichent un petit test
class TestFichiersSeuls(unittest.TestCase):

	def lancer(self, fichier):
		sortie = io.StringIO()
		with contextlib.redirect_stdout(sortie):
			runpy.run_path(os.path.join(os.path.dirname(__file__), "..", fichier), run_name="__main__")
		return sortie.getvalue()

	def test_consumable(self):
		sortie = self.lancer("Consumable.py")
		self.assertIn("Après Potion de soin : 80/100 PV", sortie)
		self.assertIn("100/100 PV (jamais plus que le maximum)", sortie)
		self.assertIn("Après Élixir de force : ATK 25", sortie)

	def test_equipable(self):
		sortie = self.lancer("equipable.py")
		self.assertIn("ATK 25, DEF 8", sortie)
		self.assertIn("refusé, l'emplacement arme est déjà pris : ATK 25", sortie)
		self.assertIn("ATK 140, 80/130 PV", sortie)


if __name__ == "__main__":
	unittest.main()
