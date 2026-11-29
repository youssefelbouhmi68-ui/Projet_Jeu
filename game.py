import os
import pymongo

import vue as Vue
from Affichage import Affichage
from character import Character
from Enemy import Enemy
from equipable import Equipable
from Consumable import Consumable
from Player import Player, TEAM_SIZE
from vague import Vague, VAGUES_PAR_TOUR

affichage = Affichage()


# Dictionnaire nom -> Item (collections items et rarities de la base)
def creer_items(db):
	taux = {}
	for rarete in db["rarities"].find():
		taux[rarete["name"]] = int(rarete["drop_rate"] * 100)

	items = {}
	for doc in db["items"].find():
		description = doc.get("description", "")
		if doc["consumable"]:
			items[doc["name"]] = Consumable(doc["name"], description, taux[doc["rarity"]],
											doc["rarity"], doc["item_type"], doc["effect"])
		else:
			items[doc["name"]] = Equipable(doc["name"], description, taux[doc["rarity"]],
										   doc["rarity"], doc["item_type"], doc["effect"])
	return items


# Document de la collection difficulty pour ce tour (lap)
# Au-delà du dernier tour de la collection, on garde le plus difficile
def get_difficulte(db, lap):
	difficulte = db["difficulty"].find_one({"lap": lap})
	if difficulte is None:
		difficulte = db["difficulty"].find_one(sort=[("lap", pymongo.DESCENDING)])
	return difficulte


# Multiplie les stats d'un document monstre par les multiplicateurs du tour
def appliquer_difficulte(monstre, difficulte):
	monstre["hp"] = round(monstre["hp"] * difficulte["health_multiplier"])
	monstre["attack"] = round(monstre["attack"] * difficulte["attack_multiplier"])
	monstre["defense"] = round(monstre["defense"] * difficulte["defense_multiplier"])


# Collections remplies par db_init.py dont le jeu a besoin
COLLECTIONS = ["characters", "monsters", "items", "rarities", "vagues", "difficulty"]


# Retourne les collections vides (la base n'a pas été remplie avec db_init.py)
def collections_vides(db):
	vides = []
	for nom in COLLECTIONS:
		if db[nom].count_documents({}) == 0:
			vides.append(nom)
	return vides


# Nom de 3 à 20 caractères affichables, pas déjà pris par un score ou par une sauvegarde
# isprintable : refuse les caractères invisibles (ex : une flèche du clavier tapée par erreur)
def nom_valide(db, nom):
	if len(nom) < 3 or len(nom) > 20 or not nom.isprintable():
		return False
	if db["scores"].find_one({"player_name": nom}) or db["saves"].find_one({"player_name": nom}):
		return False
	return True


