# Ars in Arca — v2 design system

Applies to `site-v2/` (built by `tools/build2.py` from `src2/`). The v1 site (`docs/`, faithful copy of the old WordPress site) has its own look and is not governed by this file.

## Thesis

The group is a city of boxes. *Arca* is a chest; every member is a box; every exhibition is a dérive, a route drawn between the boxes of the people who made it. The home page **is** that city (WebGL), not a picture of it.

## Two materials

| Material | Where | Ground | Text | Accent |
|---|---|---|---|---|
| **Night city** | home stage, archive view, footer | `#120b10` (plum-black, tinted from the group magenta) | chalk `#efe4d6`, secondary `#bfb2a6` | thread fuchsia `#ff2e93` |
| **Cardboard** | every content page (artists, events, group), manifesto band | kraft `#d6b88d` (raised `#e6d1ae`, shadow `#c9a877`) | ink `#1d1216`, secondary `#4a3530` | deep magenta `#9c0d57` (continuity with the old `#c61274`) |

One saturated field: the **next-station band** (`#9c0d57`, white text) for the upcoming Platforms proposal.

## Type

- **Commissioner** (variable; `FLAR` 100 / `VOLM` 60 on headings, 0 on body) — all UI and headings, Greek + Latin.
- **Piazzolla italic** — the one expressive accent: the *in* of *Ars in Arca*, quotes, the second clause of manifesto lines, initials tiles.
- **JetBrains Mono** — only for data: years, counts, hints.
- Headings weight 800, tracking -0.03em, line-height 0.85–1. Body 17–18px, measure ≤68ch.

## Components

- **Box (3D)**: chalk edge lines over a dark body; the lid's top face carries the member's first work (or an initials texture). Hover lifts the lid; select opens it and raises the work as a card; panel on kraft.
- **Thread (3D)**: tube with marching dashes (shader), drawn in on change, one white walker with fuchsia halo. Route order = nearest-neighbour walk (a dérive, not a sort).
- **Route chips**: pill buttons, `aria-pressed`; drafts in Piazzolla italic.
- **Views**: Πόλη (city) / Χρόνος (members by first year on a rail with year stations) / Αρχείο (accessible HTML lists; also the no-WebGL fallback).
- **Initials tile**: Piazzolla italic magenta on raised kraft with ink inset border — the intentional state for members without a photo.
- **Works**: CSS columns (masonry), captions under, lightbox `<dialog>` with keyboard and swipe.
- **Chip**: 1px ink pill for group name (*Art in a Box* ≤2026 / *Ars in Arca* ≥2027, from `data/group.yaml`).

## Motion

One authored moment per surface: the thread drawing itself and the walker on the home stage; lids opening on demand. Exponential ease-out (`cubic-bezier(.16,1,.3,1)`). `prefers-reduced-motion`: no auto-rotate, static thread, no tweens.

## Rules

- No eyebrow labels above headings; status goes in a chip after the heading.
- Mono only for numbers/data.
- Never invent claims; group texts are the group's words.
