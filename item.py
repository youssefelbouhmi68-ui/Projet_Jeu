
# Classe abstraite : on crée des Equipable ou des Consumable
class Item:
 
	def __init__(self, name, description, dropRate, rarity, item_type, stats):
		self.name = name
		self.description = description
		self.dropRate = dropRate
		self.rarity = rarity
		self.item_type = item_type
		self.stats = stats
 