from Consumable import Consumable

TEAM_SIZE = 3


class Player:

	def __init__(self, name):
		self.name = name
		self.score = 0
		self.team = []
		self.inventory = []

	def CreateTeam(self):
		self.team = []

	# Ajoute le perso choisi à l'équipe (si elle n'est pas complète)
	def PickCharacter(self, character):
		if len(self.team) < TEAM_SIZE:
			self.team.append(character)
		return character

	def IsTeamAlive(self):
		for perso in self.team:
			if perso.IsAlive():
				return True
		return False

	def CheckInventory(self):
		return self.inventory

	# Consumable : utilisé puis retiré de l'inventaire
	# Equipable : équipé (l'ancien objet du même emplacement retourne dans l'inventaire)
	def UseItem(self, item, target):
		if item in self.inventory:
			self.inventory.remove(item)
			if isinstance(item, Consumable):
				item.Use(target)
			else:
				ancien = target.GetEquipment(item.item_type)
				if ancien is not None:
					target.UnequipItem(ancien)
					self.inventory.append(ancien)
				target.EquipItem(item)