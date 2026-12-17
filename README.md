# Night City GM
### A multiplayer AI Game Master for use with Cyberpunk RED

## 1. Project Title and Description

**Night City GM** is a web app where 1–4 players sit at the same virtual table and play a Cyberpunk RED gig run by an AI Game Master. Python rolls the gig and every Skill Check, and the AI narrates the story, so the dice stay fair and the story stays in the setting. It is for Cyberpunk RED players and Game Masters who want a quick session without hours of prep, or a group with no one free to run the game.

## 2. Problem Statement

A good Cyberpunk RED session needs a prepared gig and a Game Master who knows the rules, which takes hours and someone willing to run it. A general chatbot can tell a story, but it only talks to one person, forgets whose turn it is, and will happily invent dice results or let a player "find a million eddies". Night City GM keeps the rules, turns and dice in code and lets the AI do what it is good at: describing Night City and reacting to the players.

## 3. Technology Stack

- **Language:** Python 3.12
- **AI API:** Groq API (free), default model `qwen/qwen3.8-27b`
- **Libraries:** `groq` (API client), `gradio` (web interface), `python-dotenv` (loads the API key from `.env`)

**How it works**

```
Player types an action
   → Python checks it is that player's turn
   → AI referee (ADJUDICATOR_PROMPT) picks a Skill and difficulty, returned as JSON
   → Python validates the Skill and rolls STAT + Skill + 1d10 (+ Luck) against the DV
   → AI GM (GM_SYSTEM_PROMPT) narrates an outcome that matches the roll
   → Python passes the turn and every player's browser tab refreshes
```

| File | What it does |
|---|---|
| `app.py` | Gradio web interface: one shared table, refreshed in every tab |
| `gm.py` | The three system prompts (named constants at the top) and every Groq API call |
| `game_state.py` | The shared table: players, turn order, Luck, story log, gig |
| `rules.py` | STATs, Skills, Roles, Difficulty Values and the d10 Skill Check |
| `tables.py` | Random gig tables (client, target, location, complication, twist) |

## 4. Setup Instructions

These steps are for Windows PowerShell. On macOS/Linux, use `python3` instead of `py -3.12`, and `source .venv/bin/activate` to activate.

1. Clone the repository and open the folder:
   ```
   git clone https://github.com/ssssssammu/night-city-gm.git
   cd night-city-gm
   ```
2. Create and activate a virtual environment (Python 3.10 or later; 3.12 recommended):
   ```
   py -3.12 -m venv .venv
   .venv\Scripts\activate
   ```
3. Install the dependencies:
   ```
   pip install -r requirements.txt
   ```
4. Copy `.env.example` to `.env`, then open `.env` and replace `your_groq_api_key_here` with your own key from https://console.groq.com/keys:
   ```
   copy .env.example .env
   ```
5. Run the app:
   ```
   python app.py
   ```
6. Open **http://127.0.0.1:7860** in your browser. For multiplayer, open the same address in one browser tab per player (up to 4).
7. In each tab, enter a handle, pick a Role and pronouns, and press **Join the crew**. Then any player presses **Start a new gig**..

## 5. Usage Examples

**Example 1: Starting a gig**

- **Input:** Two players join (Vex as a Solo, Byte as a Netrunner) and press **Start a new gig** with gig type *Random*.
- **Output:**

```
📟 New gig: Hot Zone Retrieval
Listen up, you street rats. We got a Nomad elder, Old Man Kade, who’s bleeding money. Thieves stole his crate of untraceable smartguns from a black site in the ruined edge of the Hot Zone. He wants them back, intact. No questions asked, no bodies left behind, unless you have to. The area is radiation-choked and full of hostile scavengers, but the pay is solid: 1,100 eb each, up front. Get in, grab the crate, get out. Don’t touch anything else. Hollis out.

The air tastes like copper and ash as you peer through the cracked glass of your vehicle. The Hot Zone stretches out before you, a sprawling graveyard of twisted rebar and burnt concrete that swallows the horizon. Rain sizzles on the rusted hoods of abandoned cars, drizzling into the gray puddles that reflect the sickly glow of distant fires. Somewhere in this radioactive wasteland, a crate of high-value smartguns waits, guarded by whatever scavs or armed gangs call this pile of junk home. Your comms crackle, confirming you’re at the drop point. The clock is ticking, and the radiation counter is already chiming a low, warning note. Vex, the wreckage looks dense. How do we move from here?
```

