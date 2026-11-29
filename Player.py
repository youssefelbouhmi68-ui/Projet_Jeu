from Consumable import Consumable
from equipable import Equipable

TEAM_SIZE = 3


class Player:

	def __init__(self, name):
		self.name = name
		self.score = 0
		self.team = []
		self.inventory = []

	# Repart d'une équipe vide (les persos sont ensuite ajoutés avec PickCharacter)
	def CreateTeam(self):
		self.team = []

	# Ajoute le perso choisi dans VueSelectionEquipe à l'équipe
	# Retourne le perso ajouté, ou None si l'équipe est déjà complète
	def PickCharacter(self, character):
		if len(self.team) >= TEAM_SIZE:
			return None
		self.team.append(character)
		return character

	def IsTeamAlive(self):
		for perso in self.team:
			if perso.IsAlive():
				return True
		return False

	def CheckInventory(self):
		return self.inventory

	# target = le perso choisi dans VueInventaire
	# Consumable : utilisé puis retiré de l'inventaire
	# Equipable : équipé (l'ancien objet du même emplacement retourne dans l'inventaire)
	def UseItem(self, item, target):
		if item not in self.inventory:
			return
		self.inventory.remove(item)
		if isinstance(item, Consumable):
			item.Use(target)
		elif isinstance(item, Equipable):
			ancien = target.GetEquipment(item.item_type)
			if ancien is not None:
				target.UnequipItem(ancien)
				self.inventory.append(ancien)
			target.EquipItem(item)
