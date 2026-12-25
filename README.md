# Password Generator and Strength Checker

A command-line Python tool that generates secure passwords, rates how strong a password is, and checks whether it has shown up in known data breaches.

Created by Aidan Giles for CSI-160, December 2026.

## Features

- **Generate passwords** from 8 to 64 characters long, always with at least one lowercase letter, uppercase letter, number, and symbol
- **Rate password strength** as WEAK, MEDIUM, or STRONG, with tips for improving it. Any password found in a breach is rated WEAK
- **Check for breaches** using the [Have I Been Pwned](https://haveibeenpwned.com/Passwords) Pwned Passwords API, without sending your password over the internet
- **View past checks** in a history that never includes the passwords themselves

## Getting Started

You need Python 3 and the `requests` library. Everything else comes with Python.

1. Download or clone this repository, then open a terminal in its folder.
2. Install `requests`:

   ```
   pip install requests
   ```

3. Run the program:

   ```
   python password_tool.py
   ```

   On macOS or Linux, you may need `pip3` and `python3` instead.

## Usage

Choose an option by typing its number:

```
--- Password Tool ---
1. Generate a password
2. Check password
3. View check history
4. Quit
Choose: 1
Password length (8-64): 16
Your new password is: 27-lZPTEV%W&qWpX
```

When you check a password, your typing stays hidden. The score and tips look like this:

```
Enter a password (hidden):
Score: 3/6 - WEAK
Tips: add an uppercase letter, add a symbol, use 12 or more characters
```

The breach result appears next. If the password has been in a breach, it's rated WEAK even if it meets every scoring rule:

```
Enter a password (hidden):
Score: 6/6 - WEAK
WARNING: this password has been seen 1,234 times in data breaches. Don't use it!
```

The count above is just an example. If the service can't be reached, the program skips that step and bases the rating on the score alone.

## How It Works

### Password generation

The program uses Python's `secrets` module, which is designed for security, instead of `random`. It picks one character from each of the four types, fills the remaining length from all of them, and shuffles the result so the order isn't predictable.

### Strength scoring

A password earns one point for each rule it meets:

| Rule | Points |
| --- | --- |
| Has a lowercase letter | 1 |
| Has an uppercase letter | 1 |
| Has a number | 1 |
| Has a symbol | 1 |
| At least 8 characters | 1 |
| At least 12 characters | 1 |

| Score | Rating |
| --- | --- |
| 6 | STRONG |
| 4-5 | MEDIUM |
| 0-3 | WEAK |

A password found in a data breach is always rated WEAK, whatever its score.

### Breach checking

1. The program hashes the password with SHA-1 on your computer.
2. It sends only the first 5 characters of the hash to the API.
3. The API returns the endings of all breached password hashes that start with those 5 characters, along with how often each was seen.
4. The program looks for a match on your computer. If it finds one, it shows how many times the password has been seen and rates it WEAK.

The service never receives the password or its full hash. This approach is called k-anonymity.

### Check history

Each check is saved to `check_history.json`, in the folder you run the program from. An entry contains only the date, the rating, and how many times the password was seen in breaches:

```json
{
  "date": "2026-12-25 01:38",
  "rating": "WEAK",
  "breach_count": null
}
```

A `breach_count` of `null` means the breach check couldn't be completed. To clear your history, delete the file while the program is closed.

## Limitations

- The score only looks at length and character types. It doesn't detect common words or patterns, so a predictable password can still be rated STRONG if it isn't found in a breach.
- The breach check needs an internet connection. Without one, a breached password like `Password123!` can still be rated STRONG.
- A password that isn't found in a breach isn't guaranteed to be safe.

## Credits

Breach data comes from [Have I Been Pwned](https://haveibeenpwned.com/).
