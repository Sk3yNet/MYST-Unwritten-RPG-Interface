# Painted maps: prompts for an image generator

Each map has a **base image** in [`prompts/`](prompts/): the drawn map with its words, numbers and frame removed.
Upload the base image to ChatGPT, paste the **shared style** from
[`concordance/source/PROMPTS.md`](../../concordance/source/PROMPTS.md#shared-style-paste-first-every-time), then the
map's prompt below, and ask for a landscape image. If you're on a limited plan, put every fix into **one** edit
request. (Regenerate the bases with `python3 campaigns/tools/base_images.py stormreach`.)

Then put the picture in `maps/`, point the map's `file:` at it, and trace the areas with **✎ Trace** on the GM Screen.

## 1. The Reach — `reach-base.jpg`

> An iron lightning station built on sea stacks in an endless night storm: black waves breaking white, rain driving sideways, bolts of lightning. An iron landing platform with a lamp, a long narrow catwalk with lightning rods, a squat cabin with one glowing window, a long hall of tall glass jars glowing blue, a round platform bristling with copper rods, a tall beacon tower with a lamp cage, and a flooded stairwell cellar. Iron bridges and rope walkways sway between the stacks. No text, letters or numbers anywhere.
