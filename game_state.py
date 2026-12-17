"""The shared table that every connected browser tab plays at.

Python owns all game state here: who is seated, whose turn it is, Luck spent,
the story log and the gig. The AI GM is only asked for words.
"""
import threading
import uuid

import gm
from rules import ROLES, build_character, skill_check
from tables import roll_gig

MAX_PLAYERS = 4
MAX_ACTION_LENGTH = 300
PRONOUNS = ["he/him", "she/her", "they/them"]


class Table:
    """One shared game session that all players read from and act on."""

    def __init__(self):
        """Start with an empty table in the lobby."""
        self.lock = threading.Lock()
        self.reset()

    def reset(self):
        """Clear every player, the gig and the story log."""
        self.players = []          # List of {"id", "name", "pronouns", "character"} in turn order.
        self.phase = "lobby"       # lobby -> playing -> ended
        self.gig = None            # Rolled details plus the AI-written briefing.
        self.log = []              # Chat messages: {"role": "user"/"assistant", "content": str}.
        self.turn_index = 0
        self.busy = False          # True while the AI GM is writing.
        self.version = 0           # Increases on every change so tabs know to refresh.

    # ----- helpers -----------------------------------------------------------

    def _bump(self):
        """Mark the table as changed so every tab redraws."""
        self.version += 1

    def find(self, player_id):
        """Return the seated player with this id, or None."""
        return next((p for p in self.players if p["id"] == player_id), None)

    def current_player(self):
        """Return the player whose turn it is, or None if nobody is seated."""
        if not self.players:
            return None
        return self.players[self.turn_index % len(self.players)]

    def gig_text_for_gm(self):
        """Describe the gig for the AI, including the hidden complication and twist."""
        g = self.gig
        return (f"{g['title']} ({g['type']}, {g['difficulty']}). Fixer: {g['fixer']}. "
                f"Client: {g['client']}. Target: {g['target']}. Location: {g['location']}. "
                f"Pay: {g['payout']} eb each. Objective: {g['objective']}\n"
                f"HIDDEN complication: {g['complication']}\nHIDDEN twist: {g['twist']}")

    def recent_log_text(self):
        """Return the last few log entries as plain text (the GM's short-term memory)."""
        lines = [m["content"] for m in self.log[-gm.RECENT_LOG_ENTRIES:]]
        return "\n".join(lines)

    # ----- actions -----------------------------------------------------------

    def join(self, name, role, pronouns, player_id=None):
        """Seat a player (or re-seat a returning name) and return (player_id, message)."""
        name = (name or "").strip()
        if not name or len(name) > 20:
            return player_id, "Enter a handle between 1 and 20 characters."
        if role not in ROLES:
            return player_id, "Pick a Role first."
        if pronouns not in PRONOUNS:
            return player_id, "Pick your character's pronouns."
        with self.lock:
            existing = next((p for p in self.players if p["name"].lower() == name.lower()), None)
            if existing:
                return existing["id"], f"Welcome back, {existing['name']}. You're reconnected to your seat."
            if self.find(player_id):
                return player_id, "You're already seated at the table."
            if len(self.players) >= MAX_PLAYERS:
                return player_id, f"The table is full ({MAX_PLAYERS} players)."
            new_id = uuid.uuid4().hex
            self.players.append({"id": new_id, "name": name, "pronouns": pronouns,
                                 "character": build_character(role)})
            self.log.append({"role": "assistant",
                             "content": f"🟢 **{name}** ({pronouns}) joins the crew as a **{role}**."})
            self._bump()
            return new_id, f"You're in, {name}."

    def start_gig(self, player_id, gig_type):
        """Roll a new gig, have the AI write its briefing, and begin play. Returns a status message."""
        with self.lock:
            if not self.find(player_id):
                return "Join the table before starting a gig."
            if self.busy:
                return "The GM is busy. Try again in a moment."
            self.busy = True
            rolled = roll_gig(gig_type)
            players = [dict(p) for p in self.players]
            self._bump()
        try:
            written = gm.write_gig(rolled, players)
        except gm.GMError as exc:
            with self.lock:
                self.busy = False
                self._bump()
            return f"⚠️ {exc}"

        with self.lock:
            self.gig = {**rolled, **written}
            self.phase = "playing"
            self.turn_index = 0
            for p in self.players:   # Luck refreshes at the start of each gig.
                p["character"]["luck_left"] = p["character"]["stats"]["LUCK"]
            self.log.append({"role": "assistant",
                             "content": f"📟 **New gig: {written['title']}**\n\n*{written['briefing']}*"})
            self.log.append({"role": "assistant", "content": written["opening_scene"]})
            self.busy = False
            self._bump()
        return "Gig started. Good luck, choom."

    def take_action(self, player_id, action, luck):
        """Run one turn: validate, let the AI choose a check, roll it in code, narrate, pass the turn."""
        action = (action or "").strip()
        luck = int(luck or 0)
        with self.lock:
            player = self.find(player_id)
            if not player:
                return "Join the table first."
            if self.phase != "playing":
                return "No gig is running. Start a gig first."
            if self.busy:
                return "The GM is still narrating. Wait a moment."
            if self.current_player()["id"] != player_id:
                return f"It's {self.current_player()['name']}'s turn, not yours."
            if not action:
                return "Describe what your character does."
            if len(action) > MAX_ACTION_LENGTH:
                return f"Keep your action under {MAX_ACTION_LENGTH} characters."
            character = player["character"]
            if luck < 0 or luck > character["luck_left"]:
                return f"You only have {character['luck_left']} Luck left."
            self.busy = True
            name = player["name"]
            pronouns = player["pronouns"]
            crew = gm.crew_text(self.players)
            self.log.append({"role": "user", "content": f"**{name}** ({character['role']}): {action}"})
            gig_text = self.gig_text_for_gm()
            recent = self.recent_log_text()
            next_player = self.players[(self.turn_index + 1) % len(self.players)]["name"]
            self._bump()

        try:
            ruling = gm.adjudicate(action, name, character, pronouns, gig_text, recent)
            check = None
            if ruling:
                check = skill_check(character, ruling["skill"], ruling["difficulty"], luck)
            narration = gm.narrate(action, name, character, pronouns, check, gig_text, recent,
                                   next_player, crew)
        except gm.GMError as exc:
            with self.lock:
                self.log.pop()      # Remove the unanswered action so the turn can be retried.
                self.busy = False
                self._bump()
            return f"⚠️ {exc} Your turn was not used, so try again."

        with self.lock:
            if check:
                character["luck_left"] -= luck
                self.log.append({"role": "assistant", "content": f"🎲 {check['summary']}"})
            ended = None
            for tag in ("[GIG COMPLETE]", "[GIG FAILED]"):
                if tag in narration:
                    narration = narration.replace(tag, "").strip()
                    ended = tag
            self.log.append({"role": "assistant", "content": narration})
            if ended:
                self.phase = "ended"
                result = ("✅ **Gig complete!** Each crew member earns "
                          f"**{self.gig['payout']} eb**." if ended == "[GIG COMPLETE]"
                          else "❌ **Gig failed.** No pay this time.")
                self.log.append({"role": "assistant", "content": result + " Start a new gig when you're ready."})
            else:
                self.turn_index = (self.turn_index + 1) % len(self.players)
            self.busy = False
            self._bump()
        return "Done."

    def skip_turn(self, player_id):
        """Pass the spotlight to the next player (for someone who is away)."""
        with self.lock:
            if not self.find(player_id):
                return "Join the table first."
            if self.phase != "playing" or self.busy:
                return "You can only skip a turn during a gig while the GM isn't writing."
            skipped = self.current_player()["name"]
            self.turn_index = (self.turn_index + 1) % len(self.players)
            self.log.append({"role": "assistant",
                             "content": f"⏭️ {skipped}'s turn was skipped. "
                                        f"Over to **{self.current_player()['name']}**."})
            self._bump()
            return f"Skipped {skipped}."
