from pymongo.errors import ServerSelectionTimeoutError

from game import Game


# Point d'entrée du jeu : python main.py
if __name__ == "__main__":
	try:
		Game().LaunchGame()
	except ServerSelectionTimeoutError:
		print("Impossible de se connecter à MongoDB : vérifiez que le serveur est démarré (variable MONGO_URL).")
	except (KeyboardInterrupt, EOFError):
		print("\nPartie interrompue. La progression est sauvegardée au début de chaque vague.")
