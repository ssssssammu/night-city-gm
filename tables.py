"""Random gig tables. Python rolls these so every gig starts from real randomness;
the AI GM then writes the story around whatever was rolled. All entries are this
project's own content."""
import random

GIG_TYPES = [
    "Extraction", "Data Heist", "Bodyguard", "Sabotage",
    "Retrieval", "Courier Run", "Infiltration", "Investigation",
]

FIXERS = [
    "Rosa 'Switchblade' Mendez", "Old Man Kanji", "Dex-9", "Mama Lin",
    "Velvet Okoro", "Hollis Crane", "Tito 'Two-Phones' Ruiz", "Sister Agnes",
]

CLIENTS = [
    "a Militech procurement officer who can't be seen hiring edgerunners",
    "a Biotechnica lab tech with a guilty conscience",
    "a Tyger Claws lieutenant settling a private score",
    "a Trauma Team paramedic whose partner went missing",
    "a Rocklin Augmentics middle manager chasing a promotion",
    "a Night City Council aide cleaning up after their boss",
    "a Nomad family elder who wants something of theirs back",
    "a Little China ripperdoc owed a very large favour",
    "a Ziggurat data broker who never shows their face",
    "a Media chasing the story that will make their career",
    "a Valentinos family elder protecting the neighbourhood",
    "an anonymous voice on a burner Agent, paying in advance",
]

TARGETS = [
    "a prototype cyberarm in a locked flight case",
    "a data shard full of shipping manifests",
    "a kidnapped braindance editor",
    "a crate of untraceable smartguns",
    "a witness to a corporate hit",
    "a sealed Biotechnica crop-virus sample",
    "an Exec's blackmail files",
    "a stolen access key for a Trauma Team AV",
    "a Maelstrom ripperdoc's client list",
    "a netrunner's cyberdeck holding stolen corporate code",
]

LOCATIONS = [
    "a flooded parking structure in Little China",
    "a noodle bar deep in the Combat Zone",
    "the reclamation docks of Watson Development",
    "a members-only rooftop club in Heywood",
    "the ruined edge of the Hot Zone",
    "a cookie-cutter suburb in Rancho Coronado",
    "a night market under an Old Japantown overpass",
    "a half-built megabuilding wrapped in scaffolding",
    "a Petrochem refinery on the city outskirts",
    "an abandoned subway station turned gang hangout",
]

COMPLICATIONS = [
    "a rival edgerunner crew was hired for the same job",
    "NCPD is running a sweep through the area tonight",
    "Maelstrom has claimed the location as new turf",
    "the target is booby-trapped",
    "the drop point has been compromised",
    "a netrunner is watching through every local camera",
    "a cyberpsycho is loose a few blocks away",
    "a blackout hits the whole block halfway through",
    "a Media is livestreaming everything nearby",
    "the client's own security doesn't know about the job",
]

TWISTS = [
    "the client originally stole the target and is cleaning up loose ends",
    "the 'cargo' is actually a person who doesn't want to be moved",
    "the payment eddies are traced, and someone dangerous will follow them",
    "the fixer has quietly sold the crew's names to the opposition",
    "the target is a decoy; the real prize is somewhere else in the building",
    "the opposition offers to pay the crew double to switch sides",
    "the client is already dead, and someone is impersonating them",
    "the job is a test set up by a corp recruiting deniable assets",
]

GIG_DIFFICULTY = ["Everyday", "Difficult", "Difficult", "Professional"]


def roll_gig(gig_type=None, rng=None):
    """Roll one result on every gig table and return them as a dict."""
    rng = rng or random
    if not gig_type or gig_type == "Random":
        gig_type = rng.choice(GIG_TYPES)
    difficulty = rng.choice(GIG_DIFFICULTY)
    base_pay = {"Everyday": 500, "Difficult": 800, "Professional": 1200}[difficulty]
    return {
        "type": gig_type,
        "fixer": rng.choice(FIXERS),
        "client": rng.choice(CLIENTS),
        "target": rng.choice(TARGETS),
        "location": rng.choice(LOCATIONS),
        "complication": rng.choice(COMPLICATIONS),
        "twist": rng.choice(TWISTS),
        "difficulty": difficulty,
        "payout": base_pay + 100 * rng.randint(0, 5),  # Eurobucks per crew member.
    }
