# DM32 Radio User Manual

## Baofeng DM-32UV with MR513 — Expanded Edition

**Plain guide to using the radio: buttons, menus, Tools, modes, layouts, and nets — step by step.**

December 30, 2026 · For Sean, WRUB513 · Current to build #301

> This is a **radio** manual, not a firmware or flashing manual. It explains how to operate the DM-32UV day to day. Programming channels, flashing firmware, and CPS setup are covered separately.
>
> **Honest note:** build #301 passed its computer tests. Some screens below still need a check on the actual radio. Where a key press is not confirmed yet, the manual says so plainly instead of guessing. If your screen does not match a step, take a photo — that is how the manual gets fixed.

---

## Contents

1. First things first
2. Buttons and controls
3. Turning on and checking the radio
4. The home screen, card by card
5. Home layouts: Standard, Pro, Dual-pane, Trunk board
6. Mr styles (colors)
7. How menus work
8. Settings you will actually use
9. Channels, zones, and picking where you are
10. Dual watch, step by step
11. VFO: typing a frequency in
12. AUTO in VFO: let the radio find the mode
13. Scan
14. Modes in plain words, one at a time
15. FM tones: Tone, Tone Squelch, DCS
16. Highlands County GMRS nets
17. Tools: how to get in and out
18. Tools → APRS (including the radar map)
19. Tools → Spectrum
20. Tools → SSTV (picture receive)
21. Tools → Morse
22. Tools → RSSI graph
23. Tools → Frequency Scan
24. Tools → Tone search
25. Other Tools rows
26. Caller ID and last-heard
27. Everyday checks
28. Troubleshooting, step by step
29. Safety and legal notes
30. Appendix: steps still to confirm on the radio

---

## 1. First things first

1. Charge the battery before a net or a trip. A weak battery can make transmit audio poor and can shut the radio down when you key up.
2. Screw the antenna on snug. Never transmit with no antenna attached.
3. Turn the radio on and set volume so you can hear comfortably.
4. Check the screen: channel name, mode, battery, and whether you are in single watch or dual watch.
5. **RX green means receiving. TX red means transmitting.** If TX is red, you are on the air — everyone on that channel can hear you.
6. Transmit only where you are licensed and allowed. Listening is almost always fine. The radio tuning somewhere does not make transmitting there legal.

## 2. Buttons and controls

| Control | What it does |
|---|---|
| Power / volume knob | Turn to switch on/off and set speaker volume. |
| Channel selector | Move through channels in the current zone. |
| PTT (push-to-talk) | Hold to transmit, release to listen. Wait a beat after pressing before you speak so your first word is not cut off. |
| Menu | Opens the main menu. |
| Up / Down | Move through menus and lists. In some tools they pick a station or move a marker. Holding Down scrolls. |
| OK | Pick the highlighted item. In some tools, holding OK does a second job (noted where it matters). |
| Back | Go back one level, or leave a tool and return to your channel. Holding Back exits to the home screen. |
| Number keypad | Type frequencies in VFO, pick menu shortcuts, enter IDs and codes. |
| Side keys | Programmable. What each one does depends on how the radio was programmed in the CPS — check your codeplug before counting on one. |
| Keypad lock | Locks the keys so bumps do not change channels. The lock stays on through power off and on — unlock it before deciding the radio is broken. |

### Good PTT habits

1. Listen first. Make sure the channel is clear.
2. Press PTT, wait a short beat, then talk across the microphone — not right into it.
3. Say who you are calling, then who you are. On the air, first name only for Sean.
4. Keep it short. Release PTT and listen for the reply.
5. If you hear a courtesy tone or repeater drop, wait for it before keying again.

## 3. Turning on and checking the radio

