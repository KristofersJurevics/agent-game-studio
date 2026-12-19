---
name: make-scene-art
description: How to generate candidate art for the designer with the antigravity CLI (agy) - single images, storyboard sheets with consistent characters, and short animatics (GIF and MP4) cut from them. Use whenever an asset brief asks for concept art, style prototypes, mock-up scenes, keyframes or an animated preview. Covers the prompt file, the generate command, checking the result, building the animatic, logging sources and filing the candidates as a question.
---

# Make scene art for the designer to choose from

You make candidates. The designer picks. Never invent a style: the brief or
the direction in the game's `design/` folder names it. If neither does, stop
and file a question.

Tools, in the kit's art scripts folder. Its path is in your `AGENTS.md`;
`ART` stands for it below:

    py -3 "ART\gen_image.py" --prompt-file <prompt.txt> --out <folder>\<name>.png
    py -3 "ART\make_animatic.py" --out <folder>\<name> --sheet <board.png> --grid 2x2

Both print one JSON object. Work in your assets folder (named in your
`AGENTS.md`), one subfolder per brief, one subfolder per candidate inside it.

## Rules that are not negotiable

- **Images come through `gen_image.py`, two ways.** Plain, it uses `agy`:
  free, but about 10 images in any 4 hours and no reference images. With
  `--api` it uses the paid Gemini API key: about 20 seconds an image, no
  practical limit, and it can work from reference images (`--ref`). The
  `gemini` command is never the image tool.