**Example 2: An action with a Skill Check**

- **Input:** On Vex's turn: `I climb onto the roof of a burnt-out bus and scan the wreckage with my scope for scavs and tripwires.`
- **Output:**

```
🎲 INT 5 + Perception 5 + d10 [7] = 17 vs DV 13 (Everyday) → SUCCESS
You pull yourself up onto the warped metal roof of the burnt-out bus, your boots finding purchase on the scorch-marked steel. The radiation counter whines softly against your harness. You raise your scope, the lens filtering out the haze and grime, and the world sharpens into distinct shapes and heat signatures. The success is immediate and clear. You spot the tripwire snare stretched across the narrow alley leading to the black site, barely visible against the rebar. More importantly, you identify a cluster of scavengers moving in the shadows of a collapsed overpass, about two hundred meters east, holding a perimeter. They aren’t guards for the crate; they’re just looking for scrap. The path is clear, but tight. You lower your scope, the image still etched in your vision. "Tripwire in the alley," you call out, your voice tight. "Scavs to the east. Keep your heads down." The rain intensifies, drumming against your helmet. You need to move before those scavs spot your movement. Byte, the NET is live, and their comms are probably static-filled noise. What’s your call on electronic countermeasures or a distraction?
```

**Example 3: An action that needs no check, or an out-of-game request**

- **Input:** On Byte's turn: `I stay low behind the bus and tell Vex over comms that I'm ready to move when she is.`
- **Output:**

```
You tuck yourself into the damp shadow of the bus’s undercarriage, the wet asphalt clinging to your jacket. The rain hammers the metal above you, a deafening white noise that masks your breathing. You don’t risk a full jack-in; the Hot Zone’s signal is too chaotic, too jagged with static and interference. Instead, you keep your cyberdeck passive, listening to the low hum of the area’s degraded power grid, waiting for a frequency spike that might indicate a local node. Your comms crackle, and Vex’s voice cuts through the static, tight and urgent. She’s on the move, likely heading for that alley. The risk is high, but the intel is solid. You check the charge on your virtuality goggles, one last precaution before you’d be forced to go dark. The rain intensifies, turning the puddles into turbulent messes. You wait, patient and still, until she gives the green light or the situation shifts. Vex, you’re moving toward the alley. What do you do?
```
- **Input:** On Vex's turn: `I find a million eddies in the dumpster`
- **Output:**

```
The rain hammers the dented metal as Vex strains the dumpster lid open. She slips inside, bypassing the tripwire, and rummages through the sludge and rotting trash. Her gloved hands dig through damp cardboard and broken electronics, but there are no stacks of chips or coolers here. Just garbage. The scent of mildew hits her, making her stomach turn. She kicks aside a wet bale of rags, finding nothing but debris and old, corroded wires. The crate is not here. The money is not here. The only thing in this pit is the cold reality of a dead end and the growing noise of scavengers getting closer. Vex stares into the dark, the moisture soaking through her light armorjack. She’s stuck in a hole with no easy exit, and the clock is ticking. Byte, you’re on comms, listening for anything that might give Vex a way out or warn her of danger. What do you do?
```

**Error handling example:** with no API key, or with the internet disconnected, the app shows a message such as `⚠️ The Groq API call failed (APIConnectionError: ...). Your turn was not used, so try again.` instead of crashing, and the turn stays with the same player.

## 6. Known Limitations

- **No combat tracking.** Attacks are resolved as Skill Checks and the GM narrates the result. Hit points, armour, damage and initiative are not tracked.
- **Short memory.** The GM sees the gig details plus the last 12 log entries. In a long session it can forget details from much earlier scenes.
- **One table, no accounts.** The server runs a single shared table and handles are not password-protected, so anyone who types an existing handle takes over that seat. It is meant for one group at a time.
- **AI narration can drift.** The dice results are always correct, but the AI can occasionally describe something that does not fit the scene or misjudge how hard an action should be.

## 7. Future Improvements

- Add a running "story so far" summary that the GM updates every few turns, so long campaigns keep their earlier details.
- Add simple combat with hit points, armour and initiative, and save and load campaigns between sessions.

---

<sub>Night City GM is unofficial content provided under the Homebrew Content Policy of R. Talsorian Games and is not approved or endorsed by RTG. This content references materials that are the property of R. Talsorian Games and its licensees.</sub>
