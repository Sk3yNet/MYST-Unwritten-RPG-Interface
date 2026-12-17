"""The explorers' tools (map, drama dice, field notes...) and how they are found during play.

A table either has every tool from the start (`tools_mode: all`, what tables made before 0.6 keep) or finds them as
it plays (`story`, the default for new tables). Adventures unlock tools from their scenes, each with an in-story
introduction (`unlock: {map: "Teo hands you a surveyor's map..."}`). Using a tool for the first time also unlocks
it: the GM calling for a roll brings out the drama dice, offering a compel introduces compels, and so on. The GM can
unlock or lock any tool from the GM Screen. Character sheets and live updates are never locked: players build their
explorers before the first link, and the table needs to stay in step.
"""
from __future__ import annotations

# key -> what players see. "how" is the plain explanation shown under the adventure's own introduction.
TOOLS: dict[str, dict] = {
    "map": {"name": "The Map", "icon": "⊕", "where": "My Explorer",
            "how": "Only what you've discovered is drawn. Tap a discovered area to read about it, or a ? at the "
                   "edge of the fog to ask the GM to explore it."},
    "roller": {"name": "The Drama Dice", "icon": "⚄\ufe0e", "where": "My Explorer and The Table",
               "how": "Roll four drama dice plus a skill against the opposition. After the roll you can invoke an "
                      "aspect for +2 or a reroll, paid with a drama point or a free invoke."},
    "suggest": {"name": "Field Notes", "icon": "✎", "where": "My Explorer",
                "how": "Ideas for what to try next, built from where you are, the scene's aspects, your best skills "
                       "and your drama points. “Set up the roll” fills in the drama dice for you."},
    "handouts": {"name": "Keepsakes", "icon": "❖", "where": "My Explorer → Handouts you've seen",
                 "how": "Everything the GM has shown you is kept, to look at again whenever you like."},
    "compels": {"name": "Compels", "icon": "⚑\ufe0e", "where": "The Table",
                "how": "Your aspects can get you into trouble. When the GM offers a compel, accept it for a drama "
                       "point or pay one to buy it off. You can suggest compels too, on The Table."},
    "deductions": {"name": "Deductions", "icon": "⁂", "where": "the Deduction tab",
                   "how": "When the table puzzles over a question together, everyone joins with a reason and rolls in "
                          "rounds. Winners declare facts, and the truth becomes an aspect."},
    "dni": {"name": "D'ni Lore", "icon": "◈", "where": "the D'ni Lore tab",
            "how": "The cavern clock, D'ni dates and numbers in base 25, a D'ni script writer, and the timeline of "
                   "your journey."},
    "rules": {"name": "The Rules", "icon": "§", "where": "the Rules tab",
              "how": "A quick reference to the rules in plain words: actions, outcomes, aspects, drama points and "
                     "consequences."},
}
ORDER = list(TOOLS)


def is_story(state: dict) -> bool:
    return state.get("tools_mode") == "story"


def unlocked(state: dict, key: str) -> bool:
    return key not in TOOLS or not is_story(state) or key in state.get("tools", [])


def flavour(mod, key: str) -> str:
    """The loaded adventure's introduction for a tool (the first scene that unlocks it), if it has one."""
    if mod:
        for s in mod.scenes.values():
            text = (s.get("unlock") or {}).get(key)
            if text:
                return str(text).strip()
    return ""


def unlock(state: dict, key: str, intro: str = "") -> bool:
    """Unlock `key` and queue its introduction for every explorer. False if it was already there."""
    if key not in TOOLS or unlocked(state, key):
        return False
    state.setdefault("tools", []).append(key)
    state["intro_seq"] = state.get("intro_seq", 0) + 1
    state.setdefault("intros", []).append({"seq": state["intro_seq"], "tool": key, "text": intro.strip()})
    return True


def lock(state: dict, key: str) -> bool:
    if key not in state.get("tools", []):
        return False
    state["tools"].remove(key)
    state["intros"] = [i for i in state.get("intros", []) if i["tool"] != key]
    return True


def pending_intros(state: dict, email: str) -> list[dict]:
    seen = state.get("intro_seen", {}).get(email, 0)
    return [{**i, **TOOLS[i["tool"]]} for i in state.get("intros", []) if i["seq"] > seen and i["tool"] in TOOLS]


def mark_seen(state: dict, email: str) -> None:
    state.setdefault("intro_seen", {})[email] = state.get("intro_seq", 0)


def first_use(ctx, key: str) -> bool:
    """Called where a tool is first needed (a roll call, a compel...): unlock it with the adventure's introduction."""
    from . import modules
    state = ctx.camp["state"]
    return unlock(state, key, flavour(modules.get(state.get("module")), key))


def where_unlocked(mod) -> dict[str, str]:
    """tool -> title of the first scene that unlocks it, for the GM Screen."""
    out: dict[str, str] = {}
    if mod:
        for s in mod.scenes.values():
            for k in s.get("unlock") or {}:
                out.setdefault(k, s["title"])
    return out