- **Paid images are counted.** Use `--api` when you need a reference image or
  the free quota is spent. The script logs every paid image and refuses past
  25 in 24 hours: then stop, tell the designer how many more you need and
  why, and wait for a yes before using `--designer-approved`. Report the paid
  count (`paid_images_last_24h` in the script's answer) when you finish.
- **One generation at a time, in the foreground.** Each takes 1 to 3 minutes.
  Use a tool timeout of at least 10 minutes and wait for the JSON.
- **On a 429 or a quota message, stop.** Do not wait and retry. Report it.
- **Plan the batch before the first image.** One try per candidate first, so
  the designer has every candidate to compare, and only then second tries for
  the worst. The free quota is shared with everything else on this machine
  that uses `agy`.
- **Never copy a named game's characters, logos or designs.** "In the style
  of" means technique only: line weight, shading, palette, proportions.
  Describe those in your own words in the prompt; do not put the other
  game's title in the prompt.
- **Never hand-edit pixels.** If a result is wrong, change the prompt and
  generate again. At most 3 tries per candidate, then show what you have and
  say what is wrong with it.

## 1. Write the prompt file

One plain-text file per image, saved beside the output as `<name>.prompt.txt`.
It is passed to the image model word for word. Order that works:

1. **What it is and the style**, in one or two sentences: medium, line,
   shading, palette, mood.
2. **Camera and scale**: for an in-game view say "seen from directly above"
   or "high three-quarter top-down view, small figures, gameplay scale".
3. **The cast, by fixed look**: give each character two or three features
   that never change (colour, shape, weapon). Repeat them the same way in
   every prompt of the same candidate.
4. **What happens**, panel by panel if it is a sheet.
5. **What must not appear.** For a game screenshot: "no watermark, no
   caption, no border, no text other than the HUD words listed". For an
   illustration or storyboard: "no text, no labels, no numbers, no UI".

## 2. What kind of picture: a game screenshot unless told otherwise

When the brief asks what the **game** could look like (style prototypes, a
look for a scene, "how would this read in play"), make a **mock-up
screenshot of the game being played**: one full 16:9 image of one moment.
Not an illustration of the scene, not a comic panel, not key art. The test:
would a player believe it was captured from a running game?

What makes it read as a screenshot, so put all of it in the prompt:

- **Say it first:** "A gameplay screenshot of a 2D top-down <genre> video
  game, captured in play." Name the genre from the pitch.
- **The game's camera and scale.** Look at a real capture of the game first
  (the newest images under `tasks\completed\*\media\` in the repo) and match
  how small the characters are on screen and how much ground shows. In a
  survivors-style game the characters are small, a few percent of the screen
  height, and the camera is far back.
- **Game crowds.** As many enemies as the game really shows at that moment,
  many of them repeats of the same few sprites, the way a game draws them.
- **Sprites, not a painting.** Each character is a separate game sprite with
  a small drop shadow, standing on tiled or repeating ground.
- **The game's HUD and overlays**, taken from the real capture and the design
  documents, never invented: health bars over units, the on-screen bars,
  counters and timer, warning circles, the banner if one shows at that
  moment. Keep words on screen few and short, and write each one out in the
  prompt in quotes; image models spell short quoted text better than long.
- **One moment.** Pick the instant that shows the most (an impact, a dodge)
  and describe where everyone is in it.

One screenshot per candidate also avoids the cast drifting between panels,
and uses one image where a storyboard often needs three tries.

### The reliable way: repaint a real capture

The best results come from handing the model a real capture of the game and
asking for it repainted. The capture fixes the camera, the scale, where
everyone stands and the HUD, so the only thing left to vary is the style:

    py -3 "...\gen_image.py" --api --ref <capture.png> --prompt-file <prompt.txt> --out <folder>\<name>.png

Pick the capture that shows the moment (the newest under
`tasks\completed\*\media\`; ask the Producer for one if none fits). Then
write the prompt as instructions about that image:

    Repaint the attached image as a finished gameplay screenshot of a 2D
    top-down <genre> video game, captured in play. Keep the attached image's
    camera distance, layout and scale exactly: the characters stay as small on
    screen as the <placeholder shapes> are, in the same positions, with the
    same amount of ground showing. Replace <each placeholder> with <a tiny
    sprite, by fixed look>, each with <the bars the capture shows>. <What the
    moment adds: the boss landing, dust, the swarm at the edges, how many.>
    Art style: <the candidate's style>. Keep the HUD: the words "<exact HUD
    text>" <where>. No watermark, no caption, no border, no other text.

Use the **same capture and the same prompt for every candidate, changing only
the "Art style" sentence.** That makes the candidates a like-for-like
comparison of style, which is what the designer is choosing.

The default paid model is `gemini-3.1-flash-image`. For a final or a style
that needs finer rendering, add `--model gemini-3-pro-image`; it costs more
per image, so use it for second tries, not first ones.

## 2b. Only when asked for motion: one storyboard sheet, not separate images

Image models do not keep characters the same between two separate images.
Within one image they do. So for a scene, ask for one sheet of panels:

    A storyboard sheet for <what, style>. STRICT 2-column x 2-row grid of four
    equal-size panels, each panel a 16:9 view of the same <place> from the same
    camera at the same scale, thin white gutters between panels, no text, no
    labels, no numbers. The same <cast, with fixed looks> appear in every panel
    with identical designs.
    Panel 1 (top left): ...
    Panel 2 (top right): ...
    Panel 3 (bottom left): ...
    Panel 4 (bottom right): ...

Four panels in a 2x2 grid is the reliable size (a 3x2 grid of six works less
often; check it harder). Each panel is one beat that reads on its own.

## 3. Generate, then look

Run `gen_image.py`, then open the PNG with your image-reading tool and check
it against the prompt before doing anything else:

- for a screenshot: it reads as a captured game, at the game's scale, with
  the HUD; if it reads as an illustration, the prompt needs fixing;
- for a sheet: the grid is the grid you asked for, with equal panels, and
  the beats happen in the right order;
- the cast is the same throughout, everyone asked for is there, and nobody
  is there twice;
- the style is the one asked for;
- no text, watermark or UI crept in.

If a check fails, tighten the prompt at the point that failed and generate
again. Keep the failed image as `<name>_try1.png` and note why in `SOURCES.md`.

## 4. Cut the animatic

    py -3 "...\make_animatic.py" --out <folder>\<name> --sheet <board.png> --grid 2x2

This cuts the panels and writes `<name>.mp4` and `<name>.gif`: each panel
holds, cross-fades to the next, with a slow push-in. Defaults give about 6.5
seconds for four panels; `--hold 2.0` makes it about 8.5. Use `--no-zoom` for
pixel art, where the push-in blurs the pixels. Separate images work too: give
them as arguments in order, without `--sheet`.

Say plainly in your question that this is an animatic: it shows the style and
the beats, not how the game will animate.

## 5. Log how each was made

`SOURCES.md` in the brief's folder, one entry per candidate: the tool (`agy`,
with its version from `agy --version`), the date, the prompt file's name, how
many tries it took, and "generated, no third-party assets". This becomes the
`assets/CREDITS.md` entry if the designer picks it.

## 6. File the candidates as one question

Follow the skill `write-questions`. One question per decision; for "which of
these styles", one question whose options are the candidates, with the media
attached in the same order as the options and each option's label saying
which file it is. Attach the `.mp4` files (they loop on the designer's page
and are small); keep the `.gif` files in the assets folder and say where they
are. Media paths may be full paths into your assets folder. Leave
`recommended` as `null` for a pure taste call, and say in each option's
`detail` what the style would cost or risk later (for example how easy it is
to turn into real game sprites).
