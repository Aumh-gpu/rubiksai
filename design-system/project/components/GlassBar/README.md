# GlassBar

A floating bar you read straight through, with the content behind it bending at the rim. Use it for the one or two pieces of chrome that sit above scrolling content — a top bar, a composer — and nothing else.

## When to use it

Only on the **functional layer**: bars, a composer, a floating toolbar. Chrome that hovers over content and should not compete with it.

Never on a content card, a message, a settings panel or anything carrying more than a few words. Clear glass under a paragraph is unreadable, and frosting content is the fastest way to make a careful interface look cheap. In Rubiks exactly two elements use this: the top bar and the chat bar.

## What the consumer provides

- **A background worth refracting.** Glass over a flat colour renders as flat grey. The preview puts two soft radial gradients on the page; a photo or any real content works too.
- **A `border-radius`.** The bend follows the element's actual outline, so a capsule bends along its capsule ends. The bezel width defaults to half the radius.
- **Room to float.** It needs content passing underneath. A glass bar pinned to a solid header has nothing to do.

## Tuning

Four attributes, all optional:

| Attribute | Default | Raise it to… |
|---|---|---|
| `data-refract` | `1` | pull content harder at the edge. Above ~1.6 it stops reading as glass and starts reading as a funhouse mirror. Max 2. |
| `data-refract-bezel` | half the radius | widen the bending band. Capped at 32% of the short side, so the middle always stays undistorted. |
| `data-refract-blur` | `10` | frost it. Set `0` for clear glass — that is the whole difference between this and glassmorphism. |
| `data-refract-dispersion` | `0.04` | strengthen the rainbow. `0.11` here, because at the default the scattering is invisible on a phone. |

The `glass-clear` class tells the script to bend a sharp picture rather than a blurred one.

## Accessibility and fallbacks

- **Contrast is the real cost.** At 7% tint, labels sit over whatever is behind them. Keep bar text at 500 weight or above, keep it short, and check it over your busiest screen — not over an empty one.
- **Reduce Transparency** swaps the fill for an opaque surface and drops the sheen. **Reduce Motion** is respected by the preview's drift.
- **No `backdrop-filter` support** is a separate case from the user setting, and needs its own `@supports` rule. Skipping it renders a nearly invisible bar with no blur, which is the most common bug in hand-rolled glass.
- **Safari and Firefox** cannot run `url()` filters in `backdrop-filter`, so they get the rim, the sheen and the tint but no bend. That still looks finished; it just is not lensing.

## Cost

The displacement map is painted per pixel in JavaScript, so it scales with area. A 560×58 bar is about 32,000 iterations and imperceptible. A full-height sheet is over 200,000 and costs more than 100ms on a phone — build those lazily, the first time they open.
