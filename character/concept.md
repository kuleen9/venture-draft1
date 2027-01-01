# Nodi

An axolotl who explains tech and AI. Its six gills end in large dots, like nodes
in a network.

## Personality

Curious, with a dry sense of humour. Nodi wants to know how the thing actually
works, and is politely unimpressed until it does. The humour is understatement:
one raised eyebrow, not slapstick.

Example of the voice: "This model has read most of the internet. It still cannot
count the letters in a word. Let's find out why."

Nodi explains topics. It does not give advice, coach or recommend purchases.

## Design rules

- Canvas: 1920x1080 for every part, so the SVGs stack with no offsets.
- Head group transform: `rotate(-4 960 660)`. Eye and mouth files use it too.
- Before the tilt: eyes centred at (830, 405) and (1090, 405), mouth near
  (960, 555).
- Gill nodes: radius 70, large enough to read in a 168 px wide thumbnail.
- Eyes are fully open by default. Half-closed lids go only with the sceptical brows.

## Layers

Stacked in this order. `pipeline/art.py` does the stacking.

| File | Contents |
|---|---|
| `base.svg` | Body, head, gills, arms and an empty hand |
| `brows_neutral`, `brows_sceptical`, `brows_surprised` | One at a time |
| `eyes_open`, `eyes_closed` | One at a time |
| `eyes_wide.svg` | Replaces the open eyes when surprised |
| `eyelids.svg` | Half-closed lids: sceptical only, never with closed eyes |
| `mouth_A` to `mouth_H`, `mouth_X` | Rhubarb shapes, one at a time |
| `magnifier.svg` | Glass plus the fist gripping it; optional |

## Colours

| Part | Colour |
|---|---|
| Outline | `#26213a` |
| Head | `#ffb3c8` |
| Body | `#ff9fba` |
| Belly | `#ffd0dc` |
| Gill stalks | `#e8568a` |
| Gill nodes | `#ffd166` |
