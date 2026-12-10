# Painted maps: prompts for an image generator

Each map has a **base image** in [`prompts/`](prompts/): the drawn map with its words, numbers and frame removed.
Upload the base image to ChatGPT, paste the **shared style** from
[`concordance/source/PROMPTS.md`](../../concordance/source/PROMPTS.md#shared-style-paste-first-every-time), then the
map's prompt below, and ask for a landscape image. If you're on a limited plan, put every fix into **one** edit
request. (Regenerate the bases with `python3 campaigns/tools/base_images.py clockwork-orchard`.)

Then put the picture in `maps/`, point the map's `file:` at it, and trace the areas with **✎ Trace** on the GM Screen.

## 1. The Clockwork Orchard — `orchard-base.jpg`

> A sunlit orchard Age in late-summer gold and green, seen from above. Rows of fruit trees whose trunks are partly brass, with small gears turning in the bark. A thatched village, a round bee-house of woven brass, a great stone sundial on a lawn, a gear-house workshop with its doors open, a slim orrery tower with brass rings at its top, and a fallow field of cut stumps at the edge. Gravel paths and wooden walkways join them. Every building has visible doorways and open gates. No text, letters or numbers anywhere.
