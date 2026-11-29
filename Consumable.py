from item import Item


# Objet à usage unique (potion, élixir) : utilisé puis retiré de l'inventaire par Player.UseItem
class Consumable(Item):

	# target = le perso choisi dans VueInventaire
	# "hp" soigne (sans dépasser maxHp), "attack" et "defense" augmentent la stat pour le reste de la partie
	def Use(self, target):
		for stat in self.stats:
			if stat == "hp":
				target.Heal(self.stats[stat])
			elif stat == "attack":
				target.attack += self.stats[stat]
			elif stat == "defense":
				target.defense += self.stats[stat]


# Petit test quand on lance ce fichier seul : python Consumable.py
# (le jeu, lui, se lance avec : python main.py)
if __name__ == "__main__":
	from character import Character

	perso = Character("Guerrier", 100, 15, 10)
	perso.TakeDamage(70)
	potion = Consumable("Potion de soin", "Une petite fiole rouge.", 70, "commune", "consommable", {"hp": 50})
	elixir = Consumable("Élixir de force", "Augmente l'attaque.", 25, "rare", "consommable", {"attack": 10})

	print(f"{perso.name} : {perso.hp}/{perso.maxHp} PV, ATK {perso.attack}")
	potion.Use(perso)
	print(f"Après {potion.name} : {perso.hp}/{perso.maxHp} PV")
	potion.Use(perso)
	print(f"Après une 2e {potion.name} : {perso.hp}/{perso.maxHp} PV (jamais plus que le maximum)")
	elixir.Use(perso)
	print(f"Après {elixir.name} : ATK {perso.attack}")
	print("Consumable fonctionne.")
