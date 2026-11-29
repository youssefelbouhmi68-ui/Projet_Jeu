# Classe abstraite : tout ce qui combat (Character et Enemy)
# On ne crée jamais d'Entity directement, seulement des Character ou des Enemy
class Entity:

	def __init__(self, name, hp, attack, defense):
		self.name = name
		self.hp = hp
		self.maxHp = hp
		self.attack = attack
		self.defense = defense

	def IsAlive(self):
		return self.hp > 0

	# Les PV ne descendent jamais sous 0
	def TakeDamage(self, amount):
		self.hp = max(self.hp - amount, 0)

	# Les PV ne dépassent jamais maxHp
	def Heal(self, amount):
		self.hp = min(self.hp + amount, self.maxHp)

	# Dégâts = attaque - défense de la cible (minimum 1)
	def Attack(self, target):
		degats = max(self.attack - target.defense, 1)
		target.TakeDamage(degats)

	# Méthode abstraite : redéfinie dans Enemy et Character
	# target = l'entité attaquée pendant ce tour (choisie dans Vague.PlayVague)
	def PlayTurn(self, target):
		raise NotImplementedError(f"{type(self).__name__} doit redéfinir PlayTurn")
