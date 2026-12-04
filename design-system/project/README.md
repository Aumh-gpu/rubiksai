# Rubiks Liquid Glass

Apple's Liquid Glass, rebuilt for the web and tuned until it stopped looking like
glassmorphism. This is the material from the Rubiks app: a top bar and a chat bar you
read straight through, where text passing under the edge bends and throws a thin
rainbow, and everything else stays honestly solid.

It is deliberately small. Four layers, about 60 lines of CSS, and one script.

---

## The one rule that decides everything

**Glass on chrome. Never on content.**

The functional layer — bars, sheets, menus, the composer — floats above the content
and may be glass. The content layer — cards, messages, panels full of text — is
opaque, with real shadows.

Apple states it plainly: *"Don't use Liquid Glass in the content layer… including it
in the content layer can result in unnecessary complexity and a confusing visual
hierarchy."*

Frosting everything is the single most common way "Apple-style" work goes wrong, and
it is what the first version of this system got wrong. The activity panel was glass,
chat text showed through its labels, and it read as broken rather than premium. Now
only two elements are glass: the top bar and the chat bar. That restraint is most of
why the rest looks expensive.

---

## Why it reads as glass: four layers

Blur alone is not glass. Blur is frosted plastic. Four things stack to make it read
as a lens, and dropping any one of them is visible.

### 1. The tint — almost nothing

`glass` is `rgba(255,255,255,0.07)` in dark, `0.14` in light. That is nearly invisible
on purpose. Clear glass is not a milky panel; it is a pane you look through. If you
find yourself raising this number to make the glass "show up", the rim and the sheen
are what actually need fixing.

Paired with `backdrop-filter: saturate(180%) contrast(104%) blur(0px)` — note the
**zero blur**. Saturation and a touch of contrast are what a real pane does to the
light through it. Blur is what frosted glass does, and we are not making frosted glass.

### 2. The sheen — bent light across the face

A top-down white gradient, peaking at `sheen` (0.18 dark / 0.34 light) and gone by 62%.

This is the detail that separates Liquid Glass from 2020-era glassmorphism. Without
it the surface reads as plain transparency: a hole, not an object. It sits on
`::after` at `z-index: -1` with `isolation: isolate` on the parent, so it floats above
the fill and under the labels.

### 3. The rim — an uneven bevel, not a border

A 1px gradient ring at 135°: bright at `rim-1` (upper-left), dipping to `rim-2` at 45%,
rising again to `rim-3` (lower-right).

**The dip is the whole trick.** A uniform 1px white border reads as a sticker. An
uneven one reads as a thick bevel catching light from one side. Drawn on `::before`
with a mask so only the 1px ring paints:

```css
mask: linear-gradient(#000 0 0) content-box exclude, linear-gradient(#000 0 0);
```

### 4. Refraction — the part blur cannot fake

Real glass bends what is behind it. At the edge of a lens, letters stretch, compress
and split into colour. This is the thing people notice is missing without being able
to name it.

It is done with an SVG displacement map used as a `backdrop-filter`:

- A canvas the size of the element is painted as a displacement map: neutral grey
  (128,128) in the middle, and inside a rim band every pixel is told to sample from
  further inward. That inward pull is the bend.
- The pull follows the element's real `border-radius`, so capsules bend along their
  capsule ends and rectangles along their corners.
- The map goes into `<feDisplacementMap>`, and the element gets
  `backdrop-filter: url(#filter) blur(0px) saturate(170%)`.
- Red, green and blue are displaced by slightly different amounts and recombined.
  That difference is the rainbow at the edge — real chromatic dispersion, the same
  reason a prism splits light.

The settings this system ships, on both bars:

