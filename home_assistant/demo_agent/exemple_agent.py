
# =========================
# Handlers d'exemple
# =========================

from typing import Any, Dict

from agent import MultiSkillAgent, Skill, Slot

import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))

from home_assistant.agent.sound_file import AudioPlayer
from home_assistant.agent.txt_file import FileProcessor



def weather_on_ready(values: Dict[str, str]) -> Dict[str, Any]:
    city = values.get("city")
    date = values.get("date")

    return {
        "type": "weather_result",
        "city": city,
        "date": date,
        "forecast": {
            "summary": "ensoleillé avec quelques nuages",
            "temperature_min": 5,
            "temperature_max": 14,
        },
        "note": "Les données météo sont fictives dans cet exemple.",
    }

def booking_on_ready(values: Dict[str, str]) -> str:
    restaurant = values.get("restaurant_name", "un restaurant")
    date = values.get("date", "une date inconnue")
    time = values.get("time", "une heure inconnue")
    people = values.get("people", "un certain nombre de")

    return (
        f"Parfait ! Je récapitule : réservation à {restaurant}, "
        f"le {date} à {time}, pour {people} personnes. "
        f"(Je ne fais pas la réservation réelle, c'est un exemple.)"
    )

def audio_on_ready(values: Dict[str, str]) -> str:
    file = values.get("file_path", "un fichier")

    player = AudioPlayer(file)
    player.play()

    while True:
        cmd = input("Command (play/pause/stop/quit): ")

        if cmd == "play": player.play()
        elif cmd == "pause": player.pause()
        elif cmd == "stop": player.stop()
        elif cmd == "quit": break
        else: print("Unknown command")

def write_file_on_ready(values: Dict[str, str]) -> str:
    file = values.get("file_path", "un fichier")
    content = values.get("content", "aucun contenu")

    processor = FileProcessor(file)
    processor.write(content)

def read_file_on_ready(values: Dict[str, str]) -> str:
    file = values.get("file_path", "un fichier")

    processor = FileProcessor(file)
    return processor.read()

# =========================
# Construction de l'agent
# =========================

def build_agent() -> MultiSkillAgent:
    # Skill météo
    weather_slots = [
        Slot(
            name="city",
            description="la ville pour la météo (ex: Annecy, Paris, Lyon)",
            question="Pour quelle ville veux-tu la météo ?",
        ),
        Slot(
            name="date",
            description="la date pour la météo (ex: aujourd'hui, demain, 2025-12-15)",
            question="Pour quelle date veux-tu la météo ?",
        ),
    ]

    weather_skill = Skill(
        name="weather",
        description="questions à propos de la météo en fonction d'une ville et d'une date",
        slots=weather_slots,
        final_answer_system_prompt="""Tu es un assistant météo. Tu reçois des données structurées (ville, date, prévisions, etc.) et tu dois formuler une réponse météo en français, concise et naturelle.""",
        on_ready=weather_on_ready,
    )

    # Skill réservation de restaurant
    booking_slots = [
        Slot(
            name="restaurant_name",
            description="le nom du restaurant ou type de cuisine (ex: italien, japonais)",
            question="Dans quel restaurant ou quel type de cuisine veux-tu réserver ?",
        ),
        Slot(
            name="date",
            description="la date de la réservation",
            question="Pour quel jour veux-tu réserver ?",
        ),
        Slot(
            name="time",
            description="l'heure de la réservation",
            question="À quelle heure ?",
        ),
        Slot(
            name="people",
            description="le nombre de personnes",
            question="Pour combien de personnes ?",
        ),
    ]

    booking_skill = Skill(
        name="booking",
        description="organisation d'une réservation de restaurant",
        slots=booking_slots,
        final_answer_system_prompt="""Tu es un assistant qui aide à réserver un restaurant. Tu reçois soit des données structurées, soit un résumé, et tu dois répondre en français en récapitulant clairement la réservation.""",
        on_ready=booking_on_ready,
    )

    # Skill smalltalk (pas de slots)
    smalltalk_skill = Skill(
        name="smalltalk",
        description="conversation générale, questions diverses, discuter de tout et de rien",
        slots=[],
        final_answer_system_prompt="""Tu es un assistant conversationnel général. Réponds naturellement en français, de façon sympathique et concise.""",
        on_ready=None,
    )

    # Skill audio
    audio_skill = Skill(
        name="audio",
        description="jouer un fichier audio",
        slots=[
            Slot(
                name="file_path",
                description="le chemin du fichier audio",
                question="Quel fichier audio veux-tu jouer ?",
            )
        ],
        final_answer_system_prompt="""Tu es un assistant qui gère la lecture audio. Tu dois annoncer clairement quel fichier est en cours de lecture.""",
        on_ready=audio_on_ready,
    )

    # Skill file write
    file_write_skill = Skill(
        name="write_file",
        description="écriture de fichiers texte",
        slots=[
            Slot(
                name="file_path",
                description="le chemin du fichier texte",
                question="Dans quel fichier texte veux-tu écrire ?",
            ),
            Slot(
                name="content",
                description="le contenu à écrire dans le fichier",
                question="Quel contenu veux-tu écrire dans le fichier ?",
            )
        ],
        final_answer_system_prompt="""Tu es un assistant qui gère l'écriture de fichiers texte. Sois clair et précis dans tes réponses.""",
        on_ready=write_file_on_ready,
    )

    # Skill file read
    file_read_skill = Skill(
        name="read_file",
        description="lecture de fichiers texte",
        slots=[
            Slot(
                name="file_path",
                description="le chemin du fichier texte",
                question="Quel fichier texte veux-tu lire ?",
            )
        ],
        final_answer_system_prompt="""Tu es un assistant qui gère la lecture de fichiers texte. Sois clair et précis dans tes réponses.""",
        on_ready=read_file_on_ready,
    )

    return MultiSkillAgent([
        weather_skill,
        booking_skill,
        smalltalk_skill,
        audio_skill,
        file_write_skill,
        file_read_skill
    ])

# =========================
# Boucle principale
# =========================

def main():
    agent = build_agent()
    print("Assistant: Salut !")
    print("Tu peux me parler météo, réservation de resto, ou juste discuter.")
    print("Tape 'quit' pour arrêter, ou 'reset' pour annuler une demande en cours.\n")

    while True:
        user_msg = input("Utilisateur: ").strip()
        if not user_msg:
            continue
        if user_msg.lower() in {"quit", "exit"}:
            print("Assistant: À bientôt !")
            break

        try:
            answer = agent.handle_user_message(user_msg)
        except Exception as e:
            print("Erreur interne:", e)
            answer = "Oups, j'ai eu un souci interne, peux-tu réessayer ?"

        print("Assistant:", answer)


if __name__ == "__main__":
    main()