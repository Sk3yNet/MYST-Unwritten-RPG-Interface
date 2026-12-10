# Painted maps: prompts for an image generator

Each map has a **base image** in [`prompts/`](prompts/): the drawn map with its words, numbers and frame removed.
Upload the base image to ChatGPT, paste the **shared style** from
[`concordance/source/PROMPTS.md`](../../concordance/source/PROMPTS.md#shared-style-paste-first-every-time), then the
map's prompt below, and ask for a landscape image. If you're on a limited plan, put every fix into **one** edit
request. (Regenerate the bases with `python3 campaigns/tools/base_images.py unfinished-age`.)

Then put the picture in `maps/`, point the map's `file:` at it, and trace the areas with **✎ Trace** on the GM Screen.

## 1. Kerath's Study — `study-base.jpg`

> A cutaway of a narrow, dusty D'ni Writer's house in warm candlelight, untouched for three hundred years. An entrance hall with a broken wax seal on the door, a small writing room with a pushed-back chair and a pen on the blotter, a cellar of stone ink vats, a library of shelves stacked with bundled loose pages, and a reading desk with a grey leather Book lying open. Stairs and open doorways connect every room. No text, letters or numbers anywhere.

## 2. Kerath's Draft — `draft-base.jpg`

> An unfinished Age drawn on paper: an ink-and-watercolour valley under a sky the colour of old paper, where things fade to blank white at their edges like an unfinished sketch. Stone arrival steps, half a village (two complete houses, a third that is only a door), a fine stone bridge that stops halfway over nothing, a margin where the land ends in a white page edge with faint crossed-out drawings, a tower that is half stone and half glass, and a blank white platform at the top of the valley. Ink-line paths join them. No text, letters or numbers anywhere.
