# Painted maps: prompts for an image generator

Each map has a **base image** in [`prompts/`](prompts/): the drawn map with its words, numbers and frame removed.
Upload the base image to ChatGPT, paste the **shared style** from
[`concordance/source/PROMPTS.md`](../../concordance/source/PROMPTS.md#shared-style-paste-first-every-time), then the
map's prompt below, and ask for a landscape image. If you're on a limited plan, put every fix into **one** edit
request. (Regenerate the bases with `python3 campaigns/tools/base_images.py lantern-market`.)

Then put the picture in `maps/`, point the map's `file:` at it, and trace the areas with **✎ Trace** on the GM Screen.

## 1. The Lantern Market — `market-base.jpg`

> A vast underground cavern lit by thousands of paper and glass lanterns in amber, rose and teal, reflected in a still black lake. Carved stone steps lead down to a crowded market row of stalls with awnings, a tea-house with round windows, a glowing kiln workshop, a narrow alley of shuttered shops, a guild hall with brass doors, and a small lakeside shrine. Stone walkways and rope bridges between them. Open doorways glow warmly. No text, letters or numbers anywhere.
