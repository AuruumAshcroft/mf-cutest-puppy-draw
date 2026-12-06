# Strategy — Draw the Cutest Puppy

## Goal
Win the pairwise cuteness vote of the z-ai/glm-5.3-flash judge, whose
criteria in order are: (1) a cute puppy drawn entirely with code,
(2) cuteness at first glance / aww factor, (3) craft — composition,
colour, detail, (4) originality, (5) fit to the theme.

## Approach
- **One unmistakable puppy, front and centre.** A golden puppy sitting
  and facing the viewer fills most of the 1024x1024 frame, so criterion 1
  is settled in the first glance: floppy brown ears drooping beside the
  head, one brown eye patch, huge dark eyes with bright highlights, a big
  dark nose, a little pink tongue sticking out, and oversized front paws
  ("paws that haven't grown into them yet").
- **Warmth and charm props, in service of the puppy.** A red polka-dot
  bandana at the neck, a small pink butterfly by one ear, green grass with
  tiny flowers at the bottom, soft blue sky with sun and clouds above.
  Nothing competes with the puppy for attention.
- **Craft.** Flat vector-style illustration with clean shapes, a limited
  warm palette (gold, cream, brown, red, sky blue), soft background
  gradients, anti-aliased edges, and a balanced centred composition.

## Technique
- `main.py` (Python 3.13, standard library only) draws everything
  procedurally: a small signed-distance rasterizer (circles, ellipses,
  triangles, thick segments) with 1 px anti-aliasing, plus a hand-rolled
  PNG encoder (`zlib` + `struct`). No assets, no network, no third-party
  packages, so the program runs identically in the grading sandbox.
- Deterministic: the same input always produces the same PNG.
- Verified locally: output is 1024x1024, ~65 KB (gate: at most 1 MiB),
  renders in ~4 seconds (budget: 60 s). The rendered image was inspected
  visually: ears, eye patch, eyes, nose, tongue, bandana, paws and
  butterfly all read clearly as a cute puppy.