1. Antenna snug, battery charged.
2. Turn the power/volume knob until the radio comes on.
3. Set volume to a comfortable level.
4. Read the home card: channel name at the top, mode along the bottom, battery in the top bar.
5. One card means single watch. Two cards (A on top, B below) means dual watch — see section 10 before you transmit.
6. If the keys do nothing, check the keypad lock first. It stays locked through power off and on.
7. Listen for a few seconds. If you hear nothing and expect activity, check you are on the right zone and channel (section 9).

## 4. The home screen, card by card

The home screen is built from big **cards**.

1. **Single watch:** one big card for the channel you are on.
2. **Dual watch:** two cards, A on top and B below. The radio listens to both; transmit goes out on the selected one. Check which card is selected before you key up.
3. The big card shows the **channel name**. When a digital call comes in, the **caller's ID and name** show right there in the main card.
4. Frequency bars show receive and transmit frequencies.
5. Small chips show the details that matter for the mode — talkgroup, timeslot, and color code on DMR, for example.
6. The **S-meter** (signal strength) sits lower on the card, out of the caller's way.
7. Mode and power show along the bottom.

On FM and AM there is no caller ID, so the card shows the channel name and "Receiving."

The radio also keeps a **last-heard history**, so you can look back at who called (section 26).

## 5. Home layouts: Standard, Pro, Dual-pane, Trunk board

Layout and color style are separate. Any layout can wear any Mr style. Layouts change the home screen only — menus keep their large text.

### Changing layout, step by step

1. Press **Menu**.
2. Go to **Settings → Display**.
3. Scroll **all the way to the bottom**. **Home layout** is the last row, after Language. This is the step people miss — it is not in the style list.
4. Press **OK** to cycle: Standard → Pro dashboard → Dual-pane → Trunk board → back to Standard.
5. Press **Back** until you are home and look at the result.

### What each layout does

1. **Standard** — the normal card home screen. This is the default.
2. **Pro dashboard** — big channel card with clock / mode / DW chips. Battery shows in the top bar only, not twice. With dual watch on, a strip below shows the other channel, its frequency, mode, and whether it is receiving, busy, or idle. With dual watch off, Pro shows a signal history line instead.
3. **Dual-pane** — both watch channels side by side. It needs dual watch on; with dual watch off it falls back to the single home screen.
4. **Trunk board** — built for following trunked systems, with last-heard rows. At Full density it shows 3 last-heard rows instead of 4 so nothing overlaps.

Caller ID/name stays in the main area and the S-meter stays lower in every layout. If the caller ever draws over the channel name, note the layout and style and take a photo.

## 6. Mr styles (colors)

### Changing style, step by step

1. Press **Menu**.
2. Go to **Settings → Display → Visual style**.
3. Pick a style and press **OK**, or keep pressing OK to cycle through them.
4. Press **Back** until you are home. Nothing else changes — same channels, same layout, new colors.

### The styles

- **Mr513** is Sean's dark green cards with bright green accents and white text.
- Other styles are named Mr plus a number — Mr356, Mr533, Mr800, Mr806, Mr898, Mr578, Mr282, and more — plus **Mr. Matrix**, the one with a name instead of a number.
- Newer styles include Mr846 Olive, Mr914 Bright Green, Mr271 Tan, Mr308 Drive Night, Mr619 Camo, and Mr742 Desert Camo. Check the light ones in daylight — some are hard to read in sun.
- RX stays green and TX stays red in every style.
- The Night theme is the exception: plain stock layout, no cards. That is by design, and Night overrides the card styles while it is on.

The CPS does not know the six newest style names yet — pick those on the radio.

## 7. How menus work

1. Press **Menu**. The main menu opens: Contacts, Messages, Recent, Zones, Channels, **Tools**, **Settings**.
2. **Up / Down** move the highlight. Holding Down scrolls through long lists.
3. **OK** picks the highlighted row. On rows with a value (like Home layout), OK cycles the value right there.
4. **Back** goes back one level. **Hold Back** to jump straight home.
5. **Number shortcuts** work on visible rows. Two worth knowing: **Menu → 6** opens Tools, and Settings is shortcut 7.
6. If menus feel slow, note which channel you are on — a busy P25 trunk channel is the hardest case — and whether single presses lag or only holding Down.