| Attribute | Value | What it does |
|---|---|---|
| `data-refract` | `1.5` | Strength. How far the rim pulls content inward. Max 2. |
| `data-refract-bezel` | `18` | Width of the bending band in px. Capped at ~32% of the short side so the middle stays undistorted. |
| `data-refract-blur` | `0` | Blur applied after bending. Zero keeps letters sharp as they curve — this is what makes it clear glass rather than frosted. |
| `data-refract-dispersion` | `0.11` | Colour fringing. Default is 0.04; this is deliberately high so the scattering is visible on a phone. |

**It only bends live content on Chromium** (Chrome, Edge, Android). Safari and Firefox
cannot run `url()` filters inside `backdrop-filter`, so they fall back to the other
three layers — which still look finished, just without the bend.

---

## Drop it into another project

Framework-agnostic. Add the class `glass` to a bar, a menu, a floating panel — never
to a content card.

```css
:root {
  --glass: rgba(255,255,255,.14);
  --glass-refracting: rgba(255,255,255,.10);
  --glass-hairline: rgba(20,22,28,.07);
  --glass-opaque: rgba(252,252,254,.96);
  --rim-1: rgba(255,255,255,.90);
  --rim-2: rgba(255,255,255,.16);
  --rim-3: rgba(255,255,255,.55);
  --sheen: .34;
  --elevation-glass: 0 1px 3px rgba(20,22,28,.06), 0 8px 26px rgba(20,22,28,.10);
  --edge-glass: inset 0 .5px 0 rgba(255,255,255,.85), inset 0 0 0 .5px rgba(255,255,255,.35);
}
@media (prefers-color-scheme: dark) {
  :root {
    --glass: rgba(255,255,255,.07);
    --glass-refracting: rgba(255,255,255,.05);
    --glass-hairline: rgba(255,255,255,.075);
    --glass-opaque: rgba(32,32,36,.96);
    --rim-1: rgba(255,255,255,.42);
    --rim-2: rgba(255,255,255,.06);
    --rim-3: rgba(255,255,255,.20);
    --sheen: .18;
    --elevation-glass: 0 1px 3px rgba(0,0,0,.4), 0 10px 34px rgba(0,0,0,.55);
    --edge-glass: inset 0 .5px 0 rgba(255,255,255,.22), inset 0 0 0 .5px rgba(255,255,255,.08);
  }
}

.glass {
  position: relative;
  isolation: isolate;
  background-color: var(--glass);
  -webkit-backdrop-filter: saturate(180%) contrast(104%) blur(0px);
  backdrop-filter: saturate(180%) contrast(104%) blur(0px);
  border: 1px solid var(--glass-hairline);
  box-shadow: var(--edge-glass), var(--elevation-glass);
}

/* the sheen */
.glass::after {
  content: ""; position: absolute; inset: 0; z-index: -1;
  border-radius: inherit; pointer-events: none;
  background: linear-gradient(180deg,
    rgba(255,255,255,var(--sheen)) 0%,
    rgba(255,255,255,calc(var(--sheen) * .2)) 34%,
    transparent 62%);
}

/* the rim */
.glass::before {
  content: ""; position: absolute; inset: -1px; z-index: 1;
  border-radius: inherit; padding: 1px; pointer-events: none;
  background: linear-gradient(135deg, var(--rim-1) 0%, var(--rim-2) 45%, var(--rim-3) 100%);
  -webkit-mask: linear-gradient(#000 0 0) content-box, linear-gradient(#000 0 0);
  -webkit-mask-composite: xor;
  mask: linear-gradient(#000 0 0) content-box exclude, linear-gradient(#000 0 0);
}

/* the refraction script lowers the tint while it bends */
.glass.is-refracting { background-color: var(--glass-refracting) !important; }

/* two different problems, two separate fallbacks */
@supports not ((backdrop-filter: blur(1px)) or (-webkit-backdrop-filter: blur(1px))) {
  .glass { background-color: var(--glass-opaque); }
}
@media (prefers-reduced-transparency: reduce) {
  .glass { background-color: var(--glass-opaque); backdrop-filter: none; -webkit-backdrop-filter: none; }
  .glass::after { display: none; }
}
```

