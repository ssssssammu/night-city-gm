"""Game rules for the AI GM: STATs, Skills, Roles and the d10 Skill Check.

Mechanics follow the Cyberpunk RED core check (STAT + Skill + 1d10 against a
Difficulty Value). All character numbers below are this project's own
starting-level templates, not text copied from any rulebook.
"""
import math
import random

# The ten STATs, in character-sheet order.
STATS = ["INT", "REF", "DEX", "TECH", "COOL", "WILL", "LUCK", "MOVE", "BODY", "EMP"]

# Every Skill on the character sheet, mapped to the STAT it is rolled with.
SKILLS = {
    # Awareness
    "Concentration": "WILL", "Conceal/Reveal Object": "INT", "Lip Reading": "INT",
    "Perception": "INT", "Tracking": "INT",
    # Body
    "Athletics": "DEX", "Contortionist": "DEX", "Dance": "DEX", "Endurance": "WILL",
    "Resist Torture/Drugs": "WILL", "Stealth": "DEX",
    # Control
    "Drive Land Vehicle": "REF", "Pilot Air Vehicle": "REF", "Pilot Sea Vehicle": "REF",
    "Riding": "REF",
    # Education
    "Accounting": "INT", "Animal Handling": "INT", "Bureaucracy": "INT", "Business": "INT",
    "Composition": "INT", "Criminology": "INT", "Cryptography": "INT", "Deduction": "INT",
    "Education": "INT", "Gamble": "INT", "Language (Streetslang)": "INT",
    "Library Search": "INT", "Local Expert (Your Home)": "INT", "Science": "INT",
    "Tactics": "INT", "Wilderness Survival": "INT",
    # Fighting
    "Brawling": "DEX", "Evasion": "DEX", "Martial Arts": "DEX", "Melee Weapon": "DEX",
    # Performance
    "Acting": "COOL", "Play Instrument": "TECH",
    # Ranged Weapons
    "Archery": "REF", "Autofire": "REF", "Handgun": "REF", "Heavy Weapons": "REF",
    "Shoulder Arms": "REF",
    # Social
    "Bribery": "COOL", "Conversation": "EMP", "Human Perception": "EMP",
    "Interrogation": "COOL", "Persuasion": "COOL", "Personal Grooming": "COOL",
    "Streetwise": "COOL", "Trading": "COOL", "Wardrobe & Style": "COOL",
    # Technique
    "Air Vehicle Tech": "TECH", "Basic Tech": "TECH", "Cybertech": "TECH",
    "Demolitions": "TECH", "Electronics/Security Tech": "TECH", "First Aid": "TECH",
    "Forgery": "TECH", "Land Vehicle Tech": "TECH", "Paint/Draw/Sculpt": "TECH",
    "Paramedic": "TECH", "Photography/Film": "TECH", "Pick Lock": "TECH",
    "Pick Pocket": "TECH", "Sea Vehicle Tech": "TECH", "Weaponstech": "TECH",
}

# Netrunners roll their Interface Role Ability (Rank + 1d10, no STAT) for NET actions.
INTERFACE = "Interface (Netrunning)"

# Skills every new character starts with at level 2.
BASIC_SKILLS = [
    "Athletics", "Brawling", "Concentration", "Conversation", "Education", "Evasion",
    "First Aid", "Human Perception", "Language (Streetslang)", "Local Expert (Your Home)",
    "Perception", "Persuasion", "Stealth",
]

# Difficulty Values, from easiest to hardest.
DV_LEVELS = {
    "Simple": 9,
    "Everyday": 13,
    "Difficult": 15,
    "Professional": 17,
    "Heroic": 21,
    "Incredible": 24,
    "Legendary": 29,
}

# NET actions roll Interface Rank + 1d10 against the lower DVs used for NET
# Architectures (6, 8, 10, 12); the top three steps extend that pattern.
NET_DV_LEVELS = {
    "Simple": 6,
    "Everyday": 6,
    "Difficult": 8,
    "Professional": 10,
    "Heroic": 12,
    "Incredible": 14,
    "Legendary": 16,
}

