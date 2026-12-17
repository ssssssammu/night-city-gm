"""Night City GM: a multiplayer AI Game Master for use with Cyberpunk RED.

Run with:  python app.py   then open http://127.0.0.1:7860 in one browser tab per player.
"""
import os

os.environ.setdefault("GRADIO_ANALYTICS_ENABLED", "False")  # No usage tracking.

import gradio as gr

import gm
from game_state import MAX_PLAYERS, PRONOUNS, Table
from rules import INTERFACE, ROLES, SKILLS
from tables import GIG_TYPES

TABLE = Table()          # One shared table for every connected browser tab.
REFRESH_SECONDS = 1.5    # How often each tab checks the shared table for changes.
CSS = '#feed button[aria-label="Clear"] { display: none; }'   # The shared log can't be cleared per tab.

DISCLAIMER = (
    "Night City GM is unofficial content provided under the Homebrew Content Policy of "
    "R. Talsorian Games and is not approved or endorsed by RTG. This content references "
    "materials that are the property of R. Talsorian Games and its licensees."
)


# ----- Rendering: turn the shared table into text for one player's screen ------

def render_crew():
    """Show the turn order, marking whose turn it is and each player's Luck."""
    if not TABLE.players:
        return "*No one at the table yet.*"
    lines = []
    current = TABLE.current_player() if TABLE.phase == "playing" else None
    for p in TABLE.players:
        c = p["character"]
        marker = "▶️" if current and p["id"] == current["id"] else "▫️"
        lines.append(f"{marker} **{p['name']}** ({p['pronouns']}) — {c['role']} · "
                     f"Luck {c['luck_left']}/{c['stats']['LUCK']}")
    return "\n\n".join(lines)


def render_character(player_id):
    """Show the full character sheet for the player viewing this tab."""
    player = TABLE.find(player_id)
    if not player:
        return "*Join the crew to get your character sheet.*"
    c = player["character"]
    stats = " · ".join(f"**{k}** {v}" for k, v in c["stats"].items())
    rows = []
    for skill, level in sorted(c["skills"].items(), key=lambda kv: (-kv[1], kv[0])):
        stat = SKILLS[skill]
        rows.append(f"| {skill} | {stat} | {level} | {c['stats'][stat] + level} |")
    if c["role"] == "Netrunner":
        rows.insert(0, f"| {INTERFACE} | — | {c['ability_rank']} | {c['ability_rank']} |")
    return (
        f"### {player['name']} ({player['pronouns']}) — {c['role']}\n"
        f"**Role Ability:** {c['ability']} (Rank {c['ability_rank']}) · **HP** {c['hp']} · "
        f"**Luck left:** {c['luck_left']}\n\n{stats}\n\n"
        f"| Skill | STAT | Level | Base |\n|---|---|---|---|\n" + "\n".join(rows) +
        f"\n\n**Gear:** {c['gear']}"
    )


def render_gig():
    """Show the public part of the current gig (never the hidden complication or twist)."""
    g = TABLE.gig
    if not g:
        return "*No gig yet. Seat the crew, then press **Start a new gig**.*"
    state = {"playing": "In progress", "ended": "Finished", "lobby": "Waiting"}[TABLE.phase]
    return (f"### {g['title']}\n**Type:** {g['type']} · **Status:** {state}\n\n"
            f"**Fixer:** {g['fixer']}\n\n**Location:** {g['location']}\n\n"
            f"**Objective:** {g['objective']}\n\n**Pay:** {g['payout']} eb each")


def render_status(player_id):
    """Tell this player what is happening right now and whether it is their turn."""
    if TABLE.busy:
        return "🧠 **The GM is thinking…**"
    if not TABLE.find(player_id):
        return "👋 Enter a handle, pick a Role and pronouns, then press **Join the crew**."
    if TABLE.phase == "lobby":
        return "⏳ Waiting for someone to start a gig."
    if TABLE.phase == "ended":
        return "🏁 The gig is over. Start a new gig to keep playing."
    current = TABLE.current_player()
    if current["id"] == player_id:
        return "🎯 **It's your turn.** Describe what your character does."
    return f"⏳ Waiting for **{current['name']}** to act."


def view(player_id):
    """Build every display for one tab, plus the table version it now shows."""
    return (list(TABLE.log), render_status(player_id), render_crew(),
            render_character(player_id), render_gig(), TABLE.version)


# ----- Event handlers -----------------------------------------------------------

def on_refresh(player_id, seen_version):
    """Timer tick: redraw this tab only if the shared table changed."""
    if TABLE.version == seen_version:
        return [gr.skip()] * 6
    return view(player_id)


def on_join(name, role, pronouns, player_id):
    """Seat this tab's player at the table."""
    player_id, message = TABLE.join(name, role, pronouns, player_id)
    return (player_id, message) + view(player_id)


