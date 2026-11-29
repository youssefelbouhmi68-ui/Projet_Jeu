import random

from Entity import Entity


class Enemy(Entity):

	# dropables = liste d'Item que le monstre peut laisser tomber (créés par creer_items dans game.py)
	def __init__(self, name, hp, attack, defense, dropables):
		super().__init__(name, hp, attack, defense)
		self.dropables = dropables

	# Pour chaque objet possible, on tire au sort selon son dropRate (en %, de 0 à 100)
	# multiplicateur = item_multiplier de la collection difficulty (1 si on ne le donne pas)
	def DropLoot(self, multiplicateur=1):
		loot = []
		for item in self.dropables:
			if random.randint(1, 100) <= item.dropRate * multiplicateur:
				loot.append(item)
		return loot

	# target = un personnage en vie tiré au hasard par Vague.PlayVague
	def PlayTurn(self, target):
		self.Attack(target)
