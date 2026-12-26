import json
import os
import random

CYAN = "\033[96m"
BLUE = "\033[94m"
GREEN = "\033[92m"
YELLOW = "\033[93m"
RED = "\033[91m"
RESET = "\033[0m"

STATS_FILE = "scores.json"

CATEGORIES = {
    "Technology": ["python", "database", "software", "algorithm"],
    "Science": ["gravity", "physics", "biology", "chemistry"],
    "Nature": ["mountain", "forest", "ocean", "wildlife"],
    "General Knowledge": ["history", "culture", "language"],
}

DIFFICULTIES = {
    "1": ("Easy", 8, 1.0),
    "2": ("Medium", 6, 1.5),
    "3": ("Hard", 5, 2.0),
}

HANGMAN_STAGES = [
    """
      +---+
      |   |
      O   |
     /|\\  |
     / \\  |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
     /    |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|\\  |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
     /|   |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
      |   |
          |
          |
    =========
    """,
    """
      +---+
      |   |
      O   |
          |
          |
          |
    =========
    """,
    """
      +---+
      |   |
          |
          |
          |
          |
    =========
    """,
]


def load_stats() -> dict:
    default = {"games_played": 0, "games_won": 0, "best_score": 0}
    if not os.path.exists(STATS_FILE):
        return default
    try:
        with open(STATS_FILE, "r", encoding="utf-8") as f:
            data = json.load(f)
        return {
            "games_played": int(data.get("games_played", 0)),
            "games_won": int(data.get("games_won", 0)),
            "best_score": int(data.get("best_score", 0)),
        }
    except (json.JSONDecodeError, OSError, ValueError):
        return default


def save_stats(stats: dict) -> None:
    try:
        with open(STATS_FILE, "w", encoding="utf-8") as f:
            json.dump(stats, f, indent=2)
    except OSError as exc:
        print(f"{YELLOW}Could not save scores.json: {exc}{RESET}")


def get_stage(tries_left: int, max_tries: int) -> str:
    wrong_used = max_tries - tries_left
    ratio = wrong_used / max_tries if max_tries else 1
    index = min(len(HANGMAN_STAGES) - 1, round(ratio * (len(HANGMAN_STAGES) - 1)))
    return HANGMAN_STAGES[len(HANGMAN_STAGES) - 1 - index]


def show_welcome() -> None:
    print(f"\n{CYAN}==========================================")
    print("                 HANGMAN")
    print("        THE WORD GUESSING CHALLENGE")
    print(f"=========================================={RESET}")
    print(f"{BLUE}[1] Start Game")
    print("[2] Instructions")
    print("[3] Statistics")
    print(f"[4] Exit{RESET}")


def show_instructions() -> None:
    print(f"\n{CYAN}--- HOW TO PLAY ---{RESET}")
    print("- Guess one letter at a time to reveal the hidden word.")
    print("- Type 'hint' once per round to reveal a letter (-25 pts).")
    print("- Higher difficulties give a bigger score multiplier.")
    input("\nPress Enter to return to the menu...")


def show_stats(stats: dict) -> None:
    played = stats["games_played"]
    won = stats["games_won"]
    win_rate = (won / played * 100) if played else 0.0
    print(f"\n{CYAN}--- STATISTICS ---{RESET}")
    print(f"Games played : {played}")
    print(f"Games won    : {won}")
    print(f"Win rate     : {win_rate:.1f}%")
    print(f"Best score   : {stats['best_score']}")
    input("\nPress Enter to return to the menu...")


def choose_option(prompt: str, valid_choices) -> str:
    choices = list(valid_choices)
    while True:
        choice = input(prompt).strip()
        if choice in choices:
            return choice
        print(f"{YELLOW}Please enter one of: {', '.join(choices)}{RESET}")


def pick_difficulty():
    print(f"\n{CYAN}SELECT DIFFICULTY{RESET}")
    for key, (label, tries, mult) in DIFFICULTIES.items():
        print(f"[{key}] {label} ({tries} attempts, {mult:.1f}x score)")
    key = choose_option("Choose 1-3: ", DIFFICULTIES.keys())
    return DIFFICULTIES[key]


def pick_category():
    print(f"\n{CYAN}SELECT CATEGORY{RESET}")
    names = list(CATEGORIES.keys())
    for i, name in enumerate(names, start=1):
        print(f"[{i}] {name}")
    idx = int(choose_option(f"Choose 1-{len(names)}: ", [str(i) for i in range(1, len(names) + 1)]))
    category = names[idx - 1]
    return category, random.choice(CATEGORIES[category])


def play_round(level_name: str, max_tries: int, multiplier: float, category: str, word: str, stats: dict) -> None:
    guessed = set()
    tries = max_tries
    hint_used = False
    score = 0
    won = False

    while tries > 0:
        board = " ".join(c.upper() if c in guessed else "_" for c in word)
        guessed_display = " ".join(sorted(c.upper() for c in guessed)) or "None"
        print(f"{BLUE}{get_stage(tries, max_tries)}{RESET}")
        print(f"LEVEL: {level_name.upper()} | SCORE: {score} | Category: {category}")
        print(f"Word: {board}   |   Attempts: {tries}/{max_tries}")
        print(f"Guessed: {guessed_display}")

        guess = input("Guess a letter (or 'hint'): ").strip().lower()

        if guess == "hint":
            if hint_used:
                print(f"{YELLOW}Hint already used this round.{RESET}")
                continue
            remaining = [c for c in word if c not in guessed]
            if not remaining:
                continue
            reveal = random.choice(remaining)
            guessed.add(reveal)
            hint_used = True
            score = max(0, score - 25)
            print(f"{CYAN}Hint revealed '{reveal.upper()}' (-25 pts).{RESET}")
            if all(c in guessed for c in word):
                won = True
                break
            continue

        if len(guess) != 1 or not guess.isalpha():
            print(f"{YELLOW}Enter a single letter or 'hint'.{RESET}")
            continue
        if guess in guessed:
            print(f"{YELLOW}You already guessed '{guess.upper()}'.{RESET}")
            continue

        guessed.add(guess)
        if guess in word:
            hits = word.count(guess)
            score += int(hits * 20 * multiplier)
            print(f"{GREEN}Nice! '{guess.upper()}' is in the word.{RESET}")
            if all(c in guessed for c in word):
                won = True
                break
        else:
            tries -= 1
            print(f"{RED}Wrong guess!{RESET}")

    stats["games_played"] += 1
    if won:
        bonus = int((100 + tries * 15) * multiplier)
        score += bonus
        stats["games_won"] += 1
        print(f"\n{GREEN}You win! Word: '{word.upper()}' | Final score: {score}{RESET}")
    else:
        print(f"{BLUE}{get_stage(0, max_tries)}{RESET}")
        print(f"\n{RED}Game over! Word: '{word.upper()}' | Final score: {score}{RESET}")

    if score > stats["best_score"]:
        stats["best_score"] = score
    save_stats(stats)


def main() -> None:
    stats = load_stats()
    while True:
        show_welcome()
        choice = choose_option("Select an option (1-4): ", ["1", "2", "3", "4"])

        if choice == "1":
            while True:
                level_name, max_tries, multiplier = pick_difficulty()
                category, word = pick_category()
                play_round(level_name, max_tries, multiplier, category, word, stats)
                again = choose_option("Play another round? (y/n): ", ["y", "n", "Y", "N"]).lower()
                if again != "y":
                    break
        elif choice == "2":
            show_instructions()
        elif choice == "3":
            show_stats(stats)
        else:
            print("Goodbye!")
            break


if __name__ == "__main__":
    main()