# Starting-level character templates for the ten Roles (this project's own numbers).
ROLES = {
    "Solo": {
        "ability": "Combat Awareness",
        "stats": {"INT": 5, "REF": 8, "DEX": 7, "TECH": 4, "COOL": 6, "WILL": 6,
                  "LUCK": 5, "MOVE": 6, "BODY": 7, "EMP": 4},
        "skills": {"Handgun": 6, "Shoulder Arms": 6, "Autofire": 4, "Melee Weapon": 5,
                   "Evasion": 6, "Brawling": 4, "Perception": 5, "Tactics": 4,
                   "Resist Torture/Drugs": 3, "Athletics": 4},
        "gear": "Very heavy pistol, assault rifle, light armorjack, combat knife",
    },
    "Netrunner": {
        "ability": "Interface",
        "stats": {"INT": 7, "REF": 6, "DEX": 6, "TECH": 7, "COOL": 5, "WILL": 5,
                  "LUCK": 5, "MOVE": 5, "BODY": 4, "EMP": 5},
        "skills": {"Electronics/Security Tech": 6, "Basic Tech": 5, "Cryptography": 5,
                   "Library Search": 5, "Handgun": 4, "Evasion": 4, "Stealth": 4,
                   "Conceal/Reveal Object": 3, "Perception": 4},
        "gear": "Cyberdeck, virtuality goggles, interface plugs, medium pistol",
    },
    "Tech": {
        "ability": "Maker",
        "stats": {"INT": 6, "REF": 6, "DEX": 5, "TECH": 8, "COOL": 4, "WILL": 6,
                  "LUCK": 5, "MOVE": 5, "BODY": 6, "EMP": 5},
        "skills": {"Basic Tech": 6, "Weaponstech": 5, "Electronics/Security Tech": 5,
                   "Land Vehicle Tech": 4, "Cybertech": 4, "Demolitions": 3,
                   "First Aid": 3, "Handgun": 4, "Shoulder Arms": 3, "Perception": 4},
        "gear": "Tech toolkit, flashlight, shotgun, duct tape (lots)",
    },
    "Medtech": {
        "ability": "Medicine",
        "stats": {"INT": 7, "REF": 5, "DEX": 6, "TECH": 7, "COOL": 5, "WILL": 6,
                  "LUCK": 5, "MOVE": 5, "BODY": 5, "EMP": 6},
        "skills": {"Paramedic": 6, "First Aid": 6, "Science": 4, "Deduction": 4,
                   "Human Perception": 5, "Basic Tech": 4, "Cybertech": 3,
                   "Handgun": 4, "Concentration": 4, "Resist Torture/Drugs": 3},
        "gear": "Medtech bag, airhypo, cryopump, medium pistol",
    },
    "Fixer": {
        "ability": "Operator",
        "stats": {"INT": 7, "REF": 5, "DEX": 5, "TECH": 4, "COOL": 7, "WILL": 6,
                  "LUCK": 6, "MOVE": 5, "BODY": 5, "EMP": 7},
        "skills": {"Trading": 6, "Persuasion": 6, "Streetwise": 6, "Bribery": 5,
                   "Business": 4, "Human Perception": 5, "Local Expert (Your Home)": 5,
                   "Conversation": 4, "Handgun": 4, "Evasion": 3},
        "gear": "Burner Agents, encrypted contacts list, heavy pistol, good jacket",
    },
    "Rockerboy": {
        "ability": "Charismatic Impact",
        "stats": {"INT": 5, "REF": 6, "DEX": 6, "TECH": 5, "COOL": 8, "WILL": 6,
                  "LUCK": 5, "MOVE": 5, "BODY": 5, "EMP": 7},
        "skills": {"Play Instrument": 6, "Composition": 5, "Persuasion": 6,
                   "Wardrobe & Style": 5, "Streetwise": 4, "Human Perception": 4,
                   "Acting": 4, "Conversation": 4, "Brawling": 4, "Handgun": 3},
        "gear": "Electric guitar, amp, heavy pistol, stage leathers",
    },
    "Media": {
        "ability": "Credibility",
        "stats": {"INT": 7, "REF": 5, "DEX": 6, "TECH": 5, "COOL": 6, "WILL": 6,
                  "LUCK": 5, "MOVE": 5, "BODY": 4, "EMP": 7},
        "skills": {"Composition": 6, "Deduction": 5, "Library Search": 5,
                   "Photography/Film": 5, "Human Perception": 6, "Conversation": 5,
                   "Persuasion": 4, "Stealth": 4, "Lip Reading": 3, "Handgun": 3},
        "gear": "Video camera, audio recorder, Agent with screamsheet contacts, light pistol",
    },
    "Exec": {
        "ability": "Teamwork",
        "stats": {"INT": 7, "REF": 5, "DEX": 5, "TECH": 4, "COOL": 7, "WILL": 6,
                  "LUCK": 5, "MOVE": 5, "BODY": 5, "EMP": 6},
        "skills": {"Business": 6, "Bureaucracy": 5, "Accounting": 4, "Persuasion": 6,
                   "Personal Grooming": 5, "Wardrobe & Style": 4, "Human Perception": 5,
                   "Lip Reading": 3, "Handgun": 4, "Evasion": 3},
        "gear": "Corporate ID, business suit with light armor lining, heavy pistol",
    },
    "Lawman": {
        "ability": "Backup",
        "stats": {"INT": 6, "REF": 7, "DEX": 6, "TECH": 5, "COOL": 6, "WILL": 6,
                  "LUCK": 5, "MOVE": 5, "BODY": 6, "EMP": 4},
        "skills": {"Handgun": 6, "Shoulder Arms": 5, "Criminology": 5, "Interrogation": 5,
                   "Tracking": 4, "Deduction": 4, "Perception": 5, "Drive Land Vehicle": 4,
                   "Brawling": 4, "Evasion": 4},
        "gear": "Badge, heavy pistol, shotgun, handcuffs, radio scanner",
    },
    "Nomad": {
        "ability": "Moto",
        "stats": {"INT": 5, "REF": 7, "DEX": 6, "TECH": 6, "COOL": 5, "WILL": 6,
                  "LUCK": 5, "MOVE": 6, "BODY": 6, "EMP": 5},
        "skills": {"Drive Land Vehicle": 6, "Land Vehicle Tech": 4, "Wilderness Survival": 5,
                   "Animal Handling": 3, "Shoulder Arms": 5, "Handgun": 4,
                   "Melee Weapon": 4, "Tracking": 4, "Athletics": 4, "Evasion": 4},
        "gear": "Family vehicle, road maps, assault rifle, machete",
    },
}