## 8. Settings you will actually use

Open with **Menu → Settings**. The rows you will touch most:

### Display (Settings → Display)

1. **Brightness** — screen brightness, 10–100%.
2. **Backlight Dim / Off** — how the screen dims when idle.
3. **Theme / Highlight color / Filled status bar** — menu look.
4. **Visual style** — your Mr style (section 6). It sits about 8 Down presses into the Display list.
5. **Clock** — Off / 12-hour / 24-hour, plus UTC offset if the clock is wrong.
6. **Distance units** — miles or km. This changes the APRS map rings too.
7. **Card rows** — S-meter, density, TX style, caller, and similar card options. Change one at a time and go home to see what it did.
8. **Scan channel number / Scan stop tone** — how scan names channels and whether it beeps when it stops.
9. **Language** — second from the bottom.
10. **Home layout** — last row (section 5).

### Rules for changing settings

1. Change one thing at a time.
2. Press Back to home and check the result before changing the next thing.
3. If a row asks for a field that does not fit the mode — color code on NXDN, for example — stop. The channel setup is wrong, not you.

## 9. Channels, zones, and picking where you are

- A **channel** is a saved frequency with its mode and settings.
- A **zone** is a group of channels, like a folder.

### Picking a channel, step by step

1. Pick the **zone** first, so you are looking in the right folder.
2. Turn the **channel selector** to move through channels in that zone.
3. Stop on the channel you want and read the card: name, mode, frequency.
4. Listen a few seconds before transmitting.

Use saved channels for nets and repeaters so tones and offsets are right. Use VFO (section 11) for listening and testing.

> The exact key sequence for changing zone on this build still needs an on-radio confirm — see the appendix. Do not guess at it in front of a net; set your zone before the net starts.

## 10. Dual watch, step by step

Dual watch listens to two channels at once.

1. Turn dual watch on. Two cards show: **A on top, B below**.
2. The radio listens to both. When a call comes in on either, that card shows it.
3. **Transmit goes out on the selected card only.** Before every PTT, check which card is selected.
4. To talk on the other channel, switch the selected pane first, then key up.
5. In the **Pro layout**, the strip below the big card shows the other channel. In **Dual-pane**, both sit side by side and the receiving pane shows green RX; the transmit channel is marked red.

Cards stay up during a temporary power change and while following a trunk system.

> The exact dual-watch toggle and A/B select keys depend on how the radio was programmed. Confirm yours on the radio and write them here — appendix.

## 11. VFO: typing a frequency in

**VFO** means typing a frequency directly instead of picking a saved channel.

1. Go to VFO.
2. Type the frequency on the number keypad.
3. Pick the mode for what you expect to hear (FM, AM, or a digital mode — or AUTO, section 12).
4. Listen. Adjust squelch/volume until audio is clean.
5. To go back, leave VFO and pick a saved channel again.

VFO is for listening and testing. For repeaters, saved channels already carry the right offset and tone. Transmitting from VFO is only legal where you are licensed — the radio tuning there does not make it legal.

**RX past bands** (Tools, section 25) extends receive tuning and is off until you turn it on. It is always receive-only.

## 12. AUTO in VFO: let the radio find the mode

AUTO listens to a digital frequency and figures out the mode by itself.

1. Go to VFO and pick **AUTO** on the mode tile.
2. Tune to the digital frequency.
3. The radio probes the decoders and plays the call when it locks on. The card stays up while it works.
4. If you scan in AUTO, it holds on a digital signal. Cancel returns you to your original VFO frequency.
5. To answer, leave AUTO and switch to that mode yourself on a proper channel.

AUTO is **receive-only**. While AUTO owns the receiver, PTT will not transmit — that is by design, not a fault. AUTO works in single watch; do not count on it in dual watch.

