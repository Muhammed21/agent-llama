from abc import ABC, abstractmethod
from llama import send_llama_chat
import json

class UserPromptState(ABC):
    def __init__(self, context: "UserPrompt"):
        self.context = context

    def _transition(self, new_state_cls: type["UserPromptState"]):
        self.context.set_state(new_state_cls(self.context))
        return True

    @abstractmethod
    def date_found(self) -> bool:
        pass

    @abstractmethod
    def date_not_found(self) -> bool:
        pass

    @abstractmethod
    def city_found(self) -> bool:
        pass

    @abstractmethod
    def city_not_found(self) -> bool:
        pass


class DateFound(UserPromptState):

    @property
    def name(self) -> str:
        return "DateFound"

    def date_found(self) -> bool:
        print("Date trouvée")

    def date_not_found(self) -> bool:
        return self._transition(DateNotFound)

    def city_found(self) -> bool:
        return self._transition(CityFound)

    def city_not_found(self) -> bool:
        return self._transition(CityNotFound)


class DateNotFound(UserPromptState):

    @property
    def name(self) -> str:
        return "DateNotFound"

    def date_found(self) -> bool:
        return self._transition(DateFound)

    def date_not_found(self) -> bool:
        print("Date non trouvée")

    def city_found(self) -> bool:
        return self._transition(CityFound)

    def city_not_found(self) -> bool:
        return self._transition(CityNotFound)


class CityFound(UserPromptState):

    @property
    def name(self) -> str:
        return "CityFound"

    def date_found(self) -> bool:
        return self._transition(DateFound)

    def date_not_found(self) -> bool:
        return self._transition(DateNotFound)

    def city_found(self) -> bool:
        print("Ville trouvée")

    def city_not_found(self) -> bool:
        return self._transition(CityNotFound)


class CityNotFound(UserPromptState):

    @property
    def name(self) -> str:
        return "CityNotFound"

    def date_found(self) -> bool:
        return self._transition(DateFound)

    def date_not_found(self) -> bool:
        return self._transition(DateNotFound)

    def city_found(self) -> bool:
        return self._transition(CityFound)

    def city_not_found(self) -> bool:
        print("Ville non trouvée")


class CombinedState:
    def __init__(self, has_date: bool, has_city: bool):
        self.has_date = has_date
        self.has_city = has_city

    @property
    def name(self):
        if self.has_date and self.has_city:
            return "DateFound + CityFound"
        if self.has_date and not self.has_city:
            return "DateFound + CityNotFound"
        if not self.has_date and self.has_city:
            return "DateNotFound + CityFound"
        return "DateNotFound + CityNotFound"


class UserPrompt:
    def __init__(self):
        self.state = CombinedState(False, False)

    def apply(self, has_date: bool, has_city: bool):
        self.state = CombinedState(has_date, has_city)


answer = send_llama_chat(
    system_prompt=
    """
   Tu dois déterminer si tu dispose des de toutes les informations nécessaires pour répondre à la question.
    Si la question correspond à une demande de météo en fonction d'une ville et d'une date.
  Tu analyses si tu as toutes les informations nécessaires (ville et date).
   Tu réponds de la manière suivante:
    ```
    {
        "has_date" : true or false,
        "has_city" : true or false
    }
    ```                 
    """,
    user_content=
    """
    Yo! il fait quel temps à Annecy aujourd'hui?
    """
)

# --- Extraction JSON ---
start = answer.find("```")
end = answer.find("```", start + 3)
json_str = answer[start + 3:end].strip() if start != -1 and end != -1 else answer.strip()

state_dict = json.loads(json_str)
has_date = state_dict.get("has_date", False)
has_city = state_dict.get("has_city", False)

# --- Machine d'état ---
user_prompt = UserPrompt()

user_prompt.apply(
    has_date=has_date,
    has_city=has_city
)

print("État final :", user_prompt.state.name)

