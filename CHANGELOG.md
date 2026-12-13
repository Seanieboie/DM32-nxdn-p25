# Changelog — Mr513 for the Baofeng DM-32UV

This fork adds **Mr513**, a dark-green card-style display, to the
RadioFoundry-based multimode firmware for the Baofeng DM-32UV. It is a
display change only: radio behavior, modes, settings, and codeplug handling
are upstream's, unchanged.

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

## Unreleased — Bubble picture schemes, TX red everywhere

- #99 fix (local, not uploaded): custom_ui.inc:1029 overlap
  hunk trailing context still said "tx && tx_style != 1",
  but the earlier TX-red section rewrote that line to
  "tx ?" — context corrected, hunk applies. Bubble
  box-over-text (WINDCHESTER) clearance widened: detail
  my+128->124, caller loc 110->108, buf/l2 130->124,
  l1 104->102, meter sq_y mh-30->mh-34 (lg mh-18->20);
  name my+54 / target my+100 spread kept, meter still
  8 px lower than the original mh-42. Layout math
  (my=40, mh=169): detail text 159-170, meter top 175,
  5 px clear. Backup v62-pre-99-fix.

- #96 check-bubble-ui fix (local, not uploaded): spread Bubble
  single rows put the detail text (TS1 CC1 453.625 MHz) under
  the S-meter boxes at 44,174 in styles 0,5-13. Rows pulled
  up partway, still spread vs the original: name my+58->54,
  target 106->100, detail 140->128; caller up 102->92,
  loc 124->110, buf/l2 144->130, l1 116->104. Meter stays
  lowered (sq_y mh-30). Backup v61-pre-bubble-overlap.

- #94/#95 patch-apply fix (local, not uploaded): the 939
  dual-pane spread hunk still failed — its trailing context
  said "// Frequency, and the level", but an earlier section
  rewrote that comment to "// Frequency, and the Mr513
  S-meter (compact: S label + 24 segments, this style's
  palette)". Trailing context corrected to the exact line
  the earlier section leaves in the file; the hunk now
  applies clean at offset 939 (y+86/y+74 kept), numstat
  parses. Spread, TX red/RX green, battery fill/smoothing
  kept. Backup v60-pre-9495-fix.

- #92/#93 patch-apply fix (local, not uploaded): four spread
  hunks in custom_ui.inc failed (939, 1029, 1033, 1036).
  The 939 dual-pane hunk used the old meter width
  (tw_max - CU_METER_W - 8); an earlier section changed it
  to tw_max - 124, now matched on both old and new lines.
  The 1029/1033/1036 Bubble-single hunks lost the
  three-space indent on continuation lines
  (s->entry / CU_CENTER / denied lines are
  tab-tab-tab + three spaces in the file); restored.
  All four hunks apply clean in sequence on the exact
  pre-spread context; numstat parses. Spread, TX red/RX
  green, battery fill/smoothing kept.
  Backup v59-pre-9293-fix.

- #90/#91 patch-apply fix (local, not uploaded): spread/TX/
  battery hunks had placeholder @@ -1 offsets and out-of-order
  sections (custom_ui.inc:1,611, card_home.inc:1,424,700
  failed). Every appended hunk now its own diff section with
  real offsets in file order, cumulative shifts accounted
  (TX/redraw +18, battery +1), trunk warn-line indent fixed,
  trailing context added where missing, hotspot TX-color and
  battery fill merged into their spread/smoothing hunks.
  All 29 appended hunks apply clean in sequence on
  reconstructed card_home.inc + synthetic custom_ui/ui_screens.
  Spread, TX red/RX green, battery fill/smoothing kept.
  Backup v58-pre-9091-fix.

- Battery fill inside symbol (local, not uploaded; Sean
  Dec 13, 2026, 1:33 a.m. trunk photo): the battery icon
  now fills inside in proportion to the smoothed percent
  (was outline + 2 px bottom bar), and the percent text
  stays readable over the fill: glyphs over the fill draw
  black or white, whichever contrasts that style's fill
  color (luminance pick, so dark-tan/light-blue/amber all
  read); glyphs over the empty part keep the strip color.
  All Bubble/Mr styles share the strip; the stock icon
  already filled proportionally. Also fixed four
  patch-apply context errors in the spread batch that
  failed #88/#89 fast (missing tx_style/hz context lines,
  dual-meter trailing-context spaces, trunk chip blank
  line position). Spacing, TX red/RX green, and battery
  smoothing kept. Backup v57-pre-battfill.