Then mark the element and load the script:

```html
<header class="glass glass-clear"
        data-refract="1.5" data-refract-bezel="18"
        data-refract-blur="0" data-refract-dispersion="0.11">…</header>

<script src="/refraction.js" defer></script>
```

`refraction.js` comes from the `apple-liquid-glass` skill
([xenitV1/liquid-glass-skill](https://github.com/xenitV1/liquid-glass-skill), MIT).
The `glass-clear` class is what tells it to bend a sharp picture instead of a blurred one.

Three things that are easy to get wrong when porting:

1. **Give the page something to refract.** Glass over a flat colour renders as grey.
   A faint multi-stop gradient on the page background is enough.
2. **Use a flat `background-color`, not a gradient.** The script swaps the tint by
   setting `background-color`; a `background-image` gradient would sit on top of it
   and the bend would never show.
3. **Build the map lazily for big panels.** The displacement map is computed per
   pixel in JavaScript. A full-height sheet is ~200,000 iterations and costs over
   100ms on a phone. Mark large surfaces only when they are first opened.

---

## Motion

Not tokens, but part of the material. Opening is eased out; closing runs two to three
times faster and eased in, because by then the person is done with it.

| Step | Duration | Curve |
|---|---|---|
| Press | 70ms | — |
| Hover, small states | 140ms | `cubic-bezier(.16,1,.3,1)` |
| Most transitions | 220ms | `cubic-bezier(.16,1,.3,1)` |
| Panel arriving | 360ms | spring, no overshoot |
| Panel leaving | 160ms | `cubic-bezier(.7,0,.84,0)` |

Everything responds inside 100ms, and nothing animates into or out of a blur under
Reduce Motion.

---

## What is still wrong, and how to make it better

Honest list, roughly in order of what would improve it most.

**1. Legibility over busy content is unsolved.** At this transparency, bar labels sit
directly over whatever scrolls beneath them. On a dense screen the chat bar's
placeholder collides with the text behind it. Apple's own answer is a *dimming layer*:
for clear glass over bright content, a 35% black scrim under the labels. The honest
fix is a `glass-dim` variant that fades in only when the content behind crosses a
luminance threshold — which needs sampling the backdrop, so it is real work.

**2. Safari and Firefox get no bend at all.** They cannot run `url()` filters in
`backdrop-filter`. The skill ships a "mirror mode" that clones a known source element
into the glass and bends the copy with an ordinary CSS filter — but it needs a static
source, and a scrolling chat is not static. Worth doing for a hero or a landing page;
not solvable for a live feed today.

**3. The displacement map is computed in JavaScript, per pixel.** It should be a WebGL
shader or a pre-baked map for the handful of shapes actually used. At current sizes it
is fine; at tablet width with several glass panels it would not be.

**4. The rim light is fixed at 135°.** Real glass changes with the light. Tying the
gradient angle to the pointer position, or to device orientation on a phone, would be
a small change with a disproportionate payoff.

**5. Uppercase letter-spaced micro-labels are still in the UI.** Apple's rule is
sentence case, relying on weight and colour. The labels here (`MOVES`, `LIVE ON …`)
are a dashboard idiom, not an Apple one. Changing them is cosmetic but would make the
whole thing read more native.

**6. There is no reduced-transparency design, only a fallback.** Swapping to opaque
is correct but unconsidered. The accessible version deserves the same care as the
glass one.

---

## Provenance

Built from the `apple-liquid-glass` skill
([xenitV1/liquid-glass-skill](https://github.com/xenitV1/liquid-glass-skill), MIT),
which sources its rules from Apple's Human Interface Guidelines (Materials, Color,
Typography, Layout) rather than from blog posts about Apple. Where Apple publishes no
number — refraction strength, rim width, press-state pixels — the values here were
tuned by eye against Apple's own figures, and are presented as choices, not as
Apple's specification.

Values in this system are read from the shipping Rubiks stylesheet, not from memory.
