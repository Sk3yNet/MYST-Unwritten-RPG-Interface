"""Writes each adventure's `unlock:` blocks: where in the story the explorers find each of their tools.

Every adventure introduces all eight tools, so a table can start anywhere; tools a table already has are skipped.
Run: python3 campaigns/tools/unlocks.py   (rewrites the `unlock:` block of each listed scene in campaign.yaml)
"""
import re
import textwrap
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

UNLOCKS = {
    "flooded-archive": {
        "arrival": {
            "map": "Ilse Varga's message came with a damp survey sheet of the Archive, most of its rooms still blank. "
                   "As you explore, you'll fill it in.",
            "roller": "By the landing hangs a Restoration pouch of four carved stones, each marked plus, minus or "
                      "blank. Surveyors throw them when luck decides: one set for each of you.",
            "rules": "Pinned inside the landing door is a crew card, \"How We Do Things Down Here\", worn soft from "
                     "being read.",
        },
        "drain": {
            "suggest": "You start keeping field notes, as every Restoration surveyor does: what's here, and what "
                       "you could try.",
            "compels": "The Archive seems to know you: your curiosity, your caution, your pride. Sometimes it turns "
                       "them against you, and pays you for it.",
        },
        "vault": {
            "deductions": "The Vault asks its question in carved D'ni. No single clue answers it, so you'll have to "
                          "reason it out together.",
            "handouts": "You start a waxed folder for the pages and rubbings you find, so the water takes nothing "
                        "else.",
        },
        "shore": {
            "dni": "Ilse's journal has a D'ni counting table copied into its back cover, and a note on the cavern's "
                   "time. You copy both into yours.",
        },
    },
    "concordance": {
        "waking": {
            "map": "On the Sanctuary's chart table lies a blank atlas with your names on the flyleaf. Its pages fill "
                   "in by themselves as you walk.",
            "roller": "In a drawer of the chart table: four bone dice, carved plus, minus and blank, worn smooth by "
                      "other hands.",
            "rules": "A primer for apprentices, \"On the Conduct of Explorers\", sits beside the atlas, every page "
                     "annotated in the margins.",
        },
        "ice-arrival": {
            "suggest": "The cold makes you careful. You start writing down what you notice, and what it might mean.",
            "handouts": "The Sanctuary's satchel has a pocket for keepsakes, and the first of them is already in "
                        "your hand.",
            "dni": "The observatory's star charts are numbered in D'ni, base twenty-five. A cribbed table of "
                   "numerals and a cavern calendar are tucked into the satchel.",
        },
        "ice-dome": {
            "deductions": "The key in the ice won't explain itself. Sit together, lay out what you know, and reason "
                          "your way to the truth.",
        },
        "fire-arrival": {
            "compels": "The Forge's heat finds the weak seams in everyone. What drives you can get you into trouble, "
                       "and trouble has its rewards.",
        },
    },
    "clockwork-orchard": {
        "arrival": {
            "map": "Old Pell hands you a hand-inked plan of the orchard, the paths drawn in green and the gear-houses "
                   "in brass. \"You'll want this. The rows move.\"",
            "roller": "Windfalls roll at your feet: four small brass gears, each stamped plus, minus or blank. The "
                      "orchard's children use them for games of chance. Pell says to keep them.",
            "rules": "The village keeps a little book of customs by the gate, \"How Things Are Done in Tamsenne\". "
                     "Mira has written \"read this\" on the cover.",
        },
        "investigate": {
            "suggest": "Three clues and a stuck season: you start writing down every idea as it comes.",
            "deductions": "The clues point three ways at once. To find out who stopped the orrery and why, you'll "
                          "have to reason it out together.",
            "handouts": "Pell gives you a pressed-flower book to keep what you find in. \"Everything here is "
                        "evidence of something.\"",
        },
        "mira": {
            "compels": "The fallow field asks hard things of everyone who stands in it. Your own nature can work "
                       "against you, and you're rewarded when it does.",
        },
        "council": {
            "dni": "The press-house keeps the orchard's records in D'ni: seasons counted in base twenty-five, dates "
                   "in the cavern's calendar. The clerk lends you her conversion tables.",
        },
    },
    "lantern-market": {
        "arrival": {
            "map": "Warden Rask unrolls a map of the lower city for you, every stall marked in red wax. \"It changes "
                   "every Lantern Night. Mark what you find.\"",
            "roller": "A dice-seller presses four lantern-glass dice into your palm, plus, minus and blank on their "
                      "faces. \"For luck. You'll need it tonight.\"",
            "rules": "The Warden's office gives every deputised helper a card of conduct. Yours is still warm from "
                     "the press.",
        },
        "suspects": {
            "suggest": "Three suspects and a market full of rumours. You start writing down leads before you forget "
                       "them.",
            "deductions": "Everyone is lying a little. Putting their stories together is a job for all of you at "
                          "once.",
        },
        "quill": {
            "compels": "A chase through the crowd brings out the worst in everyone. Your own nature can trip you up, "
                       "and it pays you when it does.",
        },
        "tea": {
            "handouts": "Eshra slides a bundle of receipts and sketches across the table. \"Keep these. You'll want "
                        "to look at them again.\"",
            "dni": "The tea-house's ledger is kept in D'ni numerals and cavern dates. Hollis shows you how to read "
                   "them.",
        },
    },
    "glass-desert": {
        "arrival": {
            "map": "The survey team left a copy of their map pinned under a stone at the obelisk's foot, the dunes "
                   "inked in ochre.",
            "roller": "Four dice of fused desert glass lie in the sand by the obelisk, plus, minus and blank. "
                      "Someone dropped them here on purpose.",
            "rules": "Teo Marsh's field manual is wedged in the obelisk's base, its pages full of the team's rules "
                     "for working in the deep desert.",
            "dni": "The obelisk is carved with D'ni numerals and a cavern date. Teo's manual has a table for both "
                   "in its back pages.",
        },
        "camp": {
            "suggest": "Elder Sahu tells you that the wind-readers write down everything they notice. You start "
                       "doing the same.",
            "compels": "The desert finds out who you are. What drives you can lead you astray out here, and the "
                       "desert rewards you when it does.",
        },
        "mirage": {
            "deductions": "The glass remembers, but it remembers in pieces. Only together can you work out what "
                          "really happened here.",
            "handouts": "You start keeping the rubbings and sketches of what the mirages showed you, so you can look "
                        "again.",
        },
    },
    "stormreach": {
        "arrival": {
            "map": "The landing stage has a station plan bolted to the rail under glass, scratched and rain-streaked "
                   "but readable.",
            "roller": "A tin of four iron dice is chained to the landing rail, plus, minus and blank on their faces. "
                      "The crew used them to decide who walked the catwalk first.",
            "rules": "Under the plan, a stencilled notice: \"STATION PROCEDURE. Read before crossing.\"",
        },
        "briefing": {
            "suggest": "Pim hands you a grease pencil. \"Write down every idea. In a storm you'll forget the good "
                       "ones.\"",
            "compels": "Fear, pride, stubbornness: the storm brings them all out, and you're rewarded when it does.",
            "deductions": "Pim has a theory and half the facts. Working out what's really wrong with the station "
                          "is a job for all of you.",
            "handouts": "Pim tears the crew's log pages out of the radio book and gives them to you. \"Keep these "
                        "dry.\"",
            "dni": "The capacitor gauges read in D'ni numerals. Pim's crib sheet of numbers and cavern dates is "
                   "taped to the radio.",
        },
    },
    "echoing-deep": {
        "arrival": {
            "map": "Wenna Coyle has a map of the caves her father drew twenty years ago. Most of it is blank. \"He "
                   "never finished it.\"",
            "roller": "In the entry pool's shallows lie four smooth crystal dice, plus, minus and blank. When you "
                      "pick them up, they hum.",
            "rules": "Clipped to Wenna's pack: an expedition card, \"Conduct Underground\", the corners soft with "
                     "age.",
        },
        "camp": {
            "suggest": "Senn's journal is full of notes to himself. You start keeping your own.",
            "handouts": "You start a folder for the drawings, journal pages and scraps you find in the camp.",
            "deductions": "The echoes come in the wrong order. Putting them right is a puzzle for all of you "
                          "together.",
            "dni": "Senn kept the expedition's days in the cavern's calendar and counted in D'ni. His tables are "
                   "pinned inside the tent.",
        },
        "lake": {
            "compels": "The Listener hears everything, including who you really are. Your own nature may work "
                       "against you here, and you're rewarded when it does.",
        },
    },
    "unfinished-age": {
        "house": {
            "map": "Archivist Ardo has started a plan of the house on the back of an envelope. He gives it to you "
                   "to finish.",
            "roller": "On Kerath's shelf, a box of four ivory dice, plus, minus and blank. A Writer's tool for "
                      "deciding small things.",
            "rules": "A Guild primer stands by the door, \"Conduct in the House of a Writer\". Ardo has underlined "
                     "most of it.",
            "dni": "Kerath dated everything. Ardo lends you his conversion tables for D'ni numbers and the cavern "
                   "calendar.",
        },
        "ink": {
            "suggest": "Kerath's notes to himself are everywhere. You start keeping your own.",
            "handouts": "You start a folder for the drafts and pages you find, before any more of them fade.",
            "deductions": "The drafts contradict each other. Working out what Kerath meant is a job for all of you.",
        },
        "village": {
            "compels": "In an Age made of words, who you are matters more than usual. Your nature can work against "
                       "you here, and it's rewarded when it does.",
        },
    },
}