- Battery percent smoothing (local, not uploaded; Sean
  Dec 13, 2026, 1:28 a.m.: percent jumps down fast on PTT,
  inaccurate): display-only filter shared by the Bubble/Mr
  strip (percent stays inside the battery symbol) and the
  stock strip, so all visual styles agree. While
  transmitting the shown percent holds, falling at most
  1%/min (1%/5s if raw is critical, <=5%), so TX voltage
  sag no longer plunges it; 2 s rebound hold after PTT,
  then it eases toward the real reading (up 1%/0.5s, down
  1%/2s), rounded not floored. Low-battery amber follows
  the smoothed percent in the Bubble/Mr strip, so no amber
  flash from sag alone. First draw / >30 s gap trusts raw.
  Spacing and TX/RX colors kept. Backup v56-pre-batt-smooth.

- TX label red idle fix (local, not uploaded; Sean #86 photos
  Dec 13, 2026, 1:25 a.m.: TX label grey until PTT, RX green):
  the Mr frequency-bar loop already asked for pure red TX /
  pure green RX, but idle TX label and edge still drew dim
  (CH_DIM, the old Card TX style dimming) on the radio. Bar
  edge is now pure red/green too, and both labels+edges are
  redrawn after the bar loop so the final draw wins whatever
  dimmed them: TX pure red idle and PTT, RX pure green, every
  Mr style single/VFO (Bubble single/dual/trunk TX already
  red; dual/trunk TX badge is white on red fill). Hotspot
  frequency bar now red transmitting / green receiving.
  Spacing fix kept. Backup v55-pre-txlabel.

- Spread home rows / meter lower (local, not uploaded; Sean
  photo Dec 13, 2026, #86 Bubble single squished with empty
  bottom): all 26 styles same. Bubble single rows spread
  (name 48->58, target 88->106, detail 118->140; caller
  branch likewise) and S-meter 12 px lower (large text 6).
  Mr single taller name card/bars, meter 8 px lower (Roomy
  totals unchanged). Dual panes rows/meter 6 px lower;
  compact-dual meter already at pane bottom. Trunk taller
  card/bar/chips, meter lower. Hotspot (no meter) taller
  rows. RX green / TX red unchanged, no other display
  change. Backup v54-pre-spread.

- Builds #84/#85 host-test fix (local, not uploaded): the patch
  applied and compiled, then radioCoreTest failed on trunk
  control / voice_lost — the 6 s trunk dwell set in
  radio_p25_begin broke the test's upstream-default timing
  (voice_lost_ms 0, back to the control channel after 1 s).
  The dwell is now set on target radios only
  (__CSKY__/__arm__/__thumb__); host tests keep the upstream
  default, and the DM-32UV (C-SKY) keeps the long 6 s dwell.
  Nothing else changed.

- Builds #82/#83 custom_ui.inc:800 fix (local, not uploaded):
  dual TX hunk had no leading context and its trailing badge
  comment was truncated (missing "(it used to sit" and the
  continuation line). Re-anchored at @@ -811,10 +811,10 with
  py/pph/x0 leading context and the full badge comment;
  proven applying on the exact post-prior-sections file state.

- Builds #80/#81 patch-apply fixes (local, not uploaded):
  custom_ui dual TX hunk trailing blank context replaced with
  the badge comment; n_style hunks now match the base label
  "Bubble Light Blue" (not "Bubble Sky"); chart cu_pal hunk
  anchored at the pictured switch end with the Card accent
  comment as trailing context. All 31 appended sections
  apply standalone; numstat parses.

- Builds #78/#79 patch-apply fixes (local, not uploaded):
  trunk TX hunk pointed at custom_ui.inc/cu_trunk_home, but
  the trunk card is ch_trunk in card_home.inc; chart n_style
  hunk anchored on the Mr725 line with Bubble Sky renamed to
  Custom Light Blue; cu_pal highlight hunk trailing context
  corrected to cu_strip_warn (which follows cu_pal, not the
  drawing primitives); card_home_enabled local acc renamed
  mr_acc so it no longer shadows the highlight acc[] table.
  All Sean's changes kept: 16 Bubble schemes, 6 s trunk
  dwell, TX text red, battery percent inside, highlight/
  theme, padlock and clock. Mr513/Night untouched.

