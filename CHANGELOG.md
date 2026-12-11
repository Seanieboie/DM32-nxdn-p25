# Changelog — Mr513 for the Baofeng DM-32UV

This fork adds **Mr513**, a dark-green card-style display, to the
RadioFoundry-based multimode firmware for the Baofeng DM-32UV. It is a
display change only: radio behavior, modes, settings, and codeplug handling
are upstream's, unchanged. Every existing display style stays available and
selectable on the radio, right alongside Mr513.

Mr513 at a glance:

- Big channel name card (shows the caller on receive), RX/TX frequency bars,
  timeslot/color-code chips, and a 24-segment S-meter with S0–S9+40 scale.
- Single watch and dual watch (A/B panes) both in the Mr513 look.
- Transmitting keeps the same cards, with red accents and a TX timer —
  no flipping to a different-looking screen.
- The selected style carries through menus, lists, Quick settings, the lock
  screen, and large-text mode. Whatever style you pick, that look stays.
- English; the style name is never translated.

Builds are numbered by the Firmware workflow run. Builds #1–#3 were build
fixes while getting Mr513 to compile cleanly — they were never releases.
Newest first.

## Build #12 — December 11, 2026

- **Build fix.** Builds #10 and #11 failed before compiling: two patch hunks
  no longer matched the source they apply to (the splash screen had gained a
  block, and a forward-declaration hunk's context had been changed by an
  earlier hunk in the same patch). Both fixed; the whole patch now applies
  cleanly against a reconstruction of the exact tree it applies to in CI.
- **P25 NAC readout.** A NAC that is not decoded yet showed as "NAC 000"; it
  now shows "NAC ---", and the take-every-NAC value shows "NAC ANY" instead
  of F7E.
- **Dual watch.** Bubble dual watch now has the same display-size guard as
  Mr513; the S label is dropped from dual panes so the frequency is no
  longer truncated; the TX badge moved off the zone/mode line to the foot of
  the A/B tag. Compact dual ("Hide second watch pane") draws in cards: the
  selected pane big, the other watch a slim card at the bottom.
- **Denied TX and hotspot in cards.** A denied transmit keeps the card
  layout (amber, reason shown) in Mr513 and Bubble, single and dual, and
  the hotspot screen draws as cards in the selected style.
- **Toast and banner.** Toasts draw in the card bottom bar instead of the
  stock full-width bar; the banner box is inset like the cards.
- **Menu labels and dimming.** The Default style was mislabeled "Bubble
  Pink" and the Dark theme "Pink"; both fixed. Visual style dims with an
  explanation when a theme (Night, High contrast, Black/orange) overrides
  it; Home text color dims in Bubble/Mr513, which set their own home
  colors; Send position dims and points to Tools > APRS. The voice-prompts
  row is hidden (not in this build), and the Hotspot and USB network
  entries are back in Tools.
- **About** now shows the build preset (full / multimode / dmr-fm / custom).

Status: building at time of writing; not yet flashed or tested on a radio.
Includes everything from builds #7–#10.

## Build #11 — December 11, 2026

- Changelog only; no firmware change.

Status: failed the same way as build #10 (the patch had not been fixed yet);
never produced an image.

## Build #10 — December 11, 2026

- **S-meter in every style.** Mr513's 24-segment S-meter (S0 to S9+40, with
  scale numbers) now appears in all display styles, each in its own colors:
  every Bubble variant, Pink, RadioFoundry, Centered, Factory Classic, and
  Default, in single and dual watch, large text, and locked. On transmit the
  meter turns red and shows the TX timer.
- **Bubble TX fixed.** Transmitting in any Bubble variant used to drop back
  to the stock-looking layout. Bubble cards now stay on screen while
  transmitting, single and dual, with red accents and the TX timer — the
  same treatment Mr513 already had.