ROLE_ABILITY_RANK = 4  # Starting Role Ability Rank for a new character.


def build_character(role):
    """Return a fresh character dict (STATs, Skill levels, Luck) for the chosen Role."""
    template = ROLES[role]
    skills = {name: 2 for name in BASIC_SKILLS}
    for name, level in template["skills"].items():
        skills[name] = max(skills.get(name, 0), level)
    character = {
        "role": role,
        "ability": template["ability"],
        "ability_rank": ROLE_ABILITY_RANK,
        "stats": dict(template["stats"]),
        "skills": skills,
        "gear": template["gear"],
        "luck_left": template["stats"]["LUCK"],
    }
    character["hp"] = 10 + 5 * math.ceil((character["stats"]["BODY"] + character["stats"]["WILL"]) / 2)
    return character


def rollable_skills(character):
    """List every Skill name this character may roll, including Interface for Netrunners."""
    names = list(SKILLS.keys())
    if character["role"] == "Netrunner":
        names.append(INTERFACE)
    return names


def check_parts(character, skill):
    """Return (stat_name, stat_value, skill_level) used for a check with the given Skill."""
    if skill == INTERFACE:
        return None, 0, character["ability_rank"]
    stat = SKILLS[skill]
    return stat, character["stats"][stat], character["skills"].get(skill, 0)


def skill_check(character, skill, dv_level, luck_spent=0, rng=None):
    """Roll STAT + Skill + 1d10 (+ Luck) against a DV, applying critical success/failure."""
    rng = rng or random
    dv = NET_DV_LEVELS[dv_level] if skill == INTERFACE else DV_LEVELS[dv_level]
    stat, stat_value, level = check_parts(character, skill)

    first = rng.randint(1, 10)
    extra = 0
    crit = None
    if first == 10:
        extra = rng.randint(1, 10)      # Critical success: roll again and add.
        crit = "success"
    elif first == 1:
        extra = -rng.randint(1, 10)     # Critical failure: roll again and subtract.
        crit = "failure"

    total = stat_value + level + first + extra + luck_spent
    success = total > dv                 # The total must beat the DV.

    parts = [f"{stat} {stat_value}"] if stat else []
    parts.append(f"{skill} {level}")
    die = f"d10 [{first}]"
    if crit == "success":
        die = f"d10 [10, crit! +{extra}]"
    elif crit == "failure":
        die = f"d10 [1, crit fail! {extra}]"
    parts.append(die)
    if luck_spent:
        parts.append(f"Luck {luck_spent}")

    return {
        "skill": skill,
        "dv_level": dv_level,
        "dv": dv,
        "total": total,
        "success": success,
        "crit": crit,
        "summary": f"{' + '.join(parts)} = {total} vs DV {dv} ({dv_level}) → "
                   f"{'SUCCESS' if success else 'FAILURE'}",
    }