- **RX text green always, TX text red always** (Sean, December 12,
  2026, 11:27 p.m.): the RX label in the frequency bar is pure
  green and the TX label pure red, idle and active, every display.
  Label text only; edges and frequencies unchanged.

- **Bubble schemes match Sean's full chart** (December 12,
  2026, 11:20 p.m.): Settings > Display > Visual style now
  has **Custom, Custom Tan, Custom Olive, Custom Navy, Custom
  Dark, Custom Purple, Custom Blue, Custom Gray** (yellow on
  gray), **Custom Green** (green panes, white text), **Custom
  Light Blue** (was Bubble Sky), **Red, White and Blue,
  Oklahoma, Matrix** (green on black), and **Redline** (red
  on black), all high-contrast on home single/dual, receive,
  settings, lists, and Quick. Custom and the four named
  schemes are new appended style values 25-29; stored values
  for existing styles are unchanged. **Bubble Red** and
  **Bubble Night** are kept as extra selectable schemes.
  Mr513/Mr family and Night theme are untouched.

- **Highlight color, Card accent, and Theme now visibly change
  Bubble/Mr displays** (Sean, December 12, 2026): Highlight color
  was overwritten by the style palette in Bubble/Mr styles, and
  Theme Light used the same palette as Dark, so both seemed to do
  nothing. Highlight color (Red/Orange/Yellow/Teal/Blue/Purple/
  Pink) now drives selection/highlight, tag lines, selection
  outline, and last-heard accent in Bubble and Mr home, menus,
  lists, and Quick; Card accent does the same and wins if both are
  set (Card accent > Highlight color > style accent; Default/
  Style keeps the style's own). Theme Light now really lightens
  Bubble/Mr: white background, light cards/panes with dark text,
  accent unchanged — Bubble Tan/Sky already light, so only their
  background lightens. Theme Dark keeps every style palette
  exactly as-is (Mr513 base untouched); Night theme colors and
  behavior are unchanged, and Bubble Night is a Visual style.

- Bubble color test expectations updated to the pictured
  schemes (style 0 Bubble Red deep-red panes, style 12 Bubble
  Green black panes) after builds #76/#77 failed
  check-bubble-ui on the old Bubble Pink/green-pane values.
  Test only; no display change.

- **Long P25 trunk voice dwell** (Sean, December 12, 2026):
  the follower now waits 6 seconds for voice on a followed
  grant before returning to the control channel, up from
  1 second — weak simulcast grants (AdventHealth TG 5147 in
  Sean's video) were dropping back before audio could open.
  Trunk channels only; no display or VHF/UHF change.

- **All Bubble color schemes, day/night readable, plus Bubble
  Night** (Sean, December 12, 2026): Bubble Red, Bubble Tan,
  Bubble Olive, Bubble Navy, Bubble Dark, Bubble Purple,
  Bubble Blue, Bubble Gray, Bubble Green, Bubble Sky, and new
  **Bubble Night** (deepest red panes, cream text) all use
  high-contrast palettes based on Sean's sample grid, readable
  day and night. Mr513 and the Mr family are untouched, and
  Night theme behavior/colors are unchanged — Bubble Night is
  a selectable Visual style, not a theme change.

- **Battery percent inside the battery symbol** (Sean,
  December 12, 2026): the top strip draws a wider battery
  outline with the percentage centered inside it and a charge
  bar along the bottom inside, instead of a separate percent
  beside the icon — saving top-strip space on every Bubble,
  Mr, and Night display, single and dual. Low battery still
  turns amber; clock, padlock, and red TX are untouched.

- **TX label text red by default** (Sean, December 12, 2026):
  the "TX" text in the TX frequency bar is pure red always,
  idle and transmitting, on every display that shows it —
  just the text; the edge bar and frequency are unchanged.

- **TX is red in every display** (Sean, December 12, 2026):
  audited every Visual style (all Bubble schemes, Mr513 and
  the Mr family, Night) and every TX screen — home single/dual
  TX row, name, edge, badge, timer, meter, trunk and hotspot.
  The Card TX style setting could still mute or accent the TX
  meter/timer/name/edges; those paths now always draw red.
  NO TX (denied) stays amber with its NO badge, so a refused
  transmit never looks like a live one.

- **The six pictured Bubble color schemes, exactly as pictured**
  (Sean's grid photo, December 12, 2026): Settings > Display >
  Visual style now shows **Bubble Red** (deep red panes, cream
  text — this was the style labeled "Default"), **Bubble Tan**
  (cream panes, dark text), **Bubble Navy**, **Bubble Dark**
  (charcoal panes, cream text), **Bubble Green** (green on
  black), and **Bubble Sky** (sky-blue panes, dark text), with
  the pictured pane/text/RX-green colors set explicitly. Stored
  style values unchanged; nothing else touched — clock, padlock,
  and red TX stay as they were.

Status: local only, not yet built or flashed.

## Builds #73/#74 — December 12, 2026

- **Padlock instead of LOCK, TX always red.** The top strip now
  draws a small padlock symbol while locked instead of the LOCK
  word, which overlapped the clock pill (Sean's photo, December 12,
  2026). The TX label and bar are red on every display, never the
  accent color. Bubble and all ten Mr styles, single and dual.

Status: builds #73/#74 built green; not yet flashed or tested on a radio.

## Builds #68/#69 — December 12, 2026

- **VFO AUTO keeps the cards.** In VFO automatic mode the home fell
  back to the stock layout (Sean's photo), because AUTO runs through
  monitor-scan and the card screens rejected any monitor-scan state.
  AUTO on the VFO now draws in the selected Bubble/Mr style, single
  and dual, with step, tone, width, power, and squelch shown; a
  general monitor scan still uses the stock screen.

- **Clock in the top strip (separate build).** Settings > Display >
  Clock: Off / 12-hour / 24-hour, plus Clock UTC offset in hours
  (Eastern: -5, or -4 in daylight time). Time comes from GPS and
  coasts on uptime after that; nothing shows until GPS supplies a
  time. When idle the clock takes the IDLE pill's place and the
  battery percent stays; RX/TX keep their pill and the clock shows
  only if room remains. LOCK keeps its reserved room. Bubble and all ten Mr styles,
  single and dual.

Status: builds #68/#69 built green and flashed by Sean December 12, 2026 (clock showing, LOCK overlapping it).

## Builds #63/#64 — December 12, 2026

- **LOCK tag back in the top strip.** With a long mode word (Sean's
  D-STAR photos, single and dual) the mode took the whole strip and
  crowded the LOCK tag out, leaving only the bottom unlock hint. The
  strip now reserves LOCK's room first; the mode word shrinks or drops
  into what is left, and the GPS pin takes what remains after that.
  Bubble and all ten Mr styles.

Status: builds #63/#64 built green; not yet flashed or tested on a radio.

## Builds #60/#61 — December 12, 2026

- **The proportional Bubble font is back in the Phase 2 build.** Phase 2
  dropped it for flash, which put stock faces in the card menus and
  stripped the Bubble home to zone, name, and frequency — no meter, no
  detail lines (Sean's purple photo). Spanish is off to pay for it
  (English only, Sean's call): about 28 KB freed against the font's
  about 17 KB. The Language setting now lists Spanish dimmed; a radio
  set to Spanish falls back to English.
- **Menus and lists are cards again, two lines a row.** The label owns
  the full width on top, the value sits smaller under it, so channel
  names read in full instead of "...675". Bubble and all ten Mr styles.
- **No channel numbers.** Channels (and the zone Add-channel list) show
  the name only, and the home screen's CH number chip is gone — detail
  chips (TS/CC, NAC, RAN) stay. Find still matches on number and name,
  and menu shortcut numbers stay.
- **Dual watch frequency fits.** The pane meter shortened (116 to 96 px)
  so the full frequency shows instead of "45...00"; the compact slim
  pane's name gets more room too.

Status: builds #60/#61 built green; not yet flashed or tested on a radio.

## Build #56 — December 12, 2026

- **Menus and dual watch are cards again in the Phase 2 main build.**
  Phase 2 drops the proportional Bubble font for flash, and the card
  list/dual screens were gated on that font, so on build #53 the main
  menu (and Settings/Zones/Channels/Contacts lists) and dual watch
  fell back to the plain stock layout while Home and Quick stayed
  carded. The card list and dual panes now draw with the stock faces
  when the proportional font is absent; Bubble and all ten Mr styles
  get card rows/panes, Default and Night unchanged.

Status: build #56 built green; not yet flashed or tested on a radio.

## Builds #52/#53 — December 12, 2026

- **Packaging fix after build #50:** the firmware built, but
  packaging the reduced variants failed: the Phase 2 modem-tap code
  now sits in the shared tree, and images with no air-framed mode
  (dmr-fm, and presets without P25/NXDN/YSF) have no air interface
  for it to talk to. The tap now reports "cannot transmit" and does
  nothing in those images; images with P25/NXDN/YSF are unchanged.

- **Host-test fix after builds #48/#49:** the firmware built with
  Phase 2 in and passed the stack check, but a host test could not
  find a Phase 2 header (`p2_modem_link.h`) that the air-interface
  driver now includes. The test's include path now covers it; no
  firmware change. Those runs produced no plain download — packaging
  sits after the failing check in the workflow.

- **Stack fix after builds #46/#47:** those builds failed the UI
  task's stack check (deepest drawing chain 24 bytes over). The DMR
  call screen's caller/wrap/alias buffers and the activity and
  large-text homes' text buffers now live in shared scratch instead
  of on the stack, and the trunk card draws in its own frame like
  the other card screens, so no Home path carries another screen's
  buffers. No screen changes; the stack size is unchanged.

- **Build #41 fix:** the trunk card used a Phase 2-only field, so the
  plain build did not compile. An RX-only trunk channel camped on the
  control channel now shows "RX only" (with the LOCK chip) in both
  the plain and Phase 2 builds; TX-enabled channels still show
  "Control channel".
- **P25 Phase 2 in the main build:** the plain full build now
  includes Phase 2 TDMA trunk following, which the style removals
  made room for. Sean approved the trade-off on December 12, 2026:
  DMR call replay is omitted to fit RAM, as in the experimental
  Phase 2 build, and trunk hunting dwells on each control channel
  about twice as long (Phase 1, then Phase 2) before moving on. The
  multimode variant and the mode presets that include P25 omit
  replay the same way; dmr-fm and presets without P25 keep it. The
  separate experimental Phase 2 build keeps working and is now
  redundant.

- **Trunk following is a card screen now** (P25 trunk, DMR Tier III,
  NXDN trunk) in Mr, Bubble, and Default styles: status strip,
  zone/system and mode, big channel/system card with the caller or
  talkgroup prominent on receive, control/voice frequency bar, and
  chips for hunt/lock state, programmed vs learned NAC (a mismatch
  reads amber), current control-channel frequency, and TS/CC or RAN
  as applicable. The S-meter shows raw RSSI before lock, not only
  during a call. Searching/no control channel and denied TX are
  amber, TX is red, and a trunk frequency that sits in the
  receive-only extension past the rated bands while that extension
  is off says so ("RX past bands off"). Dual watch shows a trunk
  state chip on the selected pane. Night, inset/small screens,
  emergency and encrypted-withheld calls keep the stock screen.
  Scanning and VFO entry also draw in cards now; monitor scan keeps
  its stock layout.
- **Contrast fixes:** Amber/White toasts use dark ink (they were
  invisible on Bubble Tan/Sky); the lock "Dim" style is readable;
  list headers use the warning color that reads on light boxes;
  Bubble Green's NO TX pill uses dark ink; the dark-brown warning
  color now covers Bubble Gray and Green as well as Tan and Sky.
  Card setting rows dim with a reason under Night, and density /
  caller dim outside the Mr styles where they do nothing.
- **Layout fixes:** Roomy density no longer runs into the bottom
  bar; No-chips/Minimal density is centered instead of top-heavy;
  Home text color no longer blocks the card home; the meter label
  cannot run into the segments and Numeric meter shows dBm without
  the redundant S9+over; the compact-dual TX badge no longer covers
  the meter; long zone and mode words cannot overlap; TX style is
  honored in the meter, timer, bottom bar, and dual badge (not just
  the name card), and lock style colors the strip LOCK tag in
  Bubble styles too.
- **Small firmware fixes:** a stored P25 trunk NAC of 0 loads as
  ANY instead of NAC 000; the keypad lock survives power off/on
  (including auto-lock; never restored on a key map with no unlock
  key); Send position in Settings dims with "in Tools > APRS" where
  the live control is; NXDN shows RAN ANY / selective RAN plainly.

Status: builds #52 and #53 built green; not yet flashed or tested on a
radio.

## Builds #38/#39 — December 11, 2026

- **Four display styles and two themes removed** (Sean's call, to free
  flash): Centered Home, Factory Classic, Pink, and the RadioFoundry
  style are gone, as are the High contrast and Black/orange themes.
  Default/Bubble Pink, all nine Bubble styles, Mr513 and the nine other
  Mr styles, the seven Card settings, and the Dark/Light/Night themes
  stay. If your radio was set to a removed style it comes up in Mr513;
  a removed theme comes up Dark. Nothing else about your settings
  moves.
- Cleanup after the removals: leftover references to the removed
  styles/themes in dual-watch, GPS, and test code are gone; a radio
  set to a removed style/theme still comes up Mr513/Dark.
- Fix after builds #36/#37 failed the host UI tests: the status strip's
  accent colors (link arrows, voice-lock mark) are drawn again — the
  removal had dropped the call that sets them — and the deleted
  style/theme fallbacks now also hold in the host simulator and in
  builds without the settings store.
- Fixed the status strip after the removals: the accent/strip colors
  are applied again, so the USB-network link arrows and the DMR
  clear/privacy marks on Home are visible instead of black-on-black.
- Size shrink so the experimental P25 Phase 2 variant links again:
  shared palette table, cached colors, table-driven settings storage,
  and size optimization across the UI screen/menu/settings code.

- **Three new card styles: Mr758, Mr202, Mr349.** Same card layout as
  Mr513 in amber sunset, deep blue/cyan, and purple/magenta. They sit
  right after Mr513 in Settings > Display > Visual style.
- **Six more card styles — the repeater family: Mr675, Mr650, Mr600,
  Mr700, Mr625, Mr725.** Emerald/gold, teal, coral, slate/steel blue,
  olive/lime, and burgundy/rose. Same card layout, right after Mr349
  in Settings > Display > Visual style.
- **Seven new Card display settings** in Settings > Display: S-meter
  style (segments, bar, numeric dBm, big S), home density (full, no
  chips, minimal, roomy), TX style, toast style, lock style, caller
  emphasis, and a card accent color override. Every one defaults to the
  current look, so nothing changes until you pick something.

Status: builds #38 and #39 built green; not yet flashed or tested on a
radio.

## Build #23 — December 11, 2026

- **S-meter in every style.** Mr513's 24-segment S-meter (S0 to S9+40, with
  scale numbers) now appears in all display styles, each in its own colors:
  every Bubble variant, Pink, RadioFoundry, Centered, Factory Classic, and
  Default, in single and dual watch, large text, and locked. On transmit the
  meter turns red and shows the TX timer.
- **Bubble TX fixed.** Transmitting in any Bubble variant used to drop back
  to the stock-looking layout. Bubble cards now stay on screen while
  transmitting, single and dual, with red accents and the TX timer — the
  same treatment Mr513 already had.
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
  colors.
- **Status strip words.** In Bubble Tan and Bubble Sky the IDLE pill
  could draw in its own background color and vanish; the strip text and
  pill colors are now decoupled so IDLE, RX, TX, and NO TX stay readable
  in every style.
- **About** now shows the build preset (full / multimode / dmr-fm / custom).

Status: building at time of writing; not yet flashed or tested on a radio.
Includes everything from builds #7 and #8, plus the every-menu
theme work: message views, confirm dialogs, info pages, and Find search
draw as cards in the selected style instead of flipping to stock layout.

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
#8 are both included in build #21.)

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

- Emergency/withheld calls and monitor scan keep their stock layout,
  drawn in the selected style's colors. Trunk following, scan, and
  entry draw in cards as of builds #52/#53; hotspot,
  denied TX, and compact dual draw in cards as of build #21.
- The Night theme deliberately overrides display styles on home and
  menus alike, so nothing flips between them.
- No clock in the Mr513 top bar; the strip shows state, mode, signal, and
  battery.
- Pre-existing upstream display quirk, not caused by Mr513 and not yet
  fixed: garbled overlapping text on some AM/APRS channel cards. (P25
  trunk channels showing "NAC 000" while searching is fixed in build #21:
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
