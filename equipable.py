from item import Item


# Objet porté par un Character (arme, armure, accessoire) : un seul objet par emplacement (item_type)
# Ses stats s'ajoutent à l'attaque, à la défense et aux PV max du personnage tant qu'il est équipé
class Equipable(Item):
	pass


# Petit test quand on lance ce fichier seul : python equipable.py
# (le jeu, lui, se lance avec : python main.py)
if __name__ == "__main__":
	from character import Character

	perso = Character("Mage", 80, 20, 5)
	epee = Equipable("Épée en fer rouillée", "Une vieille lame.", 70, "commune", "arme", {"attack": 5})
	baton = Equipable("Bâton de l'archimage", "Le bâton d'un grand mage.", 1, "légendaire", "arme",
					  {"attack": 120, "hp": 50})
	bouclier = Equipable("Bouclier en bois", "Un simple bouclier.", 70, "commune", "armure", {"defense": 3})

	print(f"{perso.name} : ATK {perso.attack}, DEF {perso.defense}, {perso.hp}/{perso.maxHp} PV")
	perso.EquipItem(epee)
	perso.EquipItem(bouclier)
	print(f"Avec {epee.name} et {bouclier.name} : ATK {perso.attack}, DEF {perso.defense}")
	perso.EquipItem(baton)
	print(f"{baton.name} refusé, l'emplacement arme est déjà pris : ATK {perso.attack}")
	perso.UnequipItem(epee)
	perso.EquipItem(baton)
	print(f"Avec {baton.name} : ATK {perso.attack}, {perso.hp}/{perso.maxHp} PV")
	print("Equipable fonctionne.")
