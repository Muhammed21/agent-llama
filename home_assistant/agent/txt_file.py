import os
from abc import ABC, abstractmethod


# -----------------------------------
# ABSTRACT STATE
# -----------------------------------


class TextFileProcessor(ABC):
    def __init__(self, processor: "FileProcessor"):
        self.processor = processor

    def _transition(self, new_state_cls):
        """Changer l'état courant du FileProcessor"""
        self.processor.state = new_state_cls(self.processor)

    @abstractmethod
    def read(self):
        pass

    @abstractmethod
    def write(self, content):
        pass


# -----------------------------------
# STATES
# -----------------------------------


class ReadFile(TextFileProcessor):
    def read(self):
        if not os.path.exists(self.processor.file_path):
            print("Le fichier n'existe pas encore.")
            return ""
        print("Lecture du fichier.")
        with open(self.processor.file_path, "r") as file:
            return file.read()

    def write(self, content):
        print("Transition vers l'état WriteFile pour écrire.")
        self._transition(WriteFile)
        self.processor.write(content)


class WriteFile(TextFileProcessor):
    def read(self):
        print("Transition vers l'état ReadFile pour lire.")
        self._transition(ReadFile)
        return self.processor.read()

    def write(self, content):
        print("Écriture dans le fichier.")
        with open(self.processor.file_path, "w") as file:
            file.write(content)


# -----------------------------------
# FILE PROCESSOR
# -----------------------------------


class FileProcessor:
    def __init__(self, file_path):
        self.file_path = file_path
        if os.path.exists(file_path):
            self.state = ReadFile(self)
        else:
            self.state = WriteFile(self)

    def write(self, content):
        self.state.write(content)

    def read(self):
        return self.state.read()

    def debug(self):
        print("État actuel :", self.state.__class__.__name__)
        print()
