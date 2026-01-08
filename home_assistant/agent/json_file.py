import os
import json
from abc import ABC, abstractmethod


# -----------------------------------
# ABSTRACT STATE
# -----------------------------------


class JsonFileProcessor(ABC):
    def __init__(self, processor: "JsonProcessor"):
        self.processor = processor

    def _transition(self, new_state_cls):
        """Changer l'état courant du JsonProcessor"""
        self.processor.state = new_state_cls(self.processor)

    @abstractmethod
    def read(self):
        pass

    @abstractmethod
    def write(self, data):
        pass


# -----------------------------------
# STATES
# -----------------------------------


class ReadJson(JsonFileProcessor):
    def read(self):
        if not os.path.exists(self.processor.file_path):
            print("Le fichier JSON n'existe pas encore.")
            return {}
        print("Lecture du fichier JSON.")
        with open(self.processor.file_path, "r", encoding="utf-8") as file:
            try:
                return json.load(file)
            except json.JSONDecodeError:
                print("Erreur: Le fichier JSON est mal formé.")
                return {}

    def write(self, data):
        print("Transition vers l'état WriteJson pour écrire.")
        self._transition(WriteJson)
        self.processor.write(data)


class WriteJson(JsonFileProcessor):
    def read(self):
        print("Transition vers l'état ReadJson pour lire.")
        self._transition(ReadJson)
        return self.processor.read()

    def write(self, data):
        print("Écriture dans le fichier JSON.")
        with open(self.processor.file_path, "w", encoding="utf-8") as file:
            json.dump(data, file, ensure_ascii=False, indent=2)


# -----------------------------------
# JSON PROCESSOR
# -----------------------------------


class JsonProcessor:
    def __init__(self, file_path):
        self.file_path = file_path
        if os.path.exists(file_path):
            self.state = ReadJson(self)
        else:
            self.state = WriteJson(self)

    def write(self, data):
        """
        Écrit des données JSON dans le fichier.

        Args:
            data: Un dictionnaire Python qui sera converti en JSON
        """
        if not isinstance(data, dict):
            raise ValueError("Les données doivent être un dictionnaire Python")
        self.state.write(data)

    def read(self):
        """
        Lit le fichier JSON et retourne un dictionnaire Python.

        Returns:
            dict: Le contenu du fichier JSON sous forme de dictionnaire
        """
        return self.state.read()

    def debug(self):
        print("État actuel :", self.state.__class__.__name__)
        print()


# -----------------------------------
# EXEMPLE D'UTILISATION
# -----------------------------------

if __name__ == "__main__":
    # Créer un processeur pour un nouveau fichier
    processor = JsonProcessor("test_data.json")
    processor.debug()

    # Écrire des données JSON
    data = {
        "nom": "Jean Dupont",
        "age": 30,
        "ville": "Paris",
        "hobbies": ["lecture", "sport", "musique"]
    }
    processor.write(data)
    processor.debug()

    # Lire les données
    contenu = processor.read()
    print("Contenu lu:", contenu)
    processor.debug()

    # Modifier et réécrire
    contenu["age"] = 31
    contenu["profession"] = "Développeur"
    processor.write(contenu)

    # Relire pour vérifier
    contenu_final = processor.read()
    print("Contenu final:", contenu_final)