Status: failed to build (patch did not apply; see build #12); never produced an image.

## Build #9 — December 11, 2026

- **Every menu, every style.** Message views, confirm dialogs, info pages,
  and Find search used to flip to the stock layout in Bubble and Mr513; they
  now draw as cards in the selected style's colors. Volume, hotspot, About,
  emergency, diagnostics, and splash screens now always pick up the selected
  style's colors instead of sometimes showing stale stock colors.
- Fallback screens (scan, entry, trunk following, denied TX, and similar)
  keep their stock layout but now use the selected style's full color set.

Status: superseded by later builds before flashing; not tested on a radio.

## Build #8 — December 10, 2026

- **Large-text main screen.** With large text on, menus were big but the main
  screen fell back to the stock layout. Mr513 and Bubble home screens (single
  and dual) now go large too: bigger name, caller, and frequency, with
  secondary rows trimmed instead of shrunk. The lock hint is large as well.

Status: built green; not yet flashed or tested on a radio.

## Build #7 — December 10, 2026

- **Lock screen follows the style.** Locking the keys used to drop Mr513 and
  Bubble back to a black-and-white stock home screen. The locked screen now
  stays in the selected style, with the LOCK tag and the
  "Keys locked: hold * to unlock" hint in theme. Lock behavior and the
  unlock gesture are unchanged.

Status: built green; not yet flashed or tested on a radio. (Builds #7 and
#8 are both included in build #12.)

## Build #6 — December 10, 2026

- **Theme throughout.** Menus, lists, and Quick settings now carry the
  selected style's look instead of reverting to stock. This applies to every
  display style, not just Mr513. Screens that keep a stock layout (text
  pages, entry, scan, hotspot, trunk following, denied TX, and similar) now
  draw in the selected style's colors.

Status: flashed and tested on a radio. Testing this build is what found the
lock-screen and large-text issues fixed in builds #7 and #8.

## Build #5 — December 10, 2026

- **TX and dual watch in Mr513.** Transmitting keeps the Mr513 cards with red
  accents and a TX timer instead of flipping to the stock TALKING screen.
  Dual-watch A/B panes draw in Mr513 as well.
- Mr513 moved up to 5th in the Visual style list, right after Factory
  Classic, so it is easier to find.

Status: superseded by build #6 before flashing; never flashed.

## Build #4 — December 10, 2026

- **Mr513 introduced.** New dark-green card home screen: big name card with
  caller on receive, RX/TX frequency bars, TS/CC chips, S-meter, and a
  mode/power bottom bar. Selectable in Visual style alongside all existing
  styles; saved settings from earlier firmware carry over.

Status: flashed and tested on a radio; home screen confirmed working.

## Known issues

- Information-dense screens — trunk following, scan, entry,
  emergency/withheld calls, monitor scan — keep their stock layout, drawn
  in the selected style's colors. Hotspot, denied TX, and compact dual
  draw in cards as of build #12.
- The Night, High-contrast, and Black-orange themes deliberately override
  display styles on home and menus alike, so nothing flips between them.
- No clock in the Mr513 top bar; the strip shows state, mode, signal, and
  battery.
- Pre-existing upstream display quirk, not caused by Mr513 and not yet
  fixed: garbled overlapping text on some AM/APRS channel cards. (P25
  trunk channels showing "NAC 000" while searching is fixed in build #12:
  it reads "NAC ---" until the control channel's NAC is decoded.)
- On stock-layout home screens, the new S-meter row may cover the lowest
  last-heard line.
- Small/inset displays keep the stock layout in style colors; the DM-32UV's
  240×320 screen is unaffected.

## Credits

- Upstream firmware: Lyra (XE1POC) and the RadioFoundry project,
  GPL-3.0. All upstream credits and licenses are kept.
- Mr513 display style: original code written for this fork (MIT), layout
  inspired by card-style home screens. No OpenDMR code, fonts, or assets.

73 — Sean, WRUB513 / WW4EOC
