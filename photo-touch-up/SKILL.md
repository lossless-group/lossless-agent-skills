---
name: photo-touch-up
description: Crop and subtly retouch a personal photo locally, without generative AI, so people still look like themselves. Use when the user shares a photo (HEIC, JPEG, PNG) and asks to crop it, center the people, cut out background clutter, prepare it for a holiday card or print, reduce a double chin, loose skin, a fold, wrinkle or shine, "touch up", "retouch" or "photoshop" someone, or make a small liquify-style change. Covers print-ratio cropping, warping, softening, shading, before/after checks, and when a generative tool is needed instead. Not for screenshots headed to a CDN (use prep-images-for-embed).
---

# Photo Touch-Up

> **Keep the face theirs.** Move and shade the pixels already in the photo.
> Don't have a generative model redraw a person unless the user agrees to it.

`scripts/touchup.py` does the work with OpenCV and Pillow. It runs locally
through `uv`, drops metadata such as GPS, keeps the color profile, and
refuses to overwrite any file. Images the agent views still go to the model.

```bash
T=~/.claude/skills/photo-touch-up/scripts/touchup.py
uv run $T preview IN.HEIC preview.jpg
uv run $T crop IN.HEIC crop.png --box X Y W H
uv run $T zoom crop.png zoom.jpg --box X Y W H
uv run $T retouch crop.png out.jpg --recipe recipe.json
uv run $T compare crop.png out.jpg compare.jpg --box X Y W H
```

## Steps

1. **Preview and look.** The command prints the factor that converts preview
   coordinates to full-size pixels. Work in a scratch folder.
2. **Crop.** Center the box on the people as a group. Find the limits of the
   background to keep (a wall, a fireplace) at its *narrowest* point, and
   try a plain crop before any background removal. Use the print ratio:
   5:7 for cards, 4:5 for 8x10, 2:3 for 4x6. Keep headroom, feet and pets.
   Aim for 300 pixels per printed inch (1500x2100 for 5x7).
3. **View the crop.** Check the edges for clutter and half-cut objects. Keep
   the working crop as PNG, and crop it to a JPEG deliverable as well.
4. **Zoom on the area.** It prints `box` and `scale` for the recipe. Say
   what actually draws the eye: a fold, the outline, or a bright patch.
   Shine is often more of the problem than shape.
5. **Write a recipe and run it** (below).
6. **Compare and look again.** Check for bent lines in the background,
   plastic skin, smudges, and any change to eyes, mouth or glasses. Adjust
   and rerun under a new output name.
7. **Deliver** the crop and the retouched crop next to the original, with
   `_crop` and `_crop_retouched` suffixes. Say what is still visible. Offer
   more strength instead of starting strong.

## Recipe

All positions and lengths are in **zoom pixels**, exactly as seen in the zoom
image. If the viewer reports that it rescaled the image, convert first.

```json
{
  "box": [760, 580, 520, 620],
  "scale": 2.0,
  "ops": [
    {"op": "push", "x": 738, "y": 1040, "r": 85, "dx": -24, "dy": -8},
    {"op": "push", "x": 600, "y": 1065, "r": 120, "dx": 0, "dy": -16},
    {"op": "push", "x": 420, "y": 990, "r": 90, "dx": 10, "dy": -10},
    {"op": "soften", "x": 620, "y": 1092, "rx": 90, "ry": 32, "angle": -8, "blur": 18, "amount": 0.75, "feather": 14},
    {"op": "soften", "x": 445, "y": 960, "rx": 28, "ry": 62, "angle": -12, "blur": 14, "amount": 0.5, "feather": 12},
    {"op": "shade", "x": 635, "y": 1082, "rx": 88, "ry": 34, "angle": -8, "amount": 0.75, "tone": [0.72, 0.63, 0.58], "threshold": 70, "feather": 18}
  ]
}
```

| Op | Does | Starting point |
|---|---|---|
| `push` | Liquify. Moves the center by `dx`,`dy`, fading to nothing at radius `r` | shift 10-30% of `r`; above 40% it tears |
| `soften` | Blurs a feathered oval, then restores fine grain | `amount` 0.4-0.75 |
| `shade` | Multiplies bright pixels in an oval by an RGB `tone` | red highest, blue lowest, so skin reads as warm shadow |

This recipe is a proven chin and jawline example: push the jaw edge in, the
under-chin line and jowl up, soften the folds, then shade the shine. Copy the
proportions, not the coordinates. Keep every `push` circle inside `box`, or
the edge of the box will show a seam.

## When to use something else

- **Removing an object, replacing a background, opening closed eyes:** these
  need new pixels. Ideogram's inpainting can do it, but it uploads the photo.
  Tell the user, and keep faces outside the mask.
- **Exposure and color:** ImageMagick or Pillow, also local.

## Care

Do what was asked to the person's appearance and nothing more; don't
volunteer other "flaws". Keep people's photos out of repos and off CDNs, and
never use one as an example in this skill.
