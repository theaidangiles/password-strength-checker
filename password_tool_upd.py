""" Password Generator and Strength Checker by Aidan Giles for CSI-160, December 2026.

Generates secure passwords, rates password strength, checks passwords
against known data breaches, and keeps a history of checks.
"""
import getpass
import hashlib
import json
import secrets
import string
from datetime import datetime
import requests

# Settings
SYMBOLS = "!@#$%^&*?-_+="
HISTORY_FILE = "check_history.json"
RULES = {
    "has_lower": 1,
    "has_upper": 1,
    "has_digit": 1,
    "has_symbol": 1,
    "length_8": 1,
    "length_12": 1,
}
TIPS = {
    "has_lower": "add a lowercase letter",
    "has_upper": "add an uppercase letter",
    "has_digit": "add a number",
    "has_symbol": "add a symbol",
    "length_8": "use at least 8 characters",
    "length_12": "use 12 or more characters",
}


# Generating Passwords
def generate_password(length):
    """Return a random password of the given length with every character type."""
    pools = [string.ascii_lowercase, string.ascii_uppercase, string.digits, SYMBOLS]
    all_chars = "".join(pools)

    # makes sure that every password gets one of each (lowercase, uppercase, digits, symbols)
    chars = [secrets.choice(pool) for pool in pools]

    while len(chars) < length:
        chars.append(secrets.choice(all_chars))

    secrets.SystemRandom().shuffle(chars)
    return "".join(chars)



# Checking Strength
    # clear example of passing parameters
def count_points(password, rules):
    """Score the password against each rule. Return the score and a list of tips."""
    met = {
        "has_lower": False,
        "has_upper": False,
        "has_digit": False,
        "has_symbol": False,
        "length_8": len(password) >= 8,
        "length_12": len(password) >= 12,
    }
    for char in password:
        if char.islower():
            met["has_lower"] = True
        elif char.isupper():
            met["has_upper"] = True
        elif char.isdigit():
            met["has_digit"] = True
        else:
            met["has_symbol"] = True
    score = 0
    tips = []
    for rule, points in rules.items():
        if met[rule]:
            score += points
        else:
            tips.append(TIPS[rule])
    return score, tips


def check_strength(password):
    """Return the rating, score, maximum score, and tips for a password."""
    score, tips = count_points(password, RULES)
    max_score = sum(RULES.values())
    if score == max_score:
        rating = "STRONG"
    elif score >= 4:
        rating = "MEDIUM"
    else:
        rating = "WEAK"
    return rating, score, max_score, tips


# Breach check w/ API
# hardest part by far
def check_breach(password):
    """Return how many times the password appears in known breaches (0 if none)."""
    sha1 = hashlib.sha1(password.encode("utf-8")).hexdigest().upper()
    prefix = sha1[:5]
    suffix = sha1[5:]

    url = f"https://api.pwnedpasswords.com/range/{prefix}"
    response = requests.get(url, timeout=5)
    response.raise_for_status()

    for line in response.text.splitlines():
        found_suffix, count = line.split(":")
        if found_suffix == suffix:
            return int(count)
    return 0



# Saving History

def load_history(filename):
    """Return the saved history list, or an empty list if there isn't one yet."""
    try:
        with open(filename, "r") as file:
            return json.load(file)
    except FileNotFoundError:
        return []
    except json.JSONDecodeError:
        print("The history file was damaged, so a new one will be started.")
        return []

# saves to a file
def save_history(history, filename):
    """Write the whole history list to the file."""
    with open(filename, "w") as file:
        json.dump(history, file, indent=2)


def log_check(history, rating, breach_count):
    """Add one check to the history and save it. The password is NOT stored."""
    entry = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "rating": rating,
        "breach_count": breach_count,
    }
    history.append(entry)
    save_history(history, HISTORY_FILE)




# Menu
def get_length():
    """Ask for a length until the user enters a whole number from 8 to 64."""
    while True:
        try:
            length = int(input("Password length (8-64): "))
        except ValueError:
            print("Please enter a whole number.")
            continue
        if 8 <= length <= 64:
            return length
        print("Length must be between 8 and 64.")


def generate_menu():
    """Menu option 1: make a new password"""
    length = get_length()
    password = generate_password(length)
    print(f"Your new password is: {password}")


def check_menu(history):
    """Menu option 2: score a password."""
    password = getpass.getpass("Enter a password (hidden): ")
    if not password:
        print("No password entered.")
        return
    rating, score, max_score, tips = check_strength(password)
    try:
        breach_count = check_breach(password)
    except requests.exceptions.RequestException:
        breach_count = None

    # a breached password is never safe, no matter how well it scores
    if breach_count:
        rating = "WEAK"

    print(f"Score: {score}/{max_score} - {rating}")
    if tips:
        print(f"Tips: {', '.join(tips)}")
    if breach_count is None:
        print("Couldn't reach the breach-check service. Skipping that step.")
    elif breach_count > 0:
        print(f"WARNING: this password has been seen {breach_count:,} times in data breaches. Don't use it!")
    else:
        print("Good news: this password wasn't found in any known breaches.")
    log_check(history, rating, breach_count)




def history_menu(history):
    """Menu option 3: show past checks."""
    if not history:
        print("No checks yet.")
        return
    print("\nDate              Rating   Times seen in breaches")
    for entry in history:
        if entry["breach_count"] is None:
            breaches = "not checked"
        else:
            breaches = f"{entry['breach_count']:,}"
        print(f"{entry['date']:<18}{entry['rating']:<9}{breaches}")



def main():
    """Show the menu until the user quits."""
    history = load_history(HISTORY_FILE)
    while True:
        print("\n--- Password Tool ---")
        print("1. Generate a password")
        print("2. Check password")
        print("3. View check history")
        print("4. Quit")
        choice = input("Choose: ").strip() # .strip() removes any unwanted spaces in string

        if choice == "1":
            generate_menu()
        elif choice == "2":
            check_menu(history)
        elif choice == "3":
            history_menu(history)
        elif choice == "4":
            print("Goodbye!")
            break
        else:
            print("Please choose 1, 2, 3, or 4.")

# makes sure that if anyone tries to ctrl c it doesnt brick the program
if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print("\nGoodbye!")
