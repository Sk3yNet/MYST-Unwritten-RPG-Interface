# Painted maps: prompts for an image generator

Each map has a **base image** in [`prompts/`](prompts/): the drawn map with its words, numbers and frame removed.
Upload the base image to ChatGPT, paste the **shared style** from
[`concordance/source/PROMPTS.md`](../../concordance/source/PROMPTS.md#shared-style-paste-first-every-time), then the
map's prompt below, and ask for a landscape image. If you're on a limited plan, put every fix into **one** edit
request. (Regenerate the bases with `python3 campaigns/tools/base_images.py glass-desert`.)

Then put the picture in `maps/`, point the map's `file:` at it, and trace the areas with **✎ Trace** on the GM Screen.

## 1. The Dunes — `dunes-base.jpg`

> A sun-bleached desert of pale ochre dunes under a white sky, where patches of sand have melted into glittering green glass. A tall weathered obelisk, a camp of canvas tents and pack animals, a wide field of glass, a small palm oasis with clear blue water, a ring of tilted brass lens mirrors on stone plinths, and a dark stone stairway descending into the sand. Faint caravan trails link them. No text, letters or numbers anywhere.

## 2. The Buried Observatory — `observatory-base.jpg`

> A cutaway of a buried D'ni observatory beneath the sand, lit by shafts of sunlight through lenses in the ceiling. A tall shaft with a spiral stair, a gallery of star charts, a records room of shelves and scroll cases, a round focus chamber where light converges on a crystal, simple living quarters, and a small room holding a Linking Book on a pedestal. Stone corridors and open doorways between every room. No text, letters or numbers anywhere.
