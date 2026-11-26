from consumable import Consumable

TEAM_SIZE = 3


class Player:

	def __init__(self, name):
		self.name = name
		self.score = 0                  # nombre de vagues survécues
		self.team = []                  # liste de Character
		self.inventory = []             # liste d'Item

	# Démarre une équipe vide
	def CreateTeam(self):
		self.team = []

	# Prend le perso numéro index dans available et l'ajoute à l'équipe
	def PickCharacter(self, available, index):
		if len(self.team) >= TEAM_SIZE:
			raise ValueError("L'équipe est déjà complète")
		perso = available.pop(index)
		self.team.append(perso)
		return perso

	def IsTeamAlive(self):
		for perso in self.team:
			if perso.IsAlive():
				return True
		return False

	def CheckInventory(self):
		return self.inventory

	# Consumable : utilisé puis supprimé de l'inventaire
	# Equipable : équipé (l'ancien objet de l'emplacement retourne dans l'inventaire)
	def UseItem(self, item, target):
		if item not in self.inventory:
			raise ValueError(f"{item.name} n'est pas dans l'inventaire")
		self.inventory.remove(item)

		if isinstance(item, Consumable):
			return item.Use(target)

		ancien = target.GetEquipment(item.item_type)
		if ancien is not None:
			target.UnequipItem(ancien)
			self.inventory.append(ancien)
		target.EquipItem(item)
		return f"{target.name} équipe {item.name}"