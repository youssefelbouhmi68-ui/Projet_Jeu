from Entity import Entity


# Total d'une stat ("attack", "defense" ou "hp") donnée par une liste d'objets équipés
def bonus_equipement(equipement, stat):
	bonus = 0
	for item in equipement:
		bonus += item.stats.get(stat, 0)
	return bonus


class Character(Entity):

	def __init__(self, name, hp, attack, defense):
		# equipement doit exister avant super().__init__ : maxHp, attack et defense en ont besoin
		self.equipement = []
		super().__init__(name, hp, attack, defense)

	# /attack (attribut dérivé) : attaque de base + bonus de l'équipement
	@property
	def attack(self):
		return self.baseAttack + bonus_equipement(self.equipement, "attack")

	# Modifier attack (ex : Élixir de force) change l'attaque de base
	@attack.setter
	def attack(self, valeur):
		self.baseAttack = valeur - bonus_equipement(self.equipement, "attack")

	# /defense (attribut dérivé) : défense de base + bonus de l'équipement
	@property
	def defense(self):
		return self.baseDefense + bonus_equipement(self.equipement, "defense")

	@defense.setter
	def defense(self, valeur):
		self.baseDefense = valeur - bonus_equipement(self.equipement, "defense")

	# /maxHp (attribut dérivé) : PV max de base + bonus "hp" de l'équipement (ex : Bâton de l'archimage)
	@property
	def maxHp(self):
		return self.baseMaxHp + bonus_equipement(self.equipement, "hp")

	@maxHp.setter
	def maxHp(self, valeur):
		self.baseMaxHp = valeur - bonus_equipement(self.equipement, "hp")

	# Un seul objet par emplacement (item_type : "arme", "armure", "accessoire")
	# Les PV actuels ne changent pas : seul le maximum augmente
	def EquipItem(self, item):
		if self.IsSlotAvailable(item.item_type):
			self.equipement.append(item)

	# Si le maximum baisse, les PV actuels ne peuvent pas le dépasser
	def UnequipItem(self, item):
		if item in self.equipement:
			self.equipement.remove(item)
			self.hp = min(self.hp, self.maxHp)

	def IsSlotAvailable(self, slot_name):
		return self.GetEquipment(slot_name) is None

	# Retourne l'objet équipé à cet emplacement, ou None si l'emplacement est libre
	def GetEquipment(self, slot_name):
		for item in self.equipement:
			if item.item_type == slot_name:
				return item
		return None

	# Dégâts que ferait une attaque sur la cible, sans les appliquer (même calcul que Entity.Attack)
	def ProjectDamage(self, target):
		return max(self.attack - target.defense, 1)

	# target = le monstre choisi par le joueur dans VueChoixCible
	def PlayTurn(self, target):
		self.Attack(target)