def block(unlocks: dict) -> list[str]:
    out = ["        unlock:"]
    for k, text in unlocks.items():
        out.append(f"          {k}: >")
        out += ["            " + ln for ln in textwrap.wrap(text, 106)]
    return out


def write(slug: str, scenes: dict) -> None:
    path = ROOT / slug / "campaign.yaml"
    lines = path.read_text(encoding="utf-8").split("\n")
    out, in_chapters, i = [], False, 0
    while i < len(lines):
        ln = lines[i]
        if ln.startswith("chapters:"):
            in_chapters = True
        m = re.match(r"^      - id: (\S+)", ln) if in_chapters else None
        out.append(ln)
        i += 1
        if m:
            # copy this scene's own lines, dropping any old unlock block, then add the new one after `title:`
            sid = m.group(1)
            while i < len(lines) and not re.match(r"^      - |^  - |^\S", lines[i]):
                if lines[i].startswith("        unlock:"):
                    i += 1
                    while i < len(lines) and lines[i].startswith("          "):
                        i += 1
                    continue
                out.append(lines[i])
                if lines[i].startswith("        title:") and sid in scenes:
                    out += block(scenes[sid])
                i += 1
    path.write_text("\n".join(out), encoding="utf-8")


if __name__ == "__main__":
    tools = {"map", "roller", "suggest", "handouts", "compels", "deductions", "dni", "rules"}
    for slug, scenes in UNLOCKS.items():
        found = [k for s in scenes.values() for k in s]
        assert sorted(found) == sorted(tools), (slug, sorted(tools - set(found)), found)
        write(slug, scenes)
        print("wrote", slug)