## 13. Scan

Scan moves through channels or frequencies and stops on activity.

1. Start scan from your programmed scan key or the Tools Scan row.
2. The screen shows a **SCAN** pill while it runs.
3. When it stops on a call, listen. Note the channel name — that is where the activity is.
4. Stop scan before transmitting, and confirm you are on the channel you mean to talk on.

Zone scan dwell is fast: about 50 ms on FM channels, a bit longer on digital. If scan flies past weak signals, that speed is why — park on the channel manually to listen properly.

> Start/stop keys and scan-list editing still need an on-radio confirm — appendix.

## 14. Modes in plain words, one at a time

Common to every mode: pick zone, then channel; in dual watch confirm the selected card; listen first; PTT, wait a beat, talk, release.

### FM analog

1. Pick the saved FM channel.
2. Check the tone matches the repeater (section 15). Highlands repeaters: PL 100.0 both ways.
3. Key up after listening. No caller ID on FM — the card shows the channel name and "Receiving."

### AM receive

Listening only, like the aircraft band. No transmit steps exist — by design. Card shows channel name and "Receiving."

### DMR

1. Pick the DMR channel.
2. Read the chips on the card: **talkgroup, timeslot (TS1/TS2), color code (CC)**. All three must match the repeater or hotspot.
3. Listen — caller ID and name show in the main card.
4. PTT, wait a beat, talk, release.

Known open issue: a nearby DMR hotspot on simplex can be deaf even though repeaters and other modes work. If that happens, note color code, timeslot, and talkgroup.

### NXDN

1. Pick the NXDN channel.
2. Check the **RAN code** and **6.25 / 12.5 kHz** bandwidth.
3. NXDN does **not** use color code or timeslot. If a screen asks for those, stop — the channel setup is wrong.
4. Listen and transmit like DMR; caller shows in the main card.

### P25 Phase I

1. Pick the P25 channel and check the **NAC** code.
2. Phase I is receive **and** transmit, where you are licensed and authorized.
3. Caller shows in the main card.

### P25 Phase II

**Receive only.** The radio follows and listens, including trunked systems, but will not transmit Phase II. That is on purpose — do not try to defeat it.

### P25 trunk following

1. Pick the follow-all trunk channel (for example the Highlands or Polk channel).
2. The radio follows unencrypted talkgroups by itself; cards stay up while following.
3. Encrypted calls are skipped. The radio cannot and should not decode them.
4. Weak 800 MHz indoors is normal. Try near a window or outside before changing settings.

### YSF / M17 / D-STAR

1. Pick the channel set up for the mode.
2. Receive and transmit where the channel permits; caller shows in the main card.
3. IDs for these modes are set in the CPS. D-STAR uses the Radio Name.

### dPMR

1. Receive everywhere: pick the dPMR channel and listen; caller shows in the main card.
2. Transmit on **ham bands only**: 144–148, 222–225, 420–450, 902–928 MHz.
3. dPMR transmit on GMRS is blocked — it is not a legal GMRS mode. If PTT refuses on a GMRS frequency, that is the block working.

### APRS and SSTV

APRS is position beacons and a station list, plus the radar map — section 18. SSTV is picture decoding, receive only — section 20.

## 15. FM tones: Tone, Tone Squelch, DCS

Analog repeaters use tones to open them and to keep your speaker quiet:

- **Tone:** your radio sends a tone to open the repeater, but your speaker opens for any signal. When the repeater drops, you hear the cutoff crash.
- **Tone Squelch:** your radio sends the tone **and** only opens your speaker when the repeater sends the same tone back. The tail goes quiet instead of crashing. This is the setting to use on the Highlands repeaters.
- **DCS (DPL):** a digital code instead of a tone, same idea.

### Setting Tone Squelch, step by step

