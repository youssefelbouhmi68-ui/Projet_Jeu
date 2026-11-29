import random

import vue as Vue
from Affichage import Affichage
from Enemy import Enemy

affichage = Affichage()


class Vague:

	def __init__(self):
		self.vague_actuel = 1
		self.monsters = []

	# vague = le document de la collection vagues (start_number, end_number, monsters)
	# Tous les monstres de la vague sont à combattre
	def PickEnemies(self, vague):
		self.monsters = []
		for monstre in vague["monsters"]:
			self.monsters.append(Enemy(monstre["name"], monstre["hp"], monstre["attack"],
									   monstre["defense"], monstre["dropable"]))

	# Combat tour par tour : l'équipe attaque, puis les monstres
	# Retourne True si l'équipe est encore en vie à la fin
	def PlayVague(self, player):
		while True:
			monstres_en_vie = []
			for monstre in self.monsters:
				if monstre.IsAlive():
					monstres_en_vie.append(monstre)
			if len(monstres_en_vie) == 0 or not player.IsTeamAlive():
				break

			# Tour de l'équipe
			for perso in player.team:
				monstres_en_vie = []
				for monstre in self.monsters:
					if monstre.IsAlive():
						monstres_en_vie.append(monstre)

				if perso.IsAlive() and len(monstres_en_vie) > 0:
					event = ""
					while event == "":
						choix = affichage.DisplayVue(lambda: Vue.VueTourJoueur(player.team, perso, self.monsters))
						if choix == 1:
							cible = affichage.DisplayVue(lambda: Vue.VueChoixCible(player.team, perso, monstres_en_vie))
							hp_avant = cible.hp
							perso.PlayTurn(cible)
							event = f"{perso.name} inflige {hp_avant - cible.hp} degats a {cible.name}"
						else:
							resultat = affichage.DisplayVue(lambda: Vue.VueInventaire(player.inventory, player.team))
							if resultat is not None:
								item, cible = resultat
								player.UseItem(item, cible)
								event = f"{perso.name} utilise {item.name} sur {cible.name}"
					affichage.DisplayVue(lambda: Vue.VueInfoTour(player.team, event, self.monsters))

			# Tour des monstres
			for monstre in self.monsters:
				if monstre.IsAlive() and player.IsTeamAlive():
					membres_en_vie = []
					for perso in player.team:
						if perso.IsAlive():
							membres_en_vie.append(perso)
					cible = random.choice(membres_en_vie)
					hp_avant = cible.hp
					monstre.PlayTurn(cible)
					event = f"{monstre.name} inflige {hp_avant - cible.hp} degats a {cible.name}"
					affichage.DisplayVue(lambda: Vue.VueInfoTour(player.team, event, self.monsters))

		return player.IsTeamAlive()

	# Numéro de tour : 1 pour les vagues 1 à 30, 2 pour les vagues 31 à 60... (collection difficulty)
	def GetDifficulty(self):
		return (self.vague_actuel - 1) // 30 + 1