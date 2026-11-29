import random

import vue as Vue
from Affichage import Affichage
from Enemy import Enemy
from equipable import Equipable

affichage = Affichage()

# La collection vagues va de 1 à 30 : après la 30e vague, on recommence avec un tour (lap) de plus
VAGUES_PAR_TOUR = 30


# Garde seulement les entités (persos ou monstres) encore en vie
def en_vie(entites):
	vivants = []
	for entite in entites:
		if entite.IsAlive():
			vivants.append(entite)
	return vivants


# Tour d'un perso : attaquer un monstre ou utiliser un objet de l'inventaire
# Retourne le texte de l'événement à afficher
def tour_personnage(player, perso, monsters):
	while True:
		choix = affichage.DisplayVue(lambda: Vue.VueTourJoueur(player.team, perso, monsters))
		if choix == 1:
			cible = affichage.DisplayVue(lambda: Vue.VueChoixCible(player.team, perso, en_vie(monsters)))
			hp_avant = cible.hp
			perso.PlayTurn(cible)
			return f"{perso.name} inflige {hp_avant - cible.hp} dégâts à {cible.name}"

		resultat = affichage.DisplayVue(lambda: Vue.VueInventaire(player.CheckInventory(), player.team))
		# None : inventaire vide ou "Retour", le joueur choisit à nouveau
		if resultat is not None:
			item, cible = resultat
			player.UseItem(item, cible)
			if isinstance(item, Equipable):
				return f"{cible.name} équipe {item.name}"
			return f"{perso.name} utilise {item.name} sur {cible.name}"


# Tour d'un monstre : il attaque un perso en vie au hasard
def tour_monstre(player, monstre):
	cible = random.choice(en_vie(player.team))
	hp_avant = cible.hp
	monstre.PlayTurn(cible)
	return f"{monstre.name} inflige {hp_avant - cible.hp} dégâts à {cible.name}"


class Vague:

	def __init__(self):
		self.vague_actuel = 1
		self.monsters = []

	# vague = le document de la collection vagues (start_number, end_number, monsters)
	# Les "dropable" des monstres ont déjà été remplacés par des Item dans game.py
	# Tous les monstres de la vague sont à combattre
	def PickEnemies(self, vague):
		self.monsters = []
		for monstre in vague["monsters"]:
			self.monsters.append(Enemy(monstre["name"], monstre["hp"], monstre["attack"],
									   monstre["defense"], monstre["dropable"]))

	# Combat tour par tour : chaque perso en vie joue, puis chaque monstre en vie
	# Retourne True si l'équipe est encore en vie à la fin (victoire)
	def PlayVague(self, player):
		while len(en_vie(self.monsters)) > 0 and player.IsTeamAlive():
			# Tour de l'équipe
			for perso in player.team:
				if perso.IsAlive() and len(en_vie(self.monsters)) > 0:
					event = tour_personnage(player, perso, self.monsters)
					affichage.DisplayVue(lambda: Vue.VueInfoTour(player.team, event, self.monsters))

			# Tour des monstres
			for monstre in self.monsters:
				if monstre.IsAlive() and player.IsTeamAlive():
					event = tour_monstre(player, monstre)
					affichage.DisplayVue(lambda: Vue.VueInfoTour(player.team, event, self.monsters))

		return player.IsTeamAlive()

	# Numéro du tour (lap de la collection difficulty) : 1 pour les vagues 1 à 30, 2 pour 31 à 60...
	def GetDifficulty(self):
		return (self.vague_actuel - 1) // VAGUES_PAR_TOUR + 1