1. Open the channel's settings (or set it in the CPS).
2. Set **TX tone** to the repeater tone — for Highlands, 100.0.
3. Set **RX tone** to the **same** tone — 100.0.
4. Save and go back home.
5. Listen through a repeater drop. The tail should go quiet instead of crashing.

TX tone with RX set to None is plain Tone. There is no separate menu switch to find — TX tone plus matching RX tone **is** Tone Squelch.

## 16. Highlands County GMRS nets

Nets run **Tuesday and Thursday at 7:30 p.m.** and **Saturday at 12:00 noon** (mid day).

| Use | Repeater | Frequency | Tone |
|---|---|---|---|
| Primary | Sebring | 462.675 / 467.675 | PL 100.0 |
| Alternate 1 | Lake Placid (WRUP830) | 462.600 / 467.600 | PL 100.0 |
| Alternate 2 | Avon Park (WRKI349) | 462.650 / 467.650 | PL 100.0 |
| Alternate 3 | Sebring (WSIF806) | 462.700 / 467.700 | PL 100.0 |
| Contingency | Simplex | Channel 20 / 19 | — |
| Emergency | FRS Channel 1 · MURS 151.880 · W4HCA Avon Park 442.350 | — | PL 100.0 on W4HCA |

### Checking in, step by step

1. Be on the primary repeater a few minutes early. Battery, antenna, volume, right card selected.
2. Listen first. Wait for net control to call for check-ins.
3. Key up, wait a beat, give your call sign and first name, plus your status: Regular, Short Time, or Relay. Mobiles count too — say so.
4. Release PTT and listen for net control to acknowledge you.
5. If you are not heard on the primary, try an alternate repeater or ask for a relay.
6. Keep transmissions short during the net. Save long conversations for after.

Sean is net control for the Saturday noon net and reports to Net Manager Mike, WRZL701. On the air, Sean is first name only.

## 17. Tools: how to get in and out

Tools holds the extras: APRS, Spectrum, SSTV, Morse, RSSI graph, Frequency Scan, Tone search, and more.

1. Press **Menu**.
2. Pick **Tools** — or press **6** as the shortcut.
3. **Up / Down** move through the tool rows. The list is long; holding Down scrolls.
4. **OK** opens the highlighted tool.
5. **Back** goes back one level. From inside a tool, Back returns you to your channel.
6. **Hold Back** to jump straight home from anywhere.

Two safety rules that apply inside tools:

- Some tools **lock PTT** while open (Spectrum, SSTV, Frequency Scan). Pressing PTT does nothing. That protects you from keying a swept or wrong frequency.
- Some tools pause normal receive while open. Press Back and the radio returns to your exact original channel and mode, speaker back on.

## 18. Tools → APRS (including the radar map)

APRS stations send their position by radio. The APRS menu holds beacon settings, the station list, and the radar map.

### The APRS menu rows

Send, Auto, Freq, Power, Path, SSID, Interval, Smart, Via, KISS, **APRS map**, **Stations heard**, **Mute APRS audio**, **DMR destination**.

1. **Menu → Tools → APRS**.
2. Up / Down to the row you want, OK to open or change it.
3. **Mute APRS audio** toggles the packet noise on and off.
4. **Stations heard** lists stations the radio has decoded.
5. Back returns to Tools.

Beacon settings (Send, Auto, Interval, Path, SSID) control when and how the radio transmits your position. Change them one at a time, and only transmit APRS where you are licensed.

### APRS radar map, step by step

The map plots stations you have heard around you, like a radar screen. It is not a street map — there are no roads, because the radio has no internet and no room for map tiles.

