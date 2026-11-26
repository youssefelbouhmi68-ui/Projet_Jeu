from entity import Entity


class Character(Entity):

	def __init__(self, name, hp, attack, defense):
		super().__init__(name, hp, attack, defense)
		self.equipement = []            # liste d'Equipable

	# Equiper un objet ajoute ses bonus à attack et defense
	def EquipItem(self, item):
		if not self.IsSlotAvailable(item.item_type):
			raise ValueError(f"L'emplacement {ite<m.item_type} de {self.name} est déjà pris")
		self.equipement.append(item)
		self.attack += item.stats.get("attack", 0)
		self.defense += item.stats.get("defense", 0)
		# Déséquiper retire les bonus
	def UnequipItem(self, item):
		if item not in self.equipement:
			raise ValueError(f"{item.name} n'est pas équipé par {self.name}")
		self.equipement.remove(item)
		self.attack -= item.stats.get("attack", 0)
		self.defense -= item.stats.get("defense", 0)

	def IsSlotAvailable(self, slot_name):
		return self.GetEquipment(slot_name) is None
	# Retourne l'objet de cet emplacement, ou None si vide
	def GetEquipment(self, slot_name):
		for item in self.equipement:
			if item.item_type == slot_name:
				return item
		return None

	# Dégâts qu'on ferait à la cible, sans les appliquer
	def ProjectDamage(self, target):
		return max(self.attack - target.defense, 1)
	