# Painted maps: prompts for an image generator

Each map has a **base image** in [`prompts/`](prompts/): the drawn map with its words, numbers and frame removed.
Upload the base image to ChatGPT, paste the **shared style** from
[`concordance/source/PROMPTS.md`](../../concordance/source/PROMPTS.md#shared-style-paste-first-every-time), then the
map's prompt below, and ask for a landscape image. If you're on a limited plan, put every fix into **one** edit
request. (Regenerate the bases with `python3 campaigns/tools/base_images.py echoing-deep`.)

Then put the picture in `maps/`, point the map's `file:` at it, and trace the areas with **✎ Trace** on the GM Screen.

## 1. The Singing Caves — `caves-base.jpg`

> A deep cave Age lit only by glowing crystals in violet, teal and pale blue. A still entry pool, a long gallery of tall leaning crystals, an abandoned expedition camp of grey tents and a cold stove, a garden of pale warm egg-shaped domes on the cave floor, a hall of great crystal pillars arranged like the pipes of an organ with a brass keyboard, a wide black underground lake, and a white chamber behind a crystal arch. Stone ledges and a rope bridge connect them. No text, letters or numbers anywhere.