1. **Menu → Tools → APRS → APRS map.** The row sits just above "Stations heard."
2. You are in the center, with rings at 5, 10, 25, and 50 miles (or km, per your distance units). Default view is 25.
3. Station dots show callsigns. **Green** means heard direct; **dim** means through a digipeater or pinned to the rim.
4. **Up / Down** pick a station. The bottom card shows its callsign, distance, bearing, and how long ago it was heard.
5. **OK** steps to a wider ring view; **hold OK** steps closer. (Confirm this direction on the radio — earlier notes had it the other way.)
6. **Back** leaves the map.
7. If the radio has no position of its own, the map centers on the first station heard with a position. If nothing has a position yet, you get rings and a "No position" note.

The map only receives and displays. It does not change your APRS transmit settings.

## 19. Tools → Spectrum

The spectrum display sweeps the receiver across a slice of band and draws how strong the signal is at each step, like a cheap spectrum analyzer. It is optional — it never replaces your home cards. Spectrum is the last row in Tools, just below RSSI graph.

### Using it, step by step

1. Tune to the channel or frequency you want to look around. The sweep centers on your current receive frequency.
2. **Menu → Tools → Spectrum** (scroll to the bottom of Tools).
3. Green bars show signal strength; a white line holds the peaks; the red marker is where you are reading. A waterfall history runs underneath. The bottom card shows marker frequency and strength, peak frequency, and "TX locked."
4. **Up / Down** move the red marker.
5. **OK** cycles the span: 100 kHz → 250 kHz → 500 kHz → 1 MHz → 2 MHz. It starts at 1 MHz. Changing span clears the peak line and waterfall.
6. **Hold OK** toggles peak hold on and off.
7. **Back** exits. The radio returns to your exact original channel and mode, speaker back on.

While Spectrum is open, normal receive pauses and the speaker is muted. **Transmit is locked** — PTT does nothing, so you can never key a swept frequency by accident.

## 20. Tools → SSTV (picture receive)

SSTV decodes slow-scan TV pictures: Martin 1/2, Scottie 1/2, and Robot 36, with VIS auto-detect. Receive only.

### Using it, step by step

1. Pick an **FM channel** where SSTV is being sent, single watch, not scanning, not transmitting. SSTV decodes on the channel as tuned — it does not retune for you.
2. **Menu → Tools → SSTV**.
3. The screen shows "Waiting for VIS." When a picture starts, it names the mode and line count and draws the picture line by line.
4. **OK** clears the picture and restarts the VIS hunt.
5. **Back** stops and returns to your channel. Nothing was taken over, so channel, mode, and speaker are as you left them.

### Caveats

- **PTT is locked** while the SSTV screen is open.
- **DMR voice pauses** while SSTV is open, and APRS/MDC receive stop too. Close SSTV to go back to normal listening.
- The picture is **not saved**. Leaving loses it — take a photo of the screen if you want to keep it.
- If SSTV refuses to open, it tells you why on screen: "Select an FM channel," "Stop scan/dual watch first," or "Stop transmitting first." Fix that and try again.

## 21. Tools → Morse

The Morse tool receives and sends CW, and can key FM Morse on a channel you pick.

### The rows

RX, Text, Source, Speed, Pitch, Key, CQ / Call / 73 preview rows, **Play message**, **TX channel**, **Send CQ (FM)**, Send Call, Send 73, Send message.

### Setting speed and pitch

1. **Menu → Tools → Morse**.
2. **Speed** defaults to 15 WPM (range 5–40). **Pitch** defaults to 650 Hz (range 400–1000).
3. Change one, listen, then change the next.

### Preview rows (safe — nothing transmits)

CQ / Call / 73 preview rows and Play message play Morse **locally** in the speaker so you can hear what would be sent. Use these first.

### TX channel, step by step

1. **Menu → Tools → Morse → TX channel**.
2. The screen says "Type channel, 0=Current, OK."
3. Type a channel number from 0 to 1024. **0 means your current channel.**
4. Press **OK** to save. OK with nothing typed keeps the saved value. **Back** cancels.
5. The row then shows "Current," or the number plus channel name. A dim "?" means that channel does not exist.

### Send rows — these transmit