class Game:

	def __init__(self):
		self.player = None
		self.mongoClient = pymongo.MongoClient(os.getenv("MONGO_URL"), serverSelectionTimeoutMS=5000)
		self.vague = Vague()

	# Menu principal puis boucle de jeu
	def LaunchGame(self):
		db = self.mongoClient["game_db"]
		vides = collections_vides(db)
		if len(vides) > 0:
			affichage.ShowError(f"La base game_db n'est pas remplie (collections vides : {', '.join(vides)}).\n"
								"Lancez d'abord : python db_init.py")
			self.Exit()
		items = creer_items(db)

		while True:
			# ── Menu ──
			self.player = None
			while self.player is None:
				choix = affichage.DisplayVue(Vue.VueEcranTitre)
				if choix == 1:
					nom = input("Entrez le nom du joueur: ").strip()
					while not nom_valide(db, nom):
						print("Nom invalide (3 à 20 caractères, sans caractère spécial invisible) ou déjà utilisé, veuillez réessayer.")
						nom = input("Entrez le nom du joueur: ").strip()
					self.player = Player(nom)
					self.vague = Vague()

					persos_dispo = []
					for doc in db["characters"].find():
						persos_dispo.append(Character(doc["name"], doc["hp"], doc["attack"], doc["defense"]))

					self.player.CreateTeam()
					while len(self.player.team) < TEAM_SIZE:
						index = affichage.DisplayVue(lambda: Vue.VueSelectionEquipe(self.player.team, persos_dispo))
						self.player.PickCharacter(persos_dispo.pop(index))
				elif choix == 2:
					self.LoadGame()
				elif choix == 3:
					self.ShowLeaderboard()
				else:
					self.Exit()

			# ── Les vagues, jusqu'à la défaite ──
			while self.player.IsTeamAlive():
				if len(self.vague.monsters) == 0:
					numero = (self.vague.vague_actuel - 1) % VAGUES_PAR_TOUR + 1
					vague_doc = db["vagues"].find_one({"start_number": {"$lte": numero},
													   "end_number": {"$gte": numero}})
					difficulte = get_difficulte(db, self.vague.GetDifficulty())
					for monstre in vague_doc["monsters"]:
						appliquer_difficulte(monstre, difficulte)
						noms = monstre["dropable"]
						monstre["dropable"] = []
						for nom in noms:
							monstre["dropable"].append(items[nom])
					self.vague.PickEnemies(vague_doc)
				self.SaveGame()

				victoire = self.vague.PlayVague(self.player)
				if victoire:
					difficulte = get_difficulte(db, self.vague.GetDifficulty())
					butin = []
					for monstre in self.vague.monsters:
						butin += monstre.DropLoot(difficulte["item_multiplier"])
					noms_butin = []
					for item in butin:
						self.player.inventory.append(item)
						noms_butin.append(item.name)
					texte = f"Vague {self.vague.vague_actuel} gagnée ! Butin : "
					if len(noms_butin) > 0:
						texte += ", ".join(noms_butin)
					else:
						texte += "rien"
					affichage.DisplayVue(lambda: Vue.VueInfoTour(self.player.team, texte, self.vague.monsters))

					self.player.score += 1
					self.vague.vague_actuel += 1
					self.vague.monsters = []

			# ── Défaite : on garde le meilleur score du joueur et la partie terminée n'a plus de sauvegarde ──
			fin = f"Score final : {self.player.score} vague(s) gagnée(s)"
			affichage.DisplayVue(lambda: Vue.VueInfoTour(self.player.team, fin, self.vague.monsters))
			affichage.DisplayVue(Vue.VueGameOver)
			db["scores"].update_one({"player_name": self.player.name},
									{"$max": {"score": self.player.score}}, upsert=True)
			db["saves"].delete_one({"player_name": self.player.name})

	# Charge une sauvegarde dans self.player et self.vague (self.player reste None si on annule)
	def LoadGame(self):
		db = self.mongoClient["game_db"]
		saves = list(db["saves"].find())
		if len(saves) == 0:
			affichage.ShowError("Aucune sauvegarde disponible.")
			return

		index = affichage.DisplayVue(lambda: Vue.VueChargerSauvegarde(saves))
		if index is None:
			return
		save = saves[index]
		items = creer_items(db)

		player = Player(save["player_name"])
		player.score = save["score"]
		for s in save["equipe"]:
			doc = db["characters"].find_one({"name": s["name"]})
			perso = Character(doc["name"], doc["hp"], doc["attack"], doc["defense"])
			# Stats de base sauvegardées (avec l'Élixir de force éventuel), sinon celles de la base
			perso.baseAttack = s.get("attack", doc["attack"])
			perso.baseDefense = s.get("defense", doc["defense"])
			for nom in s["equipement"]:
				perso.EquipItem(items[nom])
			perso.hp = s["hp"]
			player.team.append(perso)
		for nom in save["inventaire"]:
			player.inventory.append(items[nom])

		# Les monstres sont recréés avec la difficulté de leur vague
		vague = Vague()
		vague.vague_actuel = save["score"] + 1
		difficulte = get_difficulte(db, vague.GetDifficulty())
		for s in save["monsters"]:
			doc = db["monsters"].find_one({"name": s["name"]})
			appliquer_difficulte(doc, difficulte)
			dropables = []
			for nom in doc["dropable"]:
				dropables.append(items[nom])
			monstre = Enemy(doc["name"], doc["hp"], doc["attack"], doc["defense"], dropables)
			monstre.hp = s["hp"]
			vague.monsters.append(monstre)

		self.player = player
		self.vague = vague

	# Enregistre la sauvegarde du joueur (remplace l'ancienne)
	# attack et defense = stats de base des persos, sans l'équipement (qui est sauvegardé à part)
	def SaveGame(self):
		equipe = []
		for perso in self.player.team:
			noms_equipement = []
			for item in perso.equipement:
				noms_equipement.append(item.name)
			equipe.append({"name": perso.name, "hp": perso.hp, "attack": perso.baseAttack,
						   "defense": perso.baseDefense, "equipement": noms_equipement})

		monsters = []
		for monstre in self.vague.monsters:
			monsters.append({"name": monstre.name, "hp": monstre.hp})

		inventaire = []
		for item in self.player.inventory:
			inventaire.append(item.name)

		db = self.mongoClient["game_db"]
		db["saves"].delete_one({"player_name": self.player.name})
		db["saves"].insert_one({
			"player_name": self.player.name,
			"score": self.player.score,
			"equipe": equipe,
			"monsters": monsters,
			"inventaire": inventaire
		})

	def ShowLeaderboard(self):
		scores = self.mongoClient["game_db"]["scores"]
		affichage.DisplayVue(lambda: Vue.VueLeaderboard(scores))

	def Exit(self):
		self.mongoClient.close()
		affichage.DisplayVue(Vue.VueQuitter)
		exit()