def on_start(gig_type, player_id):
    """Roll and start a new gig."""
    message = TABLE.start_gig(player_id, gig_type)
    return (message,) + view(player_id)


def on_act(action, luck, player_id):
    """Submit this player's action for the current turn."""
    message = TABLE.take_action(player_id, action, luck)
    keep_text = action if message != "Done." else ""   # Clear the box only when the turn went through.
    return (keep_text, 0, "" if message == "Done." else message) + view(player_id)


def on_skip(player_id):
    """Skip the current player's turn."""
    return (TABLE.skip_turn(player_id),) + view(player_id)


def on_reset(player_id):
    """Clear the whole table so a new group can play."""
    if TABLE.busy:
        return ("The GM is busy. Try again in a moment.", None) + view(None)
    with TABLE.lock:
        TABLE.reset()
        TABLE.version += 1
    return ("Table cleared. Everyone needs to join again.", None) + view(None)


# ----- Layout -------------------------------------------------------------------

def build_app():
    """Create the Gradio interface and wire up every button."""
    with gr.Blocks(title="Night City GM") as demo:
        player_id = gr.State(None)
        seen_version = gr.State(-1)

        gr.Markdown("# 🌃 Night City GM\n*A multiplayer AI Game Master for use with Cyberpunk RED.* "
                    f"Up to {MAX_PLAYERS} players: open this page in one browser tab per player.")

        with gr.Row():
            with gr.Column(scale=3):
                log = gr.Chatbot(label="Night City feed", elem_id="feed", height=560, autoscroll=True,
                                 feedback_options=None, group_consecutive_messages=False,
                                 buttons=[])
                status = gr.Markdown()
                with gr.Row():
                    action = gr.Textbox(label="Your action", scale=5, max_lines=3,
                                        placeholder="e.g. I sweet-talk the bouncer into letting us in")
                    luck = gr.Number(label="Spend Luck", value=0, minimum=0, precision=0, scale=1)
                with gr.Row():
                    act_btn = gr.Button("Act", variant="primary")
                    skip_btn = gr.Button("Skip current turn")
                act_notice = gr.Markdown()

            with gr.Column(scale=2):
                with gr.Accordion("Join the crew", open=True):
                    name = gr.Textbox(label="Handle", placeholder="e.g. Vex")
                    role = gr.Dropdown(list(ROLES.keys()), label="Role", value="Solo")
                    pronouns = gr.Dropdown(PRONOUNS, label="Pronouns", value="they/them")
                    join_btn = gr.Button("Join the crew", variant="primary")
                    join_notice = gr.Markdown()
                with gr.Accordion("Gig", open=True):
                    gig_md = gr.Markdown()
                    gig_type = gr.Dropdown(["Random"] + GIG_TYPES, value="Random", label="Gig type")
                    start_btn = gr.Button("Start a new gig")
                    start_notice = gr.Markdown()
                with gr.Accordion("Crew & turn order", open=True):
                    crew_md = gr.Markdown()
                with gr.Accordion("Your character sheet", open=False):
                    char_md = gr.Markdown()
                reset_btn = gr.Button("Reset table (everyone leaves)", variant="stop", size="sm")

        gr.Markdown(f"<sub>{DISCLAIMER}</sub>")

        displays = [log, status, crew_md, char_md, gig_md, seen_version]

        timer = gr.Timer(REFRESH_SECONDS)
        timer.tick(on_refresh, [player_id, seen_version], displays,
                   show_progress="hidden", concurrency_limit=None)
        demo.load(view, [player_id], displays)

        join_btn.click(on_join, [name, role, pronouns, player_id], [player_id, join_notice] + displays,
                       concurrency_limit=None)
        start_btn.click(on_start, [gig_type, player_id], [start_notice] + displays,
                        concurrency_limit=None)
        act_inputs = [action, luck, player_id]
        act_outputs = [action, luck, act_notice] + displays
        act_btn.click(on_act, act_inputs, act_outputs, concurrency_limit=None)
        action.submit(on_act, act_inputs, act_outputs, concurrency_limit=None)
        skip_btn.click(on_skip, [player_id], [act_notice] + displays, concurrency_limit=None)
        reset_btn.click(on_reset, [player_id], [join_notice, player_id] + displays,
                        concurrency_limit=None)
    return demo


if __name__ == "__main__":
    if not os.getenv("GROQ_API_KEY"):
        print("WARNING: GROQ_API_KEY is not set. Copy .env.example to .env and add your key.")
    print(f"Using Groq model: {gm.MODEL}")
    build_app().launch(server_name=os.getenv("HOST", "127.0.0.1"),
                       server_port=int(os.getenv("PORT", "7860")), css=CSS)