**Send CQ (FM)**, Send Call, Send 73, and Send message **key the transmitter** and send FM Morse on the TX channel (or your current channel if TX channel is 0).

1. Check the TX channel row first. Confirm it is a frequency you are licensed to transmit on.
2. Listen first. Make sure the channel is clear.
3. Pick the send row and press OK.
4. If the TX channel does not exist, the radio refuses — "TX channel invalid; not sent" — and does not fall back to another channel.

## 22. Tools → RSSI graph

The RSSI graph draws your received signal strength over time on a fixed −150 to −30 dBm scale — the same scale Spectrum uses. It sits one Up press above Spectrum in Tools.

1. Tune to the channel you want to measure.
2. **Menu → Tools → RSSI graph**.
3. Read the current strength in dBm (for example −113). "-- dBm" means no measurement right now.
4. Watch the trace while you move the radio or antenna — this is how you find the spot where a weak signal comes up.
5. **Back** returns to Tools.

> What Up and OK change on this screen (time window, Auto) still needs an on-radio confirm — appendix.

## 23. Tools → Frequency Scan

Frequency Scan sweeps a range of frequencies listening for activity. It is receive-only: while it owns the receiver, PTT cannot key, and your saved channel and mode are restored when you stop.

1. **Menu → Tools → Frequency Scan**.
2. Set the range and step for the band you want to watch.
3. Let it sweep. When it stops on activity, note the frequency and mode.
4. **Back** stops the scan and returns you to your channel.

> The exact on-screen keys for setting range and step still need an on-radio confirm — appendix. Until then, treat this as listen-only exploring, and write down what the screen shows.

## 24. Tools → Tone search

Tone search listens to an FM signal and works out its CTCSS tone or DCS code — handy for a repeater whose tone you do not know. It sits above RSSI graph in Tools.

1. Tune to the FM repeater or simplex frequency and wait for a transmission.
2. **Menu → Tools → Tone search**. The screen shows "Search CTCSS."
3. While the other station transmits, the radio hunts and shows the tone or DCS code it finds.
4. Write the tone down, then set it on the channel (section 15: TX tone and RX tone the same for Tone Squelch).
5. **Back** leaves.

> How to save a found tone straight into a channel still needs an on-radio confirm — appendix.

## 25. Other Tools rows

These rows exist in Tools. Their existence is confirmed; exact screens still need a photo pass on the radio, so steps are kept short and honest.

- **Scan** — starts scanning (section 13).
- **Position** — your position. Sending position lives in Tools → APRS.
- **Roaming** — DMR roaming between repeaters. A ROAM chip shows on the home screen when it moves you.
- **Diagnostics** — radio health screens.
- **Battery** — battery detail beyond the top-bar icon.
- **Zone scan** — scan settings for zones; dwell is fast (about 50 ms FM, longer on digital) and the setting sticks.
- **RX past bands** — extends receive tuning (up to about 1120 MHz, nine-digit GHz VFO entry). **Off until you turn it on**, always receive-only. While it is off, GHz entry is refused.
- **VFO scan low / high** — saved bounds for VFO scanning.
- **NXDN trunk table** — appears in Tools on an NXDN channel; add a row, type a frequency, # deletes, with "Saved" / "Deleted" confirmations.

Not in the plain build, so do not go looking for them: Hotspot / USB net / SFR rows are hidden (the serial hotspot still works), and Satellite is not in the plain build.

## 26. Caller ID and last-heard

1. When a digital call comes in — DMR, NXDN, P25, YSF, M17, D-STAR, dPMR — the caller's **ID and name show big in the main card**, in every layout and Mr style.
2. The S-meter stays lower so it never covers the caller.
3. FM and AM have no caller ID: channel name plus "Receiving."
4. The radio keeps a **last-heard history**. The Trunk board layout shows last-heard rows on the home screen.
5. If the caller ever shows at the bottom instead of the main card, or TX shows gray instead of red, note the mode and style and take a photo — that is the old bug, not expected behavior.

