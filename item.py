# Classe abstraite : on crée des Equipable ou des Consumable, jamais des Item directement
class Item:

	# dropRate = chance (en %) que l'objet tombe d'un monstre, selon sa rareté (calculée dans game.creer_items)
	# stats = effets de l'objet, ex : {"attack": 5} ou {"hp": 50}
	def __init__(self, name, description, dropRate, rarity, item_type, stats):
		self.name = name
		self.description = description
		self.dropRate = dropRate
		self.rarity = rarity
		self.item_type = item_type
		self.stats = stats
