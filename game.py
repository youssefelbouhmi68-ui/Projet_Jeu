
import os
import pymongo
 
import vue as Vue
from Affichage import Affichage
from character import Character
from Enemy import Enemy
from equipable import Equipable
from Consumable import Consumable
from Player import Player, TEAM_SIZE
from vague import Vague
 
affichage = Affichage()
 
 
# Dictionnaire nom -> Item (collections items et rarities de la base)
def creer_items(db):
	taux = {}
	for rarete in db["rarities"].find():
		taux[rarete["name"]] = int(rarete["drop_rate"] * 100)
 
	items = {}
	for doc in db["items"].find():
		if doc["consumable"]:
			items[doc["name"]] = Consumable(doc["name"], "", taux[doc["rarity"]],
											doc["rarity"], doc["item_type"], doc["effect"])
		else:
			items[doc["name"]] = Equipable(doc["name"], "", taux[doc["rarity"]],
										   doc["rarity"], doc["item_type"], doc["effect"])
	return items
 
 
class Game:
 
	def __init__(self):
		self.player = None
		self.mongoClient = pymongo.MongoClient(os.getenv("MONGO_URL"))
		self.vague = Vague()
 
	# Menu principal puis boucle de jeu
	def LaunchGame(self):
		db = self.mongoClient["game_db"]
		items = creer_items(db)
 
		while True:
			# ── Menu ──
			self.player = None
			while self.player is None:
				choix = affichage.DisplayVue(Vue.VueEcranTitre)
				if choix == 1:
					nom = input("Entrez le nom du joueur: ").strip()
					while len(nom) < 3 or len(nom) > 20 or db["scores"].find_one({"player_name": nom}):
						print("Nom invalide ou déjà utilisé, veuillez réessayer.")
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
					numero = (self.vague.vague_actuel - 1) % 30 + 1
					vague_doc = db["vagues"].find_one({"start_number": {"$lte": numero},
													   "end_number": {"$gte": numero}})
					for monstre in vague_doc["monsters"]:
						noms = monstre["dropable"]
						monstre["dropable"] = []
						for nom in noms:
							monstre["dropable"].append(items[nom])
					self.vague.PickEnemies(vague_doc)
				self.SaveGame()
 
				victoire = self.vague.PlayVague(self.player)
				if victoire:
					butin = []
					for monstre in self.vague.monsters:
						butin += monstre.DropLoot()
					noms_butin = []
					for item in butin:
						self.player.inventory.append(item)
						noms_butin.append(item.name)
					if len(noms_butin) > 0:
						texte = "Butin : " + ", ".join(noms_butin)
					else:
						texte = "Butin : rien"
					affichage.DisplayVue(lambda: Vue.VueInfoTour(self.player.team, texte, self.vague.monsters))
 
					self.player.score += 1
					self.vague.vague_actuel += 1
					self.vague.monsters = []
 
			# ── Défaite : on enregistre le score ──
			affichage.DisplayVue(Vue.VueGameOver)
			db["scores"].insert_one({"player_name": self.player.name, "score": self.player.score})
 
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
			for nom in s["equipement"]:
				perso.EquipItem(items[nom])
			perso.hp = s["hp"]
			player.team.append(perso)
		for nom in save["inventaire"]:
			player.inventory.append(items[nom])
 
		vague = Vague()
		vague.vague_actuel = save["score"] + 1
		for s in save["monsters"]:
			doc = db["monsters"].find_one({"name": s["name"]})
			dropables = []
			for nom in doc["dropable"]:
				dropables.append(items[nom])
			monstre = Enemy(doc["name"], doc["hp"], doc["attack"], doc["defense"], dropables)
			monstre.hp = s["hp"]
			vague.monsters.append(monstre)
 
		self.player = player
		self.vague = vague
 
	# Enregistre la sauvegarde du joueur (remplace l'ancienne)
	def SaveGame(self):
		equipe = []
		for perso in self.player.team:
			noms_equipement = []
			for item in perso.equipement:
				noms_equipement.append(item.name)
			equipe.append({"name": perso.name, "hp": perso.hp, "equipement": noms_equipement})
 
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