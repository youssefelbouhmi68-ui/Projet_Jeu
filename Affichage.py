import os
from rich.console import Console
from rich.markup import escape
from rich.panel import Panel

console = Console()


class Affichage:

	# Efface l'écran puis affiche la vue (une fonction de vue.py)
	# Retourne ce que la vue retourne (le choix du joueur par exemple)
	def DisplayVue(self, vue):
		os.system("cls" if os.name == "nt" else "clear")
		return vue()

	def ShowError(self, error):
		console.print(Panel(escape(str(error)), title="Erreur", border_style="red"))
		input("Appuyez sur Entrée pour continuer...")

	# escape : un texte avec des crochets (ex : un nom de joueur "[Bob]") ne casse pas l'affichage rich
	def create_info_box(self, titre, info, box_color, text_color):
		texte = f"[{text_color}]{escape(str(info))}[/{text_color}]"
		return Panel(texte, title=titre, border_style=box_color, expand=True)

	# items = liste de textes, l'élément à la position index est en couleur hover_color
	def create_select_box(self, titre, items, index, box_color, text_color, hover_color):
		lignes = []
		for i in range(len(items)):
			if i == index:
				lignes.append(f"[{hover_color}]> {escape(str(items[i]))}[/{hover_color}]")
			else:
				lignes.append(f"[{text_color}]  {escape(str(items[i]))}[/{text_color}]")
		return Panel("\n".join(lignes), title=titre, border_style=box_color, expand=True)
