from time import sleep
import pymongo
from InquirerPy import inquirer
from rich.columns import Columns

from Affichage import Affichage, console
from equipable import Equipable

TOP_SCORES_COUNT = 3

affichage = Affichage()


# Menu avec les flèches du clavier : retourne la position du choix (1, 2, 3...)
def get_valid_choice(message, options):
	choice = inquirer.select(
		message=message,
		choices=options,
	).execute()
	return options.index(choice) + 1


def creer_text_equipe(equipe):
	return "\n".join([f"{membre.name} - HP: {membre.hp}/{membre.maxHp}" for membre in equipe])


def creer_team_panel(equipe):
	return affichage.create_info_box("🟢 Equipe", creer_text_equipe(equipe), "green", "white")


def creer_monstre_panel(ennemis):
	texte = "\n".join([f"{ennemi.name} - HP: {ennemi.hp}/{ennemi.maxHp}" for ennemi in ennemis])
	return affichage.create_info_box("🔴 Monstres", texte, "red", "white")


def create_perso_message(perso):
	return f"{perso.name} - ATK : {perso.attack} - HP : {perso.hp} - DEF : {perso.defense}"


# Ex : "Potion de soin (commune) - Une petite fiole... [PV +50]"
# Sur un Equipable, "hp" augmente les PV max ; sur un Consumable, il soigne
def create_item_message(item):
	effets = []
	for stat in item.stats:
		if stat == "hp" and isinstance(item, Equipable):
			nom = "PV max"
		else:
			nom = {"hp": "PV", "attack": "ATK", "defense": "DEF"}.get(stat, stat)
		effets.append(f"{nom} {item.stats[stat]:+d}")
	return f"{item.name} ({item.rarity}) - {item.description} [{', '.join(effets)}]"


# Retourne 1 (jouer), 2 (charger), 3 (leaderboard) ou 4 (quitter)
def VueEcranTitre():
	console.print(affichage.create_info_box("⚔️ Jeu de Combat par Vagues", "Bienvenue !", "blue", "bold blue"))
	options = ["Lancer Jeu", "Charger Sauvegarde", "Afficher LeaderBoard", "Quitter"]
	return get_valid_choice("Entrez votre choix: ", options)


# Retourne la position (0, 1, 2...) du perso choisi dans listSelection
def VueSelectionEquipe(team, listSelection):
	console.print(creer_team_panel(team))
	options = [create_perso_message(perso) for perso in listSelection]
	return get_valid_choice("Choisissez un perso parmi les suivants:", options) - 1


# Retourne (item, perso) ou None si le joueur revient en arrière
def VueInventaire(inventaire, team):
	if len(inventaire) == 0:
		console.print(affichage.create_info_box("🎒 Inventaire", "L'inventaire est vide.", "magenta", "white"))
		input("Appuyez sur Entrée pour revenir...")
		return None

	options = [create_item_message(item) for item in inventaire] + ["Retour"]
	choix = get_valid_choice("Choisissez un objet:", options)
	if choix == len(options):
		return None
	item = inventaire[choix - 1]

	persos = [f"{perso.name} - HP: {perso.hp}/{perso.maxHp} - ATK : {perso.attack} - DEF : {perso.defense}"
			  for perso in team]
	cible = get_valid_choice(f"Utiliser {item.name} sur qui ?", persos)
	return item, team[cible - 1]


# Retourne 1 (attaquer) ou 2 (inventaire)
def VueTourJoueur(team, perso, ennemis):
	console.print(Columns([creer_team_panel(team), creer_monstre_panel(ennemis)]))
	return get_valid_choice(f"Tour de {perso.name}, que faire ?", ["Attaquer", "Inventaire"])


# Retourne l'ennemi choisi
def VueChoixCible(team, perso, ennemis):
	console.print(Columns([creer_team_panel(team), creer_monstre_panel(ennemis)]))
	options = [f"{ennemi.name} - HP: {ennemi.hp}/{ennemi.maxHp}" for ennemi in ennemis]
	choix = get_valid_choice(f"{perso.name} attaque qui ? (ATK : {perso.attack})", options)
	return ennemis[choix - 1]


def VueInfoTour(team, event, ennemis):
	infos = affichage.create_info_box("Infos", event, "yellow", "white")
	console.print(Columns([creer_team_panel(team), infos, creer_monstre_panel(ennemis)]))
	sleep(2)


# scores = la collection scores de la base
def VueLeaderboard(scores):
	meilleurs = list(scores.find().sort("score", pymongo.DESCENDING).limit(TOP_SCORES_COUNT))
	lignes = []
	for i in range(len(meilleurs)):
		lignes.append(f"{i + 1}. {meilleurs[i]['player_name']} : {meilleurs[i]['score']}")
	console.print(affichage.create_info_box("🏆 LeaderBoard", "\n".join(lignes), "yellow", "white"))
	input("Appuyez sur Entrée pour revenir au menu...")


def VueGameOver():
	console.print(affichage.create_info_box("GAME OVER", "Toute l'équipe a été vaincue...", "red", "bold red"))
	input("Appuyez sur Entrée pour continuer...")


# Retourne la position (0, 1, 2...) de la sauvegarde choisie, ou None pour revenir
def VueChargerSauvegarde(saves):
	options = [f"{save['player_name']} - score : {save['score']}" for save in saves] + ["Retour"]
	choix = get_valid_choice("Choisissez une sauvegarde:", options)
	if choix == len(options):
		return None
	return choix - 1


def VueQuitter():
	console.print(affichage.create_info_box("Au revoir", "Fermeture du jeu.", "blue", "white"))