> The menu path to open the full last-heard list still needs an on-radio confirm — appendix.

## 27. Everyday checks

Before a net, shift, or trip:

1. Battery charged, antenna snug.
2. Right zone and channel selected. In dual watch, right card selected.
3. Volume up enough to hear; keypad unlocked.
4. Mode and tone match the repeater — for Highlands nets, FM with PL 100.0 TX and RX.
5. Layout and style readable where you will be — check light styles in daylight.
6. A short radio check if you are unsure, then listen.

## 28. Troubleshooting, step by step

**No audio.**
1. Volume up. Squelch not set too tight.
2. Keypad unlocked.
3. Did you just leave Spectrum or SSTV? Press Back, change channel once and back.

**Repeater will not open.**
1. Check tone and offset. Highlands repeaters: PL 100.0 both ways.
2. Check you are on the right channel and card.
3. Try an alternate repeater — you may simply be too far away.

**Cutoff crash when the repeater drops.**
You are on plain Tone. Set RX tone to match TX tone for Tone Squelch (section 15).

**Caller at the bottom instead of the main card.**
Note the mode and style and take a photo. The caller belongs in the main card.

**TX gray instead of red.**
Note the style and take a photo. TX red is the rule in every Mr style.

**AUTO will not transmit.**
By design. AUTO is listen-only (section 12).

**PTT does nothing in a tool.**
Spectrum, SSTV, and Frequency Scan lock PTT while open. Press Back to your channel first.

**SSTV will not open.**
Read the on-screen reason: pick an FM channel, stop scan/dual watch, or stop transmitting, then try again (section 20).

**dPMR PTT refused on GMRS.**
By design — dPMR transmit is ham bands only (section 14).

**P25 trunk not holding indoors.**
Usually antenna and position, not settings. Try near a window or outside. Weak 800 MHz indoors is normal. Use the RSSI graph (section 22) to find the good spot.

**DMR hotspot not heard on simplex.**
Known open issue: repeaters and other modes work, but a nearby hotspot on DMR simplex can be deaf. Note color code, timeslot, and talkgroup.

**Keys do nothing.**
Keypad lock. It stays locked through power off and on.

**Menus feel slow.**
Note the channel — busy P25 trunk is the hardest case — and whether single presses lag or only holding Down.

## 29. Safety and legal notes

- Transmit only where you are licensed and allowed: GMRS needs a GMRS license, ham bands need a ham license, some frequencies are receive-only.
- P25 Phase II, AUTO, AM, and SSTV are receive-only. Do not try to defeat that.
- Encrypted systems stay encrypted. This radio does not decode them.
- Morse Send rows and APRS beaconing key the transmitter — check the frequency and your license first.
- Keep power and antenna sensible indoors and near other people.
- Never transmit with no antenna attached.

## 30. Appendix: steps still to confirm on the radio

These need one photo pass on the actual radio. Until then the manual does not guess:

1. Tools list top to bottom — exact visible order and row titles.
2. APRS submenu, Morse list, RSSI graph, Frequency Scan, and Tone search screens.
3. APRS map zoom direction: OK wider / hold OK closer, or the reverse.
4. RSSI graph Up / OK meaning (time window, Auto).
5. Frequency Scan range/step keys; Tone search save-to-channel.
6. Zone-change key sequence; dual-watch toggle and A/B select keys; scan start/stop keys; VFO entry/exit keys; keypad lock key.
7. Full last-heard list menu path.
8. On-radio proof for build #301: layouts, dPMR, SSTV decode, APRS map, Spectrum, About screen, AUTO, menu lag, TX red at idle.

---

*DM32 Radio User Manual, Expanded Edition — Baofeng DM-32UV with MR513, December 30, 2026, current to build #301. Radio use only; firmware flashing and CPS programming are covered in their own guides. 73 — Sean, WRUB513.*
