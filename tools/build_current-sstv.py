#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
# Copyright (c) 2026 lyra XE1POC
"""Build the DM-32UV firmware: RadioFoundry at a pinned public commit plus the patches in integration/current (the DM32
fork: mode row with AM, extended RX, digital monitor on P25/NXDN, AES-256 for P25/NXDN). Never opens a radio and never
fetches the AMBE codec.

    python3 tools/build_current.py [--tree build/current] [--cross PREFIX] [--jobs N]

The image is TREE/build/dm32/rfoundry_dm32.bin; package it with TREE/tools/release.py.
"""
import argparse
import hashlib
import os
import shutil
from pathlib import Path
import subprocess
import tempfile
import shlex

ROOT = Path(__file__).resolve().parents[1]
PIN = 'e89121e97a314f0ddd0475f848713ba10710d7db'
UPSTREAM = 'https://github.com/RadioFoundry/RadioFoundry.git'
PATCH_DIR = ROOT / 'integration/current'
VARIANT_DIR = ROOT / 'integration/variants'
RELEASE_VARIANTS = ('full', 'multimode', 'dmr-fm')
SIGNAL_MODULES = {'monitor-scan': 'MONITOR_SCAN', 'cw': 'CW'}
OPTIONAL_MODULES = {
	'aprs': 'APRS', 'dstar': 'DSTAR', 'm17': 'M17', 'mdc1200': 'MDC1200',
	'nxdn': 'NXDN', 'p25': 'P25', 'rssi-graph': 'RSSI_GRAPH', 'ysf': 'YSF',
	**SIGNAL_MODULES,
}
EXPERIMENTAL_MODULES = {'monitor-scan': 'MONITOR_SCAN', 'cw': 'CW', 'satellite': 'SATELLITE_TLE'}

# MR513 feature picker (Sean, Dec 28, 2026): named presets plus a custom
# on/off list, selected with --preset/--features (the feature-picker GitHub
# workflow). No --preset and no --features means the legacy plain build,
# byte-for-byte the old command line; firmware.yml is untouched by this.
# A picker build is still the plain full variant and one plain .bin: the
# feature CONFIG overrides are appended last on the make line so they win
# over the plain defaults above them (network off, Phase 2, D-STAR RAM
# trades), while the mode choices also feed the disabled-module logic in
# main() before prepare(), so patch groups (D-STAR, Phase 2) follow the
# same selection the CONFIGs describe. Displays with no CONFIG switch are
# patch-level: aprs-map/spectrum/pro-layout/dual-layout/trunk-layout and
# rx-tone-display are skipped by patch name (all landed in
# BATCH2_POST_COLOR_PATCHES, green #270 Pro / #272 Dual / #276 Trunk).
# The layout patches stack: Dual anchors on Pro, Trunk anchors on Dual,
# so dual-layout needs pro-layout and trunk-layout needs dual-layout.
# Invariants are not picker inputs and cannot be disabled here: the Mr
# cards, the About fork identity, TX red / RX green and the large menu are
# patch-level (card-home-ui.patch and friends) with no CONFIG switch in
# this mapping, asserted below. Caller history lives inside card-home too,
# so caller-history=off is refused instead of silently doing nothing.
PICKER_FEATURES = (
	'dmr', 'p25', 'nxdn', 'ysf', 'dstar', 'm17', 'dpmr', 'tetra', 'sstv',
	'aprs-map', 'spectrum', 'pro-layout', 'dual-layout', 'trunk-layout',
	'rx-tone-display', 'mdc1200', 'caller-history',
	'ip-gateway', 'kiss-tcp', 'mdns', 'tftp',
	'spanish', 'chinese',
)
# Feature -> CONFIG switches set to the same y/n, applied last. Features
# absent here are patch-level (see PICKER_PATCH_SKIPS) or planned.
PICKER_CONFIGS = {
	'dmr': ('DMR',), 'p25': ('P25', 'P25_TRUNK'), 'nxdn': ('NXDN',),
	'ysf': ('YSF',), 'dstar': ('DSTAR',), 'm17': ('M17',),
	'mdc1200': ('MDC1200',),
	'ip-gateway': ('DMR_IP_GATEWAY', 'NET_PPP'), 'kiss-tcp': ('NET_KISS',),
	'mdns': ('MDNS',), 'tftp': ('TFTP', 'TFTP_IDDB'),
	'spanish': ('LANG_ES',), 'chinese': ('LANG_ZH',),
}
# Feature -> stack patches skipped when the feature is off. The spectrum
# throttle (streamline 1b) anchors on spectrum code, so it is skipped with
# spectrum; a name not in the stack yet filters to nothing.
PICKER_PATCH_SKIPS = {
	'aprs-map': ('aprs-radar-map.patch',),
	'spectrum': ('spectrum-analyzer.patch', 'streamline-1b-spectrum-throttle.patch'),
	'pro-layout': ('displays-advanced-stage1-pro.patch',),
	'dual-layout': ('displays-advanced-stage2-dual.patch',),
	'trunk-layout': ('displays-advanced-stage3-trunk.patch',),
	'rx-tone-display': ('rx-tone-display.patch',),
	'dpmr': ('dpmr-rx-tx.patch',),
	'sstv': ('sstv-rx.patch',),
}
# Not built in the plain tree: selecting one is a clear error, never a
# silent no-op. TETRA exists upstream only as a separate variant.
# (Dual/trunk layouts shipped green #272/#276; dPMR RX+TX ham bands
# is patch-level dpmr-rx-tx.patch stacked after Trunk. TETRA stage 1
# plumbing (tetra-rx-stage1.patch, kind 12 parked) is in the plain
# stack after dPMR, but there is no RX engine yet, so the picker
# feature stays planned until stage 2 lands. SSTV receive is
# patch-level sstv-rx.patch, last in BATCH2: Tools screen only,
# receive/display only, no channel mode and no TX.)
PICKER_PLANNED = {
	'tetra': 'TETRA RX is a separate upstream variant, not in the plain MR513 stack',
}
# Staged: none left. Pro/Dual/Trunk/rx-tone all landed (#270/#272/#276);
# the staged-warning mechanism stays for the next staged feature.
PICKER_STAGED = ()
# Presets are on-lists; every other feature is off. No preset turns on
# anything mr513-full does not, so no preset can exceed the plain full
# image (#276: flash 855180/901120, RAM 202200/211456) by construction;
# the workflow size guard still checks every build. mr513-full mirrors
# the plain #276 build (network stack off, Spanish/Chinese off, all
# three advanced layouts + rx-tone in). DMR and APRS/FM are core in every preset:
# DMR is not an optional module in this tree (no --without dmr), so
# dmr=off is refused until a CONFIG_DMR=n build is proven.
PICKER_PRESETS = {
	'mr513-full': frozenset((
		'dmr', 'p25', 'nxdn', 'ysf', 'dstar', 'm17', 'dpmr', 'sstv',
		'aprs-map', 'spectrum', 'pro-layout', 'dual-layout', 'trunk-layout',
		'rx-tone-display', 'mdc1200', 'caller-history')),
	'lite': frozenset((
		'dmr', 'p25', 'nxdn', 'aprs-map',
		'rx-tone-display', 'mdc1200', 'caller-history')),
	'trunk-listener': frozenset((
		'dmr', 'p25', 'nxdn', 'dpmr', 'pro-layout', 'dual-layout', 'trunk-layout',
		'rx-tone-display', 'caller-history')),
	'digital-ham': frozenset((
		'dmr', 'p25', 'nxdn', 'ysf', 'dstar', 'm17', 'dpmr', 'sstv',
		'aprs-map', 'spectrum', 'pro-layout', 'dual-layout', 'trunk-layout',
		'rx-tone-display', 'caller-history')),
	'analog-aprs': frozenset((
		'dmr', 'sstv', 'aprs-map', 'spectrum',
		'rx-tone-display', 'mdc1200', 'caller-history')),
	'custom': None,
}
# Picker preset -> Makefile RFOUNDRY_PRESET. The Makefile only knows its
# own preset names (the release variants full/multimode/dmr-fm, plus
# custom for a hand-picked CONFIG set); picker-<name> is unknown to it
# and fails the build (feature-picker workflow run #1). mr513-full
# mirrors the plain full build exactly, so it maps to full; every other
# picker preset and custom is a subset CONFIG selection on the full
# variant, which is exactly what the legacy custom preset means. The
# picker name itself stays in the workflow artifact/log, not the make
# line. VARIANT is never set by the picker (plain full variant only).
PICKER_MAKE_PRESETS = {
	'mr513-full': 'full',
	'lite': 'custom',
	'trunk-listener': 'custom',
	'digital-ham': 'custom',
	'analog-aprs': 'custom',
	'custom': 'custom',
}


def picker_make_preset(name):
	"""Makefile RFOUNDRY_PRESET value for a picker preset name."""
	return PICKER_MAKE_PRESETS[name]


# The invariants have no picker input and no CONFIG in the mapping.
assert not {'cards', 'about', 'tx-red', 'rx-green', 'large-menu'} & set(PICKER_FEATURES)
assert not {'UI_COLOR', 'UI_KAWAII', 'UI_BUBBLES', 'UI_BUBBLE_FONT',
            'UI_SETTINGS', 'FONT_BIG', 'FONT_XL', 'FONT_AA'} & {
	name for names in PICKER_CONFIGS.values() for name in names}
assert all(set(on) <= set(PICKER_FEATURES)
           for on in PICKER_PRESETS.values() if on is not None)


def picker_resolve(preset, features_arg):
	"""Resolve --preset/--features to (preset name, {feature: bool}).

	None preset and no features is the legacy plain build: returns
	(None, None). Custom features start from mr513-full and apply the
	given name=on/off pairs, so a partial list is allowed on the command
	line; the workflow always sends every feature. Anything planned,
	gated or incompatible is a clear error before any patch applies.
	"""
	if preset is None and not features_arg:
		return None, None
	name = preset or 'custom'
	if name != 'custom' and features_arg:
		raise SystemExit('--features only applies with --preset custom; '
		                 'preset %s has a fixed feature list' % name)
	if name == 'custom':
		features = {f: f in PICKER_PRESETS['mr513-full'] for f in PICKER_FEATURES}
		for pair in (features_arg or '').split(','):
			pair = pair.strip()
			if not pair:
				continue
			key, sep, value = pair.partition('=')
			key, value = key.strip(), value.strip().lower()
			if not sep or key not in PICKER_FEATURES or value not in ('on', 'off', 'y', 'n', 'true', 'false'):
				raise SystemExit('bad --features entry %r: want name=on|off with name in %s'
				                 % (pair, ', '.join(PICKER_FEATURES)))
			features[key] = value in ('on', 'y', 'true')
	else:
		features = {f: f in PICKER_PRESETS[name] for f in PICKER_FEATURES}
	planned = [f for f in PICKER_PLANNED if features[f]]
	if planned:
		raise SystemExit('feature picker: not built yet, cannot select: %s'
		                 % '; '.join('%s (%s)' % (f, PICKER_PLANNED[f]) for f in planned))
	if not features['dmr']:
		raise SystemExit('feature picker: dmr=off is not supported yet: DMR is core in '
		                 'this tree (not an optional module, no --without dmr); '
		                 'every preset keeps it until a CONFIG_DMR=n build is proven')
	if features['dual-layout'] and not features['pro-layout']:
		raise SystemExit('feature picker: dual-layout=on needs pro-layout=on '
		                 '(the Dual patch stacks on the Pro patch)')
	if features['trunk-layout'] and not features['dual-layout']:
		raise SystemExit('feature picker: trunk-layout=on needs dual-layout=on '
		                 '(the Trunk patch stacks on the Dual patch)')
	if features['dpmr'] and not features['nxdn']:
		raise SystemExit('feature picker: dpmr=on needs nxdn=on '
		                 '(dPMR rides the NXDN engine)')
	if features['dpmr'] and not features['pro-layout']:
		raise SystemExit('feature picker: dpmr=on needs pro-layout=on '
		                 '(the dPMR patch stacks on the Pro patch)')
	if not features['caller-history']:
		raise SystemExit('feature picker: caller-history=off is not supported: caller/'
		                 'last-heard history is patch-level inside card-home-ui.patch '
		                 'and has no CONFIG switch to turn off')
	if features['dstar'] and not features['p25']:
		raise SystemExit('feature picker: dstar=on needs p25=on in this tree '
		                 '(the plain build drops D-STAR without P25); turn both on or both off')
	if features['m17'] and not (features['p25'] or features['nxdn'] or features['ysf']):
		raise SystemExit('feature picker: m17=on needs at least one of p25/nxdn/ysf on '
		                 '(the plain build drops M17 without them)')
	network = [f for f in ('kiss-tcp', 'mdns', 'tftp') if features[f]]
	if network and not features['ip-gateway']:
		raise SystemExit('feature picker: %s need ip-gateway=on (they ride the PPP/IP '
		                 'stack the plain build turns off); serial KISS/hotspot/CPS '
		                 'stay on either way' % ', '.join(network))
	return name, features


def picker_config_options(features):
	"""CONFIG overrides for the resolved features, in schema order."""
	options = []
	for feature in PICKER_FEATURES:
		for config in PICKER_CONFIGS.get(feature, ()):
			options.append('CONFIG_%s=%s' % (config, 'y' if features[feature] else 'n'))
	return tuple(options)


def picker_skip_patches(features):
	"""Stack patch names to skip for the features that are off."""
	if features is None:
		return frozenset()
	skips = {patch for feature, patches in PICKER_PATCH_SKIPS.items()
	         if not features[feature] for patch in patches}
	# Cascade: ram-reclaim2 anchors on APRS-map + spectrum code, so it
	# is skipped when either is off. (dstar-voice-tone's menu context
	# includes the Pro Home layout row, but it applies at -C1 without
	# Pro; see COLOR_PATCH_CONTEXT.)
	if not features['aprs-map'] or not features['spectrum']:
		skips.add('ram-reclaim2.patch')
	return frozenset(skips)

def dpmr_excluded(variant, p25_phase2, bench_tx, no_dstar_tx_eq, picker_features):
	"""dPMR rides the plain network-off image only (#285/#287).

	Every extra/network-on image overflowed with it: experimental
	Phase 2 (+12,888 B, #285), D-STAR TX EQ disabled (own tree,
	network off on the make line since #291; dPMR stays out),
	bench-tx and the reduced variants keep the network stack, and a
	picker build with the IP gateway on is network-on too. There is
	no CONFIG_DPMR (it rides CONFIG_NXDN), so exclusion is skipping
	dpmr-rx-tx.patch. Plain and picker network-off builds keep dPMR.
	"""
	if variant != 'full' or p25_phase2 or bench_tx or no_dstar_tx_eq:
		return True
	return picker_features is not None and picker_features['ip-gateway']


def sstv_excluded(variant, p25_phase2, bench_tx, no_dstar_tx_eq, picker_features):
	"""SSTV RX rides the plain network-off image only, like dPMR.

	Plain #298 free flash was 22,628 B / RAM 8,768 B; the SSTV patch
	(decoder + Tools screen, image in the lent codec window) is
	estimated inside that, but the extra/network-on images have no
	measured room for it: experimental Phase 2, D-STAR TX EQ disabled,
	bench-tx and the reduced variants (multimode/dmr-fm, which keep
	the network stack), and a picker build with the IP gateway on.
	There is no CONFIG_SSTV (it rides CONFIG_MONITOR_SCAN), so
	exclusion is skipping sstv-rx.patch. Plain and picker network-off
	builds keep SSTV where the preset selects it.
	"""
	if variant != 'full' or p25_phase2 or bench_tx or no_dstar_tx_eq:
		return True
	return picker_features is not None and picker_features['ip-gateway']


def picker_card_home_nodstar(data):
	"""card-home-ui.patch adapted to a tree without the D-STAR group.

	Three test hunks anchor on D-STAR lines a picker lite/trunk/analog
	build does not have: settingsTest.c's dstar_tx_eq check (the field
	itself is D-STAR-gated) and ui_sim.c's dlmode chain, whose dstar
	entry and comment dstar-quick-width adds. Drop those lines from the
	patch text and fix the hunk counts; every other hunk is untouched,
	so the cards/About/TX-red/RX-green/large-menu result is identical.
	Each anchor must match exactly as often as expected: if card-home
	changes shape this fails loudly instead of misapplying, and the
	anchors are updated with it. Plain full never takes this path.
	"""
	edits = (
		# settingsTest.c: context line for a field that does not exist here
		(b'@@ -185,7 +185,7 @@\n', b'@@ -185,6 +185,6 @@\n', 1),
		(b' \tCHECK(s.dstar_tx_eq == 2);\n', b'', 1),
		# ui_sim.c dlmode: the comment dstar-quick-width rewrites (two hunks)
		(b' \tif (strcmp(t, "dlmode") == 0 && arg != NULL) {\t// set the channel or VFO\'s radio mode\n',
		 b' \tif (strcmp(t, "dlmode") == 0 && arg != NULL) {\t// the debug link sets the mode (DMR_FIELDS): fm, dmr, p25, nxdn or ysf\n', 2),
		# ui_sim.c dlmode, first hunk: the dstar entry in the removed/added chain
		(b'@@ -4015,8 +4015,18 @@\n', b'@@ -4015,7 +4015,17 @@\n', 1),
		(b'-\t\t\tstrcmp(arg, "dstar") == 0 ? RADIO_MODE_DSTAR :\n', b'', 1),
		(b'+\t\t\tstrcmp(arg, "dstar") == 0 ? RADIO_MODE_DSTAR :\n', b'', 1),
		# ui_sim.c dlmode, second hunk: the dstar entry as context
		(b'@@ -4015,6 +4015,7 @@\n', b'@@ -4015,5 +4015,6 @@\n', 1),
		(b' \t\t\tstrcmp(arg, "dstar") == 0 ? RADIO_MODE_DSTAR :\n', b'', 1),
	)
	for old, new, count in edits:
		if data.count(old) != count:
			raise SystemExit('card-home-ui.patch changed shape: picker nodstar '
			                 'anchor %r found %d times, want %d; update '
			                 'picker_card_home_nodstar with it'
			                 % (old, data.count(old), count))
		data = data.replace(old, new)
	return data


# mic-gain-1-20.patch nodstar edits (see picker_mic_gain_nodstar).
PICKER_MIC_GAIN_NODSTAR_EDITS = (
	# ui_svc_storage.c: context after the mic case is the D-STAR TX EQ case
	(b' #if CONFIG_DSTAR_TX_EQ\n \tcase UI_SET_DSTAR_TX_EQ:\n \t\tsettings_read(&st);\n',
     b' #if CONFIG_DIGITAL_RX_TRIM\n \tcase UI_SET_DIGITAL_BASS:\n \tcase UI_SET_DIGITAL_TREBLE:\n', 1),
	# dstarTxEqTest.c does not exist without the D-STAR group: drop its section
	(b'''diff --git a/tests/host/dstarTxEqTest.c b/tests/host/dstarTxEqTest.c
--- a/tests/host/dstarTxEqTest.c
+++ b/tests/host/dstarTxEqTest.c
@@ -97,7 +97,7 @@
 \t\t\t}
 \t\t\tdstar_tx_eq_process(&eq, in, out, BLOCK);
 \t\t\tCHECK(eq.low_q8 >= -8388608 && eq.low_q8 <= 8388352);
-\t\t\tuint16_t requested = dstar_tx_eq_compensate_gain((uint16_t)(2u * mic_gain_step_q8(10)));
+\t\t\tuint16_t requested = dstar_tx_eq_compensate_gain((uint16_t)(2u * mic_gain_step_q8(20)));
 \t\t\tuint16_t gain = mic_gain_limit_q8(out, BLOCK, requested);
 \t\t\tlimited |= gain < requested;
 \t\t\tfor (unsigned i = 0; i < BLOCK; i++) {
''', b'', 1),
	# radioCoreTest.c: the 5-to-10 energy test is D-STAR-gated, absent here
	(b'''@@ -13727,7 +13727,7 @@
 \tui_svc_apply(UI_SET_MIC_AGC, 0);
 \tCHECK(ui_svc_setting_set(UI_SET_MIC_GAIN, saved_ui_gain));
 \tradio_set_mic_gain(saved_gain);
-\t// The 5-to-10 change boosts decoded energy, subject to the input peak limiter and AMBE quantization.
+\t// The 10-to-20 change boosts decoded energy, subject to the input peak limiter and AMBE quantization.
 \tCHECK(energy[0] > 0 && energy[1] > 6 * energy[0] && energy[1] < 16 * energy[0]);
 \tCHECK(energy[2] > 12 * energy[1] && energy[2] < 50 * energy[1]);
 \tCHECK(energy[3] * 100 > energy[2] * 90 && energy[3] * 100 < energy[2] * 110);
''', b'', 1),
	# uiFlowTest.c: context after the mic-gain flow is the D-STAR tone flows
	(b''' #if CONFIG_DSTAR_TX_EQ
 \t{ "S D-STAR tone defaults to Normal", "", "ok 7 3 up", "focus=D-STAR_TX_tone shows=Normal", 4, false },
 \t{ "S D-STAR tone low cut", "ok 7 3 up", "ok", "focus=D-STAR_TX_tone shows=Low_cut", 1, false },
''',
     b''' \t{ "S message tone", "", "msg:9991234,Hi", "beep=2", 0, false },
 \t// The own DMR ID (Settings > My radio, set76, the codeplug's): digits type it, OK saves, BACK takes the last digit
 \t// back and with none typed leaves it; 0 is refused
''', 1),
	(b'@@ -398,8 +398,11 @@\n', b'@@ -398,6 +398,9 @@\n', 1),
	(b' A board can add D-STAR preamp gain to compensate for quiet microphone PCM. The peak limiter bounds the combined\n'
     b' gain as one linear scale for the frame before AMBE encoding.\n', b'', 1),
	(b"""@@ -407,13 +410,15 @@
 
 | Board | FM | DMR |
 |---|---|---|
-| with `hal_radio_t.mic_gain` (HR_C7000 boards) | the board's FM level for the channel bandwidth plus (step - 5) x 2 dB, written into the modem's mic gain at each FM transmit start | the board's DMR level plus the same offset, at each DMR entry and DMR transmit start; the samples to the vocoder are not scaled |
+| with `hal_radio_t.mic_gain` (HR_C7000 boards) | the board's FM level for the channel bandwidth plus (step - 10) dB, written into the modem's mic gain at each FM transmit start | the board's DMR level plus the same offset, at each DMR entry and DMR transmit start; the samples to the vocoder are not scaled |
 | without it (including the DM-32UV) | not changed | the mic samples are scaled before the vocoder (`ambeVoiceSetMicGain`); positive gain is capped by the peak of each PCM block |
 
 The board only stores the offset in the hook; a change takes effect at the next transmission. On an HR_C7000 radio
 the register is clamped to 0-42 dB (`hrc7000_mic_db`). The VOX meter reads the same codec ADC, so on these radios
 the mic gain also moves the VOX level. On boards without a microphone gain hook, D-STAR uses the saved manual level
-even when the DMR vocoder uses AGC. Step 5 passes the original PCM and positive gain is limited by each block's peak.
+even when the DMR vocoder uses AGC, as do P25 and M17 on their own voice paths; NXDN and YSF share the
+DMR vocoder path, so its AGC evens their level at the unity step. Step 10 passes the original PCM and
+positive gain is limited by each block's peak.
 Without `CONFIG_DMR` and without the hook the row is dimmed.
 
 #### D-STAR transmit tone (CONFIG_DSTAR_TX_EQ)
""",
     b"""@@ -410,11 +410,14 @@
 
 | Board | FM | DMR |
 |---|---|---|
-| with `hal_radio_t.mic_gain` (HR_C7000 boards) | the board's FM level for the channel bandwidth plus (step - 5) x 2 dB, written into the modem's mic gain at each FM transmit start | the board's DMR level plus the same offset, at each DMR entry and DMR transmit start; the samples to the vocoder are not scaled |
+| with `hal_radio_t.mic_gain` (HR_C7000 boards) | the board's FM level for the channel bandwidth plus (step - 10) dB, written into the modem's mic gain at each FM transmit start | the board's DMR level plus the same offset, at each DMR entry and DMR transmit start; the samples to the vocoder are not scaled |
 | without it | not changed | the mic samples are scaled before the vocoder (`ambeVoiceSetMicGain`, with saturation) |
 
 The board only stores the offset in the hook; a change takes effect at the next transmission. On an HR_C7000 radio
 the register is clamped to 0-42 dB (`hrc7000_mic_db`). The VOX meter reads the same codec ADC, so on these radios
-the mic gain also moves the VOX level. Without `CONFIG_DMR` and without the hook the row is dimmed.
+the mic gain also moves the VOX level. On boards without a microphone gain hook, P25 and M17 keep the saved
+manual level even when the DMR vocoder uses AGC; NXDN and YSF share the DMR vocoder path, so its AGC evens
+their level at the unity step. Step 10 passes the original PCM and positive gain is limited by each block's
+peak. Without `CONFIG_DMR` and without the hook the row is dimmed.
 
 ### 3.7 DTMF transmit (CONFIG_DTMF)
""", 1),
	(b"""-| Mic gain | 0 to 10 | 5 | Microphone level, 2 dB a step. 5 is the radio's normal level. Sets DMR and D-STAR transmit audio, and FM on radios that set the level in their microphone path ([Radio reference](23-radios.md)). In DMR and D-STAR, positive software gain is limited by each block's peak. On radios with software mic gain, D-STAR keeps the manual level even while DMR uses AGC | Works (DMR); D-STAR checked in simulation; FM not checked on air |
+| Mic gain | 1 to 20 | 10 | Microphone level, about 1 dB a step. 10 is the radio's normal level. A level saved by older firmware (0 to 10, 5 normal) is carried over at the same gain. Sets DMR and D-STAR transmit audio, and FM on radios that set the level in their microphone path ([Radio reference](23-radios.md)). In DMR and D-STAR, positive software gain is limited by each block's peak. On radios with software mic gain, D-STAR keeps the manual level even while DMR uses AGC | Works (DMR); D-STAR checked in simulation; FM not checked on air |
 | Mic AGC | On, Off | Off | Evens out your level on DMR. While it is on, DMR uses the board's base level and the vocoder controls gain. Dimmed on radios whose voice codec can't do it | Needs an on-air check (DMR) |
 | Mic noise reduction | On, Off | On | Reduces steady background noise (fans, engines, wind) in what you send on DMR, also between words. Turn it off if a steady sound you want heard is cut. Dimmed on radios whose voice codec can't do it | Needs an on-air check (DMR) |
 | D-STAR TX tone | Normal, Low cut, Bright | Normal | Changes the tone of your transmitted D-STAR voice. Low cut reduces bass; Bright reduces it further for clearer presence. Normal keeps the original sound. Compare with the receiving station and choose your preferred setting; Mic gain still controls level. Saved across restart and applied at the next PTT. Available when D-STAR TX EQ is built in | Checked in simulation; comparison with physical receivers pending |
""",
     b"""-| Mic gain | 0 to 10 | 5 | Microphone level, 2 dB a step. 5 is the radio's normal level. Sets DMR, and FM on the radios that set the level in their microphone path ([Radio reference](23-radios.md)). A change counts from the next transmission. Shows "AGC" and can't be changed while Mic AGC is on | Works (DMR); FM not checked on air |
+| Mic gain | 1 to 20 | 10 | Microphone level, about 1 dB a step. 10 is the radio's normal level. A level saved by older firmware (0 to 10, 5 normal) is carried over at the same gain. Sets DMR, and FM on the radios that set the level in their microphone path ([Radio reference](23-radios.md)). A change counts from the next transmission. Shows "AGC" and can't be changed while Mic AGC is on | Works (DMR); FM not checked on air |
 | Mic AGC | On, Off | Off | Evens out your level on DMR: a quiet voice is raised and a loud one lowered, so you don't need to set Mic gain. While it's on, Mic gain stays at 5. Dimmed on radios whose voice codec can't do it | Needs an on-air check (DMR) |
 | Mic noise reduction | On, Off | On | Reduces steady background noise (fans, engines, wind) in what you send on DMR, also between words. Turn it off if a steady sound you want heard is cut. Dimmed on radios whose voice codec can't do it | Needs an on-air check (DMR) |
 | Monitor by default | On, Off | Off | Digital monitor (DMR: every talkgroup, promiscuous) goes on each time you select a DMR channel, and applies at digital stops during a zone scan, even when starting on FM. Changing the setting during a zone scan takes effect immediately. **Back** on Home turns it off until the next channel | Works |
""", 1),
	)


def picker_mic_gain_nodstar(data):
	"""mic-gain-1-20.patch adapted to a tree without the D-STAR group.

	Same class as picker_card_home_nodstar: the ui_svc_storage context
	is the D-STAR TX EQ case, dstarTxEqTest.c and the radioCoreTest
	energy test do not exist, the uiFlowTest context is the D-STAR tone
	flows, and the two docs hunks anchor on D-STAR text. Drop or
	re-anchor those hunks; the mic 1-20 code result is identical.
	Anchors must match exactly or this fails loudly.
	"""
	for old, new, count in PICKER_MIC_GAIN_NODSTAR_EDITS:
		if data.count(old) != count:
			raise SystemExit('mic-gain-1-20.patch changed shape: picker nodstar '
			                 'anchor %r found %d times, want %d; update '
			                 'picker_mic_gain_nodstar with it'
			                 % (old, data.count(old), count))
		data = data.replace(old, new)
	return data

def picker_tetra_nodstar(data):
	"""tetra-rx-stage1.patch adapted to a tree without the D-STAR group.

	Same class as picker_card_home_nodstar: the patch anchors on rows
	only the D-STAR group adds (dstar-channels.patch: the
	CODEPLUG_RUNS_DSTAR block and X(9, DSTAR) row in codeplug_modes.h,
	the kind 9 rows in channel-modes.md and modes.js;
	dstar-hotspot-routing.patch: csv.js's D-STAR mode lines and its
	allowed-values string), so picker lite/trunk/analog, custom
	dstar=off and the reduced variants would fail to apply it.
	Re-anchor on the nodstar neighbors: the TETRA define follows the
	M17 block, kind 12 appends after the NXDN-S row (X(8) / id 8,
	gaining the continuation backslash X(9) carried), the doc row
	still follows AUTO (whose row auto-digital-nodstar.patch words
	shorter), and the csv allowed list ends at YSF before TETRA. dPMR on or off changes none of these anchors (its kind 10
	rows predate dpmr-rx-tx.patch and are not anchored on), so one
	transform covers lite (dPMR off), trunk-listener (dPMR on),
	analog-aprs and multimode/dmr-fm. The kind 12 result is
	identical; check_modes.py still sees the same rows in all three
	registries, just without kind 9. Anchors must match exactly or
	this fails loudly. Plain full never takes this path.
	"""
	edits = (
		# codeplug_modes.h: no CODEPLUG_RUNS_DSTAR block; the TETRA
		# define follows the M17 block's #endif instead
		(b'@@ -57,6 +57,12 @@ bool radio_dstar_fits(void);\n'
		 b' #define CODEPLUG_RUNS_DSTAR\t0\n',
		 b'@@ -50,5 +50,11 @@ bool radio_m17_fits(void);\n', 1),
		# codeplug_modes.h: X(8) is the last kind row and carries no
		# continuation backslash until kind 12 follows it
		(b'@@ -69,7 +75,8 @@ bool radio_dstar_fits(void);\n',
		 b'@@ -61,6 +67,7 @@ bool radio_m17_fits(void);\n', 1),
		(b' \tX(8, NXDN_SCRAMBLER, "NXDN-S", CONFIG_NXDN_SCRAMBLER && CODEPLUG_RUNS_NXDN)\t/* conventional NXDN, 15-bit voice scrambler */ \\\n'
		 b'-\tX(9, DSTAR, "D-STAR", CODEPLUG_RUNS_DSTAR)\t/* D-STAR DV simplex */\n'
		 b'+\tX(9, DSTAR, "D-STAR", CODEPLUG_RUNS_DSTAR)\t/* D-STAR DV simplex */ \\\n',
		 b'-\tX(8, NXDN_SCRAMBLER, "NXDN-S", CONFIG_NXDN_SCRAMBLER && CODEPLUG_RUNS_NXDN)\t/* conventional NXDN, 15-bit voice scrambler */\n'
		 b'+\tX(8, NXDN_SCRAMBLER, "NXDN-S", CONFIG_NXDN_SCRAMBLER && CODEPLUG_RUNS_NXDN)\t/* conventional NXDN, 15-bit voice scrambler */ \\\n', 1),
		# channel-modes.md: no kind 9 row between NXDN-S and AUTO, and
		# auto-digital-nodstar.patch words the AUTO row shorter
		(b'@@ -158,6 +158,7 @@', b'@@ -158,5 +158,6 @@', 1),
		(b' | 9 | D-STAR DV | D-STAR | `CONFIG_DSTAR` and a board whose air interface and audio support DV | Optional 24-byte block with URCALL, RPT1 and RPT2, eight space-padded ASCII bytes each. The radio name is the source. An empty block gives CQCQCQ and direct routing. Blank repeater fields select direct routing. |\n',
		 b'', 1),
		(b' | 11 | Automatic digital reception | AUTO | `CONFIG_MONITOR_SCAN` and a receiver with an RX-only interlock | No parameter block. The frequency comes from the base record, which is always receive-only. |\n',
		 b' | 11 | Automatic digital reception | AUTO | `CONFIG_MONITOR_SCAN` and a receiver with an RX-only interlock | Receive-only base record. |\n', 1),
		# modes.js: no id 9 row; kind 12 follows id 8
		(b'@@ -31,6 +31,10 @@ export const KINDS = [\n',
		 b'@@ -30,5 +30,9 @@ export const KINDS = [\n', 1),
		(b' \t{ id: 9, token: "DSTAR", short: "D-STAR", feature: "DSTAR", module: dstarKind },\n',
		 b'', 1),
		# csv.js asChannelMode: no D-STAR mode line after YSF
		(b'@@ -181,6 +181,7 @@', b'@@ -180,5 +180,6 @@', 1),
		(b' \tif (v === "d star" || v === "dstar") return { kind: dstarKind.id };\n',
		 b'', 1),
		# csv.js: the allowed list ends at YSF, and channelModeText
		# has no D-STAR line after YSF
		(b'@@ -189,10 +190,11 @@', b'@@ -187,9 +188,10 @@', 1),
		(b'-\tthrow new Bad("bad_value", { value: s.trim(), allowed: "FM, DMR, NXDN 4800, NXDN 9600, NXDN Scrambler, YSF, D-STAR" });\n'
		 b'+\tthrow new Bad("bad_value", { value: s.trim(), allowed: "FM, DMR, NXDN 4800, NXDN 9600, NXDN Scrambler, YSF, D-STAR, TETRA" });\n',
		 b'-\tthrow new Bad("bad_value", { value: s.trim(), allowed: "FM, DMR, NXDN 4800, NXDN 9600, NXDN Scrambler, YSF" });\n'
		 b'+\tthrow new Bad("bad_value", { value: s.trim(), allowed: "FM, DMR, NXDN 4800, NXDN 9600, NXDN Scrambler, YSF, TETRA" });\n', 1),
		(b' \tif (r.kind === dstarKind.id) return "D-STAR";\n', b'', 1),
		# csv.js setRxOnly: the early-return guard names no D-STAR kind
		(b'@@ -219,8 +221,8 @@', b'@@ -216,8 +218,8 @@', 1),
		(b' \tif ((r.kind === YSF_KIND || r.kind === SCRAMBLER_KIND || r.kind === dstarKind.id) && !s.trim()) return;\n',
		 b' \tif ((r.kind === YSF_KIND || r.kind === SCRAMBLER_KIND) && !s.trim()) return;\n', 1),
	)
	for old, new, count in edits:
		if data.count(old) != count:
			raise SystemExit('tetra-rx-stage1.patch changed shape: picker nodstar '
			                 'anchor %r found %d times, want %d; update '
			                 'picker_tetra_nodstar with it'
			                 % (old, data.count(old), count))
		data = data.replace(old, new)
	return data


# Color-stack patches adapted at apply time when the D-STAR group is
# skipped (picker lite/trunk/analog/custom with dstar=off, and the
# reduced variants).
PICKER_NODSTAR_TRANSFORMS = {
	'card-home-ui.patch': picker_card_home_nodstar,
	'mic-gain-1-20.patch': picker_mic_gain_nodstar,
	'tetra-rx-stage1.patch': picker_tetra_nodstar,
}

def picker_card_home_nophase2(data):
	"""card-home-ui.patch adapted to a tree without p25-phase2.patch.

	Phase 2 is off for picker analog-aprs / custom p25=off (and the
	legacy reduced variants / --without p25). One radio_p25.c hunk
	inserts the 6 s voice_lost_ms dwell after trunk_params(), with
	context lines (tdma_rx/tdma_tx/tdma_cc) that only p25-phase2.patch
	adds; without it trunk_params() is followed directly by the ttx
	line. Re-anchor on those two lines; the dwell insertion itself is
	unchanged (voice_lost_ms is a base p25_follow field, not Phase 2).
	The anchor must match exactly or this fails loudly. Plain full
	(Phase 2 on) never takes this path.
	"""
	old = (b'@@ -857,8 +857,15 @@ bool radio_p25_begin(const channel_t *ch, uint16_t number, uint32_t own_id)\n')
	new = (b'@@ -857,2 +857,9 @@ bool radio_p25_begin(const channel_t *ch, uint16_t number, uint32_t own_id)\n')
	if data.count(old) != 1:
		raise SystemExit('card-home-ui.patch changed shape: picker nophase2 '
		                 'anchor %r found %d times, want 1; update '
		                 'picker_card_home_nophase2 with it'
		                 % (old, data.count(old)))
	data = data.replace(old, new)
	old = (b' \t\tmem->trunk.cfg.tdma_rx = tdma;\n'
	       b' \t\tconst hal_tdma_tx_t *tx = tdma && bb->now_us ? bb->tdma_tx : NULL;\n'
	       b' \t\tmem->trunk.cfg.tdma_tx = tx && tx->open && tx->space && tx->submit && tx->close &&\n'
	       b' \t\t\t\t\t (!tx->available || tx->available()) &&\n'
	       b' \t\t\t\t\t !ch->rx_only && ch->kind == CODEPLUG_KIND_P25_TRUNK;\n'
	       b' \t\tmem->trunk.cfg.tdma_cc = tdma;\n')
	if data.count(old) != 1:
		raise SystemExit('card-home-ui.patch changed shape: picker nophase2 '
		                 'tdma context found %d times, want 1; update '
		                 'picker_card_home_nophase2 with it' % data.count(old))
	return data.replace(old, b'')


def picker_nxdn_idle_nophase2(data):
	"""nxdn-state-idle-fix.patch adapted to a tree without Phase 2.

	Same phase2-off class as picker_card_home_nophase2: the air_tick
	hunk's context is the CONFIG_P25_TRUNK / radio_p25_tdma_failed()
	block p25-phase2.patch inserts right after the AIR_TX_DONE line.
	Without Phase 2 that line is followed directly by the air_keyed
	check, so re-anchor on it; the DONE-or-IDLE change is identical.
	The anchor must match exactly or this fails loudly.
	"""
	old = b'@@ -11665,4 +11671,4 @@ static void air_tick(radio_sm_t *sm, uint32_t now_ms)\n'
	if data.count(old) != 1:
		raise SystemExit('nxdn-state-idle-fix.patch changed shape: picker '
		                 'nophase2 hunk header found %d times, want 1; update '
		                 'picker_nxdn_idle_nophase2 with it' % data.count(old))
	data = data.replace(old, b'@@ -11665,2 +11671,2 @@ static void air_tick(radio_sm_t *sm, uint32_t now_ms)\n')
	old = (b' #if CONFIG_P25_TRUNK\n'
	       b' \t\tbool failed = sm->view.ch.mode == RADIO_MODE_P25 && radio_p25_tdma_failed();\n'
	       b' #endif\n')
	if data.count(old) != 1:
		raise SystemExit('nxdn-state-idle-fix.patch changed shape: picker '
		                 'nophase2 anchor found %d times, want 1; update '
		                 'picker_nxdn_idle_nophase2 with it' % data.count(old))
	return data.replace(old, b' \t\tif (sm->air_keyed) {\n')


# Color-stack patches adapted at apply time when p25-phase2.patch is
# not in the stack (picker analog-aprs / custom p25=off; legacy reduced
# variants / --without p25). Plain full (Phase 2 on) never takes these.
PICKER_NOPHASE2_TRANSFORMS = {
	'card-home-ui.patch': picker_card_home_nophase2,
	'nxdn-state-idle-fix.patch': picker_nxdn_idle_nophase2,
}

def picker_spectrum_no_aprs_map(data):
	"""spectrum-analyzer.patch adapted to a tree without the APRS map.

	Five hunks anchor on APRS-map lines: the SCR_APRS_MAP enum entry,
	its screen-table row, and the aprsMapTest Makefile lines. Re-anchor
	on the APRS sonde/aprsTest neighbors; the spectrum result is
	identical. Anchors must match exactly or this fails loudly.
	"""
	edits = (
		(b'-\tSCR_NEARBY_REPEATERS, SCR_APRS_FRAME, SCR_APRS_SCOPE, SCR_APRS_SONDE, SCR_APRS_MAP,\n'
		 b'+\tSCR_NEARBY_REPEATERS, SCR_APRS_FRAME, SCR_APRS_SCOPE, SCR_APRS_SONDE, SCR_APRS_MAP, SCR_SPECTRUM,\n',
		 b'-\tSCR_NEARBY_REPEATERS, SCR_APRS_FRAME, SCR_APRS_SCOPE, SCR_APRS_SONDE,\n'
		 b'+\tSCR_NEARBY_REPEATERS, SCR_APRS_FRAME, SCR_APRS_SCOPE, SCR_APRS_SONDE, SCR_SPECTRUM,\n', 1),
		(b' \t[SCR_APRS_MAP] = &ui_aprs_map_screen,\n',
		 b' \t[SCR_APRS_SONDE] = &ui_aprs_sonde_screen,\n', 1),
		(b'-TESTS   += aprsTest aprsMapTest\n+TESTS   += aprsTest aprsMapTest spectrumTest\n',
		 b'-TESTS   += aprsTest\n+TESTS   += aprsTest spectrumTest\n', 1),
		(b' # APRS radar map math (projection, zoom, bearing, clamps, selection)\n'
		 b' aprsMapTest: aprsMapTest.c $(CORE)/ui/aprs_map.h\n'
		 b' \t$(CC) $(CFLAGS) -o $@ aprsMapTest.c\n',
		 b' aprsTest: aprsTest.c $(APRSLIB) $(NMEALIB) $(wildcard $(CORE)/aprs/*.h)\n'
		 b' \t$(CC) $(CFLAGS) -o $@ aprsTest.c $(APRSLIB) $(NMEALIB) -lm\n'
		 b' \n', 1),
		(b'@@ -344,3 +344,4 @@\n \t./aprsTest\n \t./aprsMapTest\n',
		 b'@@ -344,2 +344,3 @@\n \t./aprsTest\n', 1),
	)
	for old, new, count in edits:
		if data.count(old) != count:
			raise SystemExit('spectrum-analyzer.patch changed shape: picker '
			                 'no-aprs-map anchor %r found %d times, want %d; '
			                 'update picker_spectrum_no_aprs_map with it'
			                 % (old, data.count(old), count))
		data = data.replace(old, new)
	return data


def picker_dpmr_no_dual(data):
	"""dpmr-rx-tx.patch adapted to a tree without the Dual layout.

	One card_home.inc hunk labels the mode in dual_home(), which only
	the Dual patch adds; without Dual there is nothing to label, so
	drop that hunk. Every other dPMR hunk is untouched. The anchor
	must match exactly or this fails loudly.
	"""
	old = (b'@@ -1085,11 +1085,11 @@ static __attribute__((noinline)) bool dual_home(const radio_view_t *v, const ui_\n'
	       b' \t\t\tif (p->target[0])\n'
	       b' \t\t\t\tsb_str(&b, p->target);\n'
	       b' \t\t\telse if (p->vfo)\n'
	       b'-\t\t\t\tsb_str(&b, p->am ? "AM" : ui_mode_name(p->mode));\n'
	       b'+\t\t\t\tsb_str(&b, p->am ? "AM" : p->dpmr ? "dPMR" : ui_mode_name(p->mode));\n'
	       b' \t\t\telse if (!s->home_no_zone && p->zone[0])\n'
	       b' \t\t\t\tsb_str(&b, p->zone);\n'
	       b' \t\t\telse\n'
	       b'-\t\t\t\tsb_str(&b, p->am ? "AM" : ui_mode_name(p->mode));\n'
	       b'+\t\t\t\tsb_str(&b, p->am ? "AM" : p->dpmr ? "dPMR" : ui_mode_name(p->mode));\n'
	       b' \t\t\tcu_upper(frame->up, sizeof frame->up, frame->l1);\n'
	       b' \t\t\tmain = frame->up;\n'
	       b' \t\t\tif (tx)\n')
	if data.count(old) != 1:
		raise SystemExit('dpmr-rx-tx.patch changed shape: picker no-dual '
		                 'anchor found %d times, want 1; update '
		                 'picker_dpmr_no_dual with it' % data.count(old))
	return data.replace(old, b'')


def picker_sstv_no_spectrum_aprs(skip_patches):
	"""sstv-rx.patch adapted to a tree without spectrum and/or APRS map.

	The SSTV code anchors on monitor-scan/CW/MDC neighbors, but a few
	hunks carry spectrum/APRS-map lines as diff context (the spectrum
	PTT-lock lines in key_rf/tx_check, the Tools enum/tool_shown, the
	radio.h spectrum include/view/decl, the radio_task spectrum post,
	and the host Makefile spectrum/aprsMap test lines). Re-anchor
	those context lines on the neighbors a spectrum/aprs-off tree
	actually has; the SSTV result is identical. Anchors must match
	exactly or this fails loudly. Plain full never takes this path.
	"""
	spectrum_off = 'spectrum-analyzer.patch' in skip_patches
	aprs_off = 'aprs-radar-map.patch' in skip_patches
	def transform(data):
		edits = []
		if spectrum_off:
			edits += [
				# radio.h: no spectrum include before the SSTV view
				(b'@@ -460,6 +460,25 @@ typedef struct {\n \n #include "radio/spectrum.h"\n \n',
				 b'@@ -460,5 +460,24 @@ typedef struct {\n #include "radio/monitor_cw.h"\n \n', 1),
				# radio.h: no spectrum view field after the SSTV field
				(b'@@ -510,6 +529,7 @@ typedef struct {\n', b'@@ -510,4 +529,5 @@ typedef struct {\n', 1),
				(b' \tradio_spectrum_view_t spectrum;\n \n', b'', 1),
				# radio.h: no spectrum decl after the SSTV decls
				(b'@@ -733,6 +753,13 @@ bool radio_req_monitor_scan_start(uint32_t lo_hz, uint32_t hi_hz, uint32_t step_\n',
				 b'@@ -733,4 +753,11 @@ bool radio_req_monitor_scan_start(uint32_t lo_hz, uint32_t hi_hz, uint32_t step_\n', 1),
				(b' // Spectrum sweep: arg 0..SPECTRUM_SPANS-1 starts (centre = tuned RX) or\n'
				 b' // changes span; arg < 0 stops and restores the channel it took over.\n'
				 b' void radio_req_spectrum(int32_t arg);\n',
				 b' #endif\n', 1),
				# radio_sm.c key_rf/tx_check PTT-lock context (2 hunks)
				(b' \tif (mc_session_tx_blocked(&sm->monitor_session) || sm->spectrum_active)\n',
				 b' \tif (mc_session_tx_blocked(&sm->monitor_session))\n', 2),
				# radio_sm.h: no RREQ_SPECTRUM after RREQ_SSTV
				(b'@@ -229,6 +230,7 @@ typedef enum {\n', b'@@ -229,4 +230,5 @@ typedef enum {\n', 1),
				(b' \tRREQ_SPECTRUM,\t\t// arg: span index to start/change, < 0 stop/restore\n \n', b'', 1),
				# radio_task.c: no spectrum post after the SSTV post
				(b'@@ -898,6 +898,7 @@ bool radio_req_monitor_scan_list(const uint32_t *hz, uint8_t count, uint16_t mas\n', b'@@ -898,4 +898,5 @@ bool radio_req_monitor_scan_list(const uint32_t *hz, uint8_t count, uint16_t mas\n', 1),
				(b' void radio_req_spectrum(int32_t arg) { post(RREQ_SPECTRUM, arg, pdMS_TO_TICKS(50)); }\n \n',
				 b'', 1),
				# ui_menus.c Tools enum: no T_SPECTRUM
				(b'        T_SATELLITE, T_NXDN_CHMAP, T_SPECTRUM, T_COUNT };\n',
				 b'        T_SATELLITE, T_NXDN_CHMAP, T_COUNT };\n', 1),
				# ui_menus.c tool_shown: T_TONE_SCAN follows the CW block
				(b'@@ -8354,6 +8354,8 @@ static bool tool_shown(uint16_t i)\n', b'@@ -8354,4 +8354,6 @@ static bool tool_shown(uint16_t i)\n', 1),
				(b' \n \tif (i == T_SPECTRUM)\n \n',
				 b' \tif (i == T_TONE_SCAN)\n', 1),
				# tests/host/Makefile: the test rule before MDC is the
				# APRS map rule (aprs on) or the APRS rule (both off)
				(b' \t$(CC) $(CFLAGS) -o $@ spectrumTest.c\n',
				 b' \t$(CC) $(CFLAGS) -o $@ aprsTest.c $(APRSLIB) $(NMEALIB) -lm\n'
				 if aprs_off else
				 b' \t$(CC) $(CFLAGS) -o $@ aprsMapTest.c\n', 1),
				# tests/host/Makefile run list: no spectrumTest line
				(b'@@ -353,6 +357,7 @@ run: $(TESTS)\n', b'@@ -353,5 +357,6 @@ run: $(TESTS)\n', 1),
				(b' \t./spectrumTest\n', b'', 1),
			]
		if aprs_off and not spectrum_off:
			# tests/host/Makefile: no blank between the spectrum rule
			# and the MDC comment (picker_spectrum_no_aprs_map shape)
			edits += [
				(b'@@ -300,6 +300,10 @@ spectrumTest: spectrumTest.c $(CORE)/radio/spectrum.h\n',
				 b'@@ -300,5 +300,9 @@ spectrumTest: spectrumTest.c $(CORE)/radio/spectrum.h\n', 1),
				(b' \t$(CC) $(CFLAGS) -o $@ spectrumTest.c\n \n # The MDC-1200 burst encoder',
				 b' \t$(CC) $(CFLAGS) -o $@ spectrumTest.c\n # The MDC-1200 burst encoder', 1),
			]
		if aprs_off:
			# tests/host/Makefile run list: no aprsMapTest line
			# (header already shrunk above when spectrum is also off)
			if spectrum_off:
				edits += [
					(b'@@ -353,5 +357,6 @@ run: $(TESTS)\n', b'@@ -353,4 +357,5 @@ run: $(TESTS)\n', 1),
				]
			else:
				edits += [
					(b'@@ -353,6 +357,7 @@ run: $(TESTS)\n', b'@@ -353,5 +357,6 @@ run: $(TESTS)\n', 1),
				]
			edits += [(b' \t./aprsMapTest\n', b'', 1)]
		for old, new, count in edits:
			if data.count(old) != count:
				raise SystemExit('sstv-rx.patch changed shape: picker '
				                 'no-spectrum/aprs anchor %r found %d times, want %d; '
				                 'update picker_sstv_no_spectrum_aprs with it'
				                 % (old, data.count(old), count))
			data = data.replace(old, new)
		return data
	return transform


def picker_patch_transform(name, dstar, skip_patches, phase2=True):
	"""Apply-time patch adaptation for a picker build, or None.

	A patch whose anchors depend on a skipped patch is adapted in
	memory (loud anchors, see each transform) instead of being
	skipped itself, so no selected feature is dropped. card-home-ui
	can need two adaptations at once (no D-STAR and no Phase 2, the
	analog-aprs / p25=off shape), so transforms compose in order.
	"""
	transforms = []
	if not dstar and name in PICKER_NODSTAR_TRANSFORMS:
		transforms.append(PICKER_NODSTAR_TRANSFORMS[name])
	if not phase2 and name in PICKER_NOPHASE2_TRANSFORMS:
		transforms.append(PICKER_NOPHASE2_TRANSFORMS[name])
	if name == 'spectrum-analyzer.patch' and 'aprs-radar-map.patch' in skip_patches:
		transforms.append(picker_spectrum_no_aprs_map)
	if name == 'dpmr-rx-tx.patch' and 'displays-advanced-stage2-dual.patch' in skip_patches:
		transforms.append(picker_dpmr_no_dual)
	if name == 'sstv-rx.patch' and ('spectrum-analyzer.patch' in skip_patches or
	                                'aprs-radar-map.patch' in skip_patches):
		transforms.append(picker_sstv_no_spectrum_aprs(skip_patches))
	if not transforms:
		return None
	if len(transforms) == 1:
		return transforms[0]
	def composed(data, transforms=tuple(transforms)):
		for transform in transforms:
			data = transform(data)
		return data
	return composed


def picker_print(name, features):
	"""Log the resolved selection, staged warnings and invariants."""
	on = [f for f in PICKER_FEATURES if features[f]]
	off = [f for f in PICKER_FEATURES if not features[f]]
	print('MR513 feature picker preset: %s (RFOUNDRY_PRESET=%s, full variant)'
	      % (name, picker_make_preset(name)), flush=True)
	print('  on:  %s' % (', '.join(on) or '(none)'), flush=True)
	print('  off: %s' % (', '.join(off) or '(none)'), flush=True)
	skips = sorted(picker_skip_patches(features))
	if skips:
		print('  patch-skip: %s' % ', '.join(skips), flush=True)
	stack = set(COLOR_PATCHES) | set(BATCH2_POST_COLOR_PATCHES)
	for feature in PICKER_STAGED:
		patches = PICKER_PATCH_SKIPS.get(feature, ())
		if features[feature] and not stack.intersection(patches):
			print('  staged: %s is on but %s is not in the stack yet; '
			      'this image does not have it' % (feature, ', '.join(patches)), flush=True)
	if features['ip-gateway']:
		print('  network on: the PPP/IP stack is back in; against #276 RAM '
		      '202200/211456 (9256 free) this needs a lite feature set to fit', flush=True)
	print('  CONFIG overrides (applied last): %s'
	      % ' '.join(picker_config_options(features)), flush=True)
	print('  invariants untouched: Mr cards, About, TX red / RX green, large '
	      'menu are patch-level with no picker input', flush=True)

PATCHES = (
	'base.patch', 'channel-aes-ysf.patch', 'vfo-rx-bands.patch', 'ysf-tx-pcm.patch',
	'ysf-vfo-identity.patch',
	'vfo-digital.patch',
	'dmr-motorola-privacy.patch',
	'digital-repeater-interop.patch',
	'ysf-dn-narrow.patch',
	'ysf-group-dest.patch',
	'ysf-callsign-fich.patch',
	'fast-scan.patch',
	'unified-tx-splash.patch',
	'radiofoundry-660-audio-fifo.patch',
	# MDC-1200 ID on FM channels (the firmware, then the web editor); off unless CONFIG_MDC1200=y
	'mdc1200-ptt-id.patch',
	'mdc1200-decode.patch',
	'mdc1200-editor.patch',
	# Per-channel FM squelch, including an explicit always-open level 0
	'channel-squelch.patch',
	# Bulk Edit RX Only: apply to every selected row and close without a false Boolean error
	'rxonly-bulk-edit.patch',
	# Bulk Edit: keep Field and Value in labelled form rows, not underneath their selectors
	'bulk-edit-dialog.patch',
	# Quick menu: NAC/RAN/DG-ID and talk group/destination selectors on P25, NXDN and YSF channels
	'quick-digital-selectors.patch',
	# Host tests: the VFO AES flows need CONFIG_AIR_AES (the NoColor build has no air modes)
	'nocolor-aes-flows.patch',
	# DMR: channel-local recent activity, TX hang time, and correct burst-F PI for ARC4/AES late entry
	'dmr-activity-hang-late-entry.patch',
	# Tools: independent, persistent zone-scan dwell; FM 50 ms, digital at least 75 ms
	'zone-scan-speed.patch',
	# DMR scan: discard an unsynchronized carrier after 450 ms; valid sync keeps full late-entry time
	'dmr-scan-probe-speed.patch',
	# Air band AM: use stock's AM audio gain instead of FM's word, and restore FM on exit
	'am-airband-af-gain.patch',
	# P25: alternate the IMBE frame-sync bit through LDU1/LDU2, before FEC and AES
	'p25-imbe-sync.patch',
	# Zone scan: empty digital channels advance after 50 ms; signal probes stay unchanged
	'zone-digital-scan-50ms.patch',
	# Zone scan: 25 ms settle and empty-channel dwell; VFO and dual watch keep their timing
	'zone-scan-25ms.patch',
	# P25/YSF VW: calibrate the software IMBE microphone input to the reference encoder's level
	'p25-tx-voice-level.patch',
	# RadioFoundry #856: dual-watch DMR row fits the full color code beside the PTT pill
	'radiofoundry-856-dual-watch.patch',
	# NXDN dual watch: retain independent digital-monitor latches across same-mode retunes
	'nxdn-dual-monitor.patch',
	# YSF: receive the call's actual AMBE/IMBE mode and restore the configured TX voice path
	'ysf-cross-dt-rx.patch',
	# NXDN96: admit trunked RTCH voice; keep DMon on the selected channel and report its real state
	'nxdn-trunked-dmon.patch',
	# FD6818: clear the FM receive sub-audio on entering DMR; a toned FM channel left it keyed on every digital TX
	'digital-tx-subaudio-off.patch',
	# Codec 2 (LGPL-2.1, 3200 bit/s files only) and M17 stream voice as a per-channel mode; --no-m17 leaves it out
	'codec2-vendor.patch',
	'm17-mode.patch',
	# M17 TX: integer Codec 2 3200 analysis; reference floating-point RX and the 15 ms guard stay in place
	'm17-fixed-tx.patch',
	# DM-32UV: experimental FM RX through 1120 MHz, nine-digit GHz VFO entry, always RX-only
	'dm32-rx-1120.patch',
	# DM-32UV: optional extended RX in Tools, off until the owner enables it and persistent across restarts
	'dm32-rx-tools.patch',
	# CPS CSV: keep conventional NXDN channels as NXDN (rate, RAN and squelch), not FM
	'nxdn-csv-mode.patch',
	# P25 TX (and YSF VW, same voice path): 4:1 soft limiter above a 3/4-scale knee instead of hard clipping
	'p25-tx-limiter.patch',
	# User guide: the ninth VFO digit for GHz RX, and the Tools > RX past bands gate that refuses it while Off
	'vfo-ghz-entry-doc.patch',
	# RX past bands: every mode there (VFO and channels), and GHz channel records with a 0xA/0xB marker nibble
	'rx-ext-ghz-channels.patch',
	# NXDN48/NXDN96 Type-C trunking: follow voice grants, register and request calls on TX-enabled channels
	'nxdn-trunking.patch',
	# The APRS preset uses a new ID so saved Custom settings remain compatible.
	'aprs-brazil.patch',
	# Preserve Fusion channel settings in CSV and use the same deviation rule as the radio.
	'ysf-csv-mode.patch',
	'ysf-cps-deviation.patch',
	'ysf-csv-interop.patch',
	# Restore the selected channel's digital monitor before starting its modem.
	'dual-vfo-monitor.patch',
	'dual-air-monitor.patch',
	'dual-watch-dwell.patch',
	'battery-voltage.patch',
	'scan-carrier-and-persistence.patch',
	'broadcast-fm-scan.patch',
	'gps-position-format.patch',
	'dual-dmr-idle-activity.patch',
	'voice-privacy-indicators.patch',
	'large-channel-name.patch',
	'nxdn-800-diagnostics.patch',
	'issue76-dual-digital-busy.patch',
	'issue63-zone-dwell-observability.patch',
	'issue66-nxdn-dual-monitor-tests.patch',
	'issue26-gps-motion-freshness.patch',
	'issue75-aprs-brazil-menu.patch',
	'issue69-preserve-fusion-mode.patch',
	'issue51-voice-privacy-lock.patch',
	'issue54-ui-settings.patch',
	'issue54-startup-image.patch',
	'issue32-spanish-name-option.patch',
	'issue24-broadcast-fm-vfo.patch',
	'issue53-aes-bulk.patch',
	'issue61-p25-talkgroup.patch',
	'issue33-dmr-dial.patch',
	'issue50-tone-search.patch',
	'issue53-home-display.patch',
	'issue47-dmr-aes128.patch',
	'issue53-lrrp-position.patch',
	'issue61-p25-des.patch',
	'issue53-flasher-startup.patch',
	'issue41-nxdn-scrambler.patch',
	'issue61-des-combined-dropdown.patch',
	'issue53-clear-voice.patch',
	'issue53-zh-glyphs.patch',
	'issue76-dual-preserve-decoded-voice.patch',
	'issue29-p25-rx-wrap.patch',
	'remaining-user-features.patch',
	'dm32-ram-defaults.patch',
	'tier3-codeplug-rx.patch',
	'optional-access-pins.patch',
	# DM-32UV issue regressions: keep scan scheduling responsive and refresh FM, GPS and YSF receive state.
	'issue85-scan-watchdog.patch',
	'issue82-fm-squelch.patch',
	'issue81-gps-session.patch',
	'issue79-ysf-caller.patch',
	'issue80-display-cps.patch',
	'low-band-nfm.patch',
	'air-fm-capture-handoff.patch',
	'hrc7000-air-copy-recovery.patch',
	'dm32-tools-menu.patch',
	'issue79-ysf-channel-deviation.patch',
	'dm32-vfo-broadcast.patch',
	'ysf-caller-crc.patch',
)


# The color/UI patches applied after prepare(), in order. They are not part
# of prepare(): card-home-ui.patch expects ui-bubble-palettes and
# my-radio-multimode-ids already applied, and mic/morse/settings expect
# card-home. Applying this list to a tree that already has it (for example
# build/current, which the Factory Classic check then runs in) fails at the
# first card-home hunk, so apply_color_patches() guards it with a marker.
COLOR_MARKER = '.color-patches-applied'
COLOR_PATCHES = (
	'ui-bubble-palettes.patch',
	# Scan flash + fast TX (Sean, Dec 14, 2026): searching scan keeps the UI waking fast with
	# redraws capped at 20/s by FRAME_MIN_MS; TX, denied TX and scan phase changes bypass the
	# frame gate. ui.c only; neither Bubble nor Card Home touches ui.c, so order is safe.
	'ui-scan-tx-fast.patch',
	# My Radio multimode IDs (Sean, Dec 14, 2026, recommended design): per-mode P25/NXDN unit ID
	# and YSF/M17 callsign editor rows, blank/0 = Auto; trunk system ID never written. Before
	# card-home so its ui_menus hunks apply after; validated that order.
	'my-radio-multimode-ids.patch',
	'card-home-ui.patch',
	# Temporary power change keeps the cards (Sean, Dec 21, 2026): v->temporary no longer
	# gates single/dual/trunk card homes in any Mr/Bubble style; dotted name, power in the
	# detail/bottom line. After card-home (anchors are its final gates), before mic/morse.
	'card-temporary-power.patch',
	# Trunk card gates audit (Sean, Dec 21, 2026): scanning, entry and monitor keep the
	# trunk card like the single homes; dual/hotspot/AM/broadcast/dmr_off/hwopt/warning
	# fallbacks unchanged. After temporary-power (anchors are its final trunk gate/dot).
	'card-gates-audit.patch',
	# FM signal label removal (Sean, Dec 23, 2026): dual-watch FM RX has no caller ID, so
	# caller_text() returns empty instead of "FM signal"; pane keeps channel name main and
	# "Receiving" second, no blank history row. After card-gates (anchors untouched by color patches).
	'fm-signal-label-removal.patch',
	# AM signal label removal (Sean, Dec 23, 2026): same as FM above, dual-watch AM RX
	# caller_text() returns empty instead of "AM signal"; pane keeps channel name main and
	# "Receiving" second, AM mode word stays, no blank history row. After FM label removal.
	'am-signal-label-removal.patch',
	# About fork identity (Sean, Dec 24, 2026): Fork version MR513 V2.0 between two
	# 22-dash dividers, lower divider replaces blank row before Maintainers.
	'about-mr513-v2-divider.patch',
	# Mic gain 1-20 + Morse TX channel (Sean, Dec 14, 2026, recommended designs): both after
	# card-home (mic migration marker is its leftover reserved byte; Morse storage is the byte
	# card-home left reserved), before i18n sync so new strings are picked up.
	'mic-gain-1-20.patch',
	'morse-tx-channel.patch',
	# Named radio-menu settings over the debug link (Sean, Dec 16, 2026): DL_CMD_SETTINGS get/set for the
	# CPS (style/theme/clock/miles/mic/squelch/dual/card/beeps/lock/Morse), applied in the UI task. After
	# morse (its field is in the table), before i18n sync. Cards/display rendering untouched.
	'radio-settings-debuglink.patch',
	# Broadcast RDS + contact rename (upstream 055fd172 batch1): RDS adapted to card-home
	# scratch buffers, broadcast home stays stock fallback so cards untouched; rename
	# preserves ID/type/timeslot. After settings (anchors are post-card), no new TR keys.
	'broadcast-rds.patch',
	'rename-contact.patch',
)

# D-STAR audio/RF-B batch1 (upstream 055fd172), applied after COLOR_PATCHES only when
# D-STAR is in the build (core/dstar exists only then; reduced variants skip the group).
# tx-gmsk CONFIG_DSTAR_TX_GMSK defaults to CONFIG_DSTAR, on in plain full. Voice-tone
# adapted to Sean mic 1-20; stored Normal (0) now reads Treble (upstream default change).
DSTAR_BATCH1_PATCHES = (
	'dstar-tx-gmsk.patch', 'dstar-rfb-interop.patch', 'dstar-rfa-2100.patch',
	'dstar-audio.patch', 'dstar-voice-tone.patch', 'dstar-rfb-bt55.patch',
)

# Batch2 post-color (upstream 055fd172): HOLD TG trunk chip in card home, Talkaround
# assignable key (KEYFN 25 append-only), Night Shift Green palette only (theme 5,
# home_flags 0x80; cards stay Dark/Light, Night-cards decision still Sean's).
BATCH2_POST_COLOR_PATCHES = (
	'p25-trunk-manual-hold.patch', 'talkaround-key-vfo-home.patch',
	'night-shift-green.patch',
	# Menu-lag perf fix (Dec 24, 2026, after #189): ui.c coalesces queued keys into
	# one frame and defers from first-dirty; fd6818 weak-RX probe rate-limited.
	# Cards/About/TSQL/Phase untouched; see menu-lag-perf.patch header.
	'menu-lag-perf.patch',
	# Capsule colors (Sean, Dec 25, 2026): six appended Mr styles 30-35
	# (Mr846/914/271/308/619/742), palette-only, cards/caller/meter inherited.
	'capsule-mr-styles.patch',
	# APRS radar map (Sean, Dec 26, 2026): Tools > APRS > APRS map, receive/
	# display only over the stations-heard list; Mr/card colours, RX green.
	'aprs-radar-map.patch',
	# Spectrum analyzer (Sean, Dec 26, 2026): optional Tools > Spectrum,
	# receive/display only sweep reusing the Frequency Scan RX lock/restore;
	# cards/home/About untouched, PTT locked out while sweeping.
	'spectrum-analyzer.patch',
	'streamline-1a-gfx-palette.patch',
	'streamline-1b-spectrum-throttle.patch',
	'ram-reclaim2.patch',
	'rx-tone-display.patch',
	'displays-advanced-stage1-pro.patch',
	'displays-advanced-stage2-dual.patch',
	'displays-advanced-stage3-trunk.patch',
	'dpmr-rx-tx.patch',
	# TETRA RX stage 1 (Sean, Dec 29, 2026): kind 12 registered and
	# parked, receive only, no engine yet (TX is hardware-blocked on
	# this radio); picker 'tetra' stays planned. After dPMR: its
	# codeplug_modes.h row appends after the D-STAR kind row, and it
	# also applies without dPMR first. Picker/reduced builds without
	# the D-STAR group take picker_tetra_nodstar, which re-anchors
	# those rows on their nodstar neighbors (kind 12 after NXDN-S).
	'tetra-rx-stage1.patch',
	# About long-text RX strip (Sean, Dec 29, 2026): a long text page
	# (About) while receiving drew the status strip through
	# ui_draw_top, whose palette sync overwrote the scratch text at
	# byte 200 (License "(c) 20a", maintainers gone); draw the strip
	# directly on long pages. Last in BATCH2: it anchors only on
	# card-home's ui_draw_text_page guard and the About divider
	# test, which Pro/Dual/Trunk/dPMR/TETRA do not touch, so picker
	# builds that skip those patches still apply it (About is an
	# invariant, no picker skip).
	'about-long-text-rx-strip.patch',
	# SSTV receive (Sean, Dec 30, 2026): Tools > SSTV, receive/display
	# only on the tuned FM channel (hal_afsk 8 kHz tap, CW pattern),
	# Martin/Scottie/Robot VIS decode into a 160x128 RGB565 picture in
	# the lent vocoder code window (DMR voice paused while the screen
	# is open, PTT locked, no TX path). Last in BATCH2. Picker sstv
	# on in mr513-full/digital-ham/analog-aprs, off in lite/trunk;
	# excluded from multimode/dmr-fm/Phase 2/network images
	# (sstv_excluded). Spectrum/APRS-map-off picker builds take
	# picker_sstv_no_spectrum_aprs for its context lines.
	'sstv-rx.patch',
)


def run(*args, cwd=None):
	command = [str(a) for a in args]
	if args[:2] == ('git', 'apply'):
		# The build tree is checked out with LF. Some overlay patches have CRLF in the repository.
		patch = Path(args[-1]).read_bytes().replace(b'\r\n', b'\n')
		subprocess.run([*command[:-1], '-'], input=patch, cwd=cwd, check=True)
	else:
		subprocess.run(command, cwd=cwd, check=True)


def out(*args, cwd=None):
	return subprocess.check_output([str(a) for a in args], cwd=cwd, text=True).strip()


def prepare(tree, dstar=False, phase2=False, calibration=None, error=None, skip_patches=frozenset()):
	if not (tree / '.git').exists():
		tree.mkdir(parents=True, exist_ok=True)
		if any(tree.iterdir()):
			raise SystemExit(f'{tree} is not empty: choose a separate build tree')
		run('git', 'init', '-q', tree)
		run('git', 'config', 'core.autocrlf', 'false', cwd=tree)
		run('git', 'remote', 'add', 'origin', UPSTREAM, cwd=tree)
		run('git', 'fetch', '-q', '--depth=1', 'origin', PIN, cwd=tree)
		run('git', 'checkout', '-q', '--detach', PIN, cwd=tree)
	# Always from the pin: a tree left by an earlier build is reset, so the image is the patch's and nothing else
	if out('git', 'rev-parse', 'HEAD', cwd=tree) != PIN:
		raise SystemExit('%s is not at %s: remove it and build again' % (tree, PIN))
	run('git', 'reset', '-q', '--hard', PIN, cwd=tree)
	run('git', 'clean', '-q', '-fdx', '-e', 'build/', cwd=tree)
	# A fresh prepare invalidates the color-patch marker: the reset above
	# removed those patches, so they must be applied again below.
	(tree / COLOR_MARKER).unlink(missing_ok=True)
	for patch in PATCHES:
		run('git', 'apply', '--binary', PATCH_DIR / patch, cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-mode.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-channels.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-hotspot-routing.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-channel-editor.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-gmsk-rx.patch', cwd=tree)
		shutil.copytree(ROOT / 'src/dstar', tree / 'core/dstar')
	run('git', 'apply', '--binary', PATCH_DIR / 'rssi-graph.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'scan-delay-monitor-fields.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-roger.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'scan-monitor-roger-tests.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-preset-stacks.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'mbe-q15-speed.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-voice-deadline.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-ysf-label.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-ysf-voice.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-ysf-quick-data-type.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-scan-limits-and-digital-sweep.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-fast-empty-scan.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'low-band-fm-bandwidth.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-quick-width.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-bench-tx-1p25m.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-am-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-auto-vfo-deviation.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-satcom-rx-memories.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'release-decode-captures.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'release-mmdvm-captures.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'release-decode-dstar.patch', cwd=tree)
		run('git', 'apply', '--binary', PATCH_DIR / 'issue108-dstar-mic-gain.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue105-channel-tx-contact.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'fm-mdc-roger.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'signaling-tones.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue117-tx-mic-gain.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-color-startup-image.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'issue117-dstar-mic-gain-tests-docs.patch', cwd=tree)
	for name in RELEASE_VARIANTS[1:]:
		shutil.copyfile(VARIANT_DIR / (name + '.mk'), tree / 'config/variants' / (name + '.mk'))
	run('git', 'apply', '--binary', PATCH_DIR / 'issue120-module-config.patch', cwd=tree)
	for header in ('monitor_cw.h', 'monitor_session.h'):
		shutil.copyfile(ROOT / 'experimental/monitor-cw' / header, tree / 'core/radio' / header)
	for patch in ('monitor-scan-runtime.patch', 'issue120-cw-envelope.patch', 'issue120-monitor-cw-ui.patch',
	              'monitor-scan-air-validation.patch'):
		run('git', 'apply', '--binary', PATCH_DIR / patch, cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-kiss-tnc-afsk.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-scan-call-replay.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue121-aprs-dual-watch.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue119-tier3-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-tms-text-prefix.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue118-m17-voice-deadline.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue117-mic-gain-range.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'issue117-dstar-gain-range-test.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-fm-rx-squelch.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue130-scan-digital-monitor.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'issue133-dstar-pcm-preamp.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nearby-repeaters-aprs-frame.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'aprs-scope-waterfall.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'gps-list-mixed-rx.patch', cwd=tree)
	shutil.copyfile(ROOT / 'experimental/sonde/imet.h', tree / 'core/aprs/imet.h')
	run('git', 'apply', '--binary', PATCH_DIR / 'imet-sonde-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue127-131-139-dmr.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue125-pin-migration.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'zone-priority-caller-display.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'scan-channel-number.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ui-zone-scratch.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-tx-destination.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-rx-id48.patch', cwd=tree)
	run('python3', ROOT / 'tools/adapt_portrait_ui.py', tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue-fixes-nov29.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C2', PATCH_DIR / 'satellite-tracking.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'monitor-dmr-control.patch', cwd=tree)
	# P25/NXDN: contact names for the called group; a late-entered trunked call keeps its grant's group; an NXDN
	# channel with no contact calls all (#155, #156)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue155-156-air-talk-names.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue159-radio-regressions.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'issue159-dstar-integration-tests.patch', cwd=tree)
	# Digital RX level "Auto": a gain for quiet decoded voice (DMR, NXDN, YSF, P25, M17, D-STAR)
	run('git', 'apply', '--binary', PATCH_DIR / 'digital-rx-auto-level.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'apply', '--binary', '--unidiff-zero', PATCH_DIR / 'issue159-chinese-translations.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-wiresx.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'dmr-crc-diagnostics.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'm17-fixed-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn48-hotspot-interop.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue155-nxdn-rx-list.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'fm-mdc-ptt-default.patch', cwd=tree)
	# Dual watch: the selected VFO keeps its manual AM RX in the UI while the receiver is on the other channel (#166)
	run('git', 'apply', '--binary', PATCH_DIR / 'issue166-dual-watch-vfo-am.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vox-talkaround-nxdn-ran-only.patch', cwd=tree)
	# Keep live caller and destination names visible in monitored and Large Text Home layouts (#174).
	run('git', 'apply', '--binary', PATCH_DIR / 'issue174-home-caller.patch', cwd=tree)
	# Show M17 RX metadata, preserve scan stops, and expose D-STAR DV slow-data settings.
	run('git', 'apply', '--binary', PATCH_DIR / 'issue187-m17-rx-metadata.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'scan-dstar-am-ui.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-slow-data-tests.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'scan-dstar-translations.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'monitor-dmr-voice-without-lc.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-trunk-rx-groups.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'm17-hotspot-voice.patch', cwd=tree)
	# Retain received D-STAR text/positions and expose monitor toggle / scan skip on short or held keys.
	run('git', 'apply', '--binary', PATCH_DIR / 'dstar-rx-side-keys.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-rx-integration-tests.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'remove-diagnostic-logging.patch', cwd=tree)
	# Optional, persistent Classic visual style; no factory assets or codec material.
	run('git', 'apply', '--binary', PATCH_DIR / 'classic-ui.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C2', PATCH_DIR / 'classic-ui-multimode-followup.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'tools-visible-shortcuts.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'dec02-radio-cps.patch', cwd=tree)
	# M17 RX: the high-fidelity integer Codec 2 3200 decoder (CONFIG_M17_HIFI_DEC, on with M17), not the fixed-point
	# spectral synthesis: 18 dB SNR against the floating-point decoder instead of 5 to 6, full level, 19 KB more flash
	run('git', 'apply', '--binary', '-C2', PATCH_DIR / 'm17-codec2-hifi-decoder.patch', cwd=tree)
	# Debug link view section m17: the call heard, Codec 2's encode and decode times, the voice path counters
	run('git', 'apply', '--binary', PATCH_DIR / 'm17-debug-view.patch', cwd=tree)
	# MMDVM hotspot as an M17 modem (CONFIG_HOTSPOT_M17): host-coded frames on air, raw frames up, no FEC in the radio.
	# Its screen: M17, the CAN and the last call from each LSF; RX locks only on an LSF or a confirmed stream sync
	run('git', 'apply', '--binary', PATCH_DIR / 'hotspot-m17.patch', cwd=tree)
	# M17 '#' addresses: "#PARROT" is 40^9 plus base-40 of the up to 8 characters after the '#', sent and shown
	run('git', 'apply', '--binary', PATCH_DIR / 'm17-hash-address.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-dtmf-gnss-home-frequency.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-gps-bds-default.patch', cwd=tree)
	# RadioFoundry 108d464b (Spencer Fowler N4NQV): admit fast simplex replies.
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-simplex-echo.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-rx-iq-readback.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C2', PATCH_DIR / 'dec04-dm32-issue-fixes.patch', cwd=tree)
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dec04-dstar-callsign.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C2', PATCH_DIR / 'compact-last-heard-callsigns.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'codeplug-general-identity.patch', cwd=tree)
	# Key editor contributed by javibri in #241, adapted to the current settings layout.
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-key-types.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-monitor-default.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'vfo-key-types-es.patch', cwd=tree)
	# Manual Type-C grants table contributed by javibri in #251.
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-trunk-table.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-trunk-table-es.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'home-monitor-ysf-cps.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'digital-speaker-eq.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'clone-roger-mode.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-return-ysf-frame-total.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-dtmf-mic.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C0', PATCH_DIR / 'ysf-auto-channel-deviation.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C0', PATCH_DIR / 'ysf-hotspot-deviation.patch', cwd=tree)
	# Orange text on black across Home and menus, compatible with older saved preferences.
	run('git', 'apply', '--binary', PATCH_DIR / 'black-orange-theme.patch', cwd=tree)
	# Optional D-STAR microphone tone, preserving the existing sound at Normal.
	if dstar:
		run('git', 'apply', '--binary', PATCH_DIR / 'dstar-tx-eq.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C0', PATCH_DIR / 'ysf-hotspot-channel.patch', cwd=tree)
	# Privacy editor contributed on DM-32 issue 262.
	run('git', 'apply', '--binary', PATCH_DIR / 'channel-privacy-keys.patch', cwd=tree)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'channel-privacy-keys-es.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dec05-radio-fixes.patch', cwd=tree)
	# Tier III owns the system ID, granted slot and access; never send a conventional repeater wake-up.
	run('git', 'apply', '--binary', PATCH_DIR / 'tier3-grant-parameters.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'tier3-access-alignment.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'tier3-send-completion.patch', cwd=tree)
	# Scan every enabled receive band, including analog-only ranges, while keeping the selected VFO mode.
	run('git', 'apply', '--binary', PATCH_DIR / 'scanner-all-rx-bands.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-scan-full-range.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'frequency-scan-morse-ui.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'signal-tools-defaults.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'signal-tools-docs.patch', cwd=tree)
	# Morse listens to received FM audio independently of APRS, with explicit RF-envelope fallback.
	for patch in ('morse-fm-rx-platform.patch', 'morse-audio-dsp.patch',
	              'morse-audio-receive.patch', 'morse-rx-source-ui.patch', 'morse-request-test.patch'):
		run('git', 'apply', '--binary', PATCH_DIR / patch, cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-station-info.patch', cwd=tree)
	# YSF voice start (upstream 055fd172 batch1): voice preamble 200->110 ms, WIRES-X lead unchanged.
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-voice-start.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'auto-digital.patch', cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / ('auto-digital-dstar.patch' if dstar else 'auto-digital-nodstar.patch'), cwd=tree)
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'auto-mappings.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'aprs-gps-beacon.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-fm-noise-scale.patch', cwd=tree)
	# Weak FM (Sean, rf_setup A): upstream per-band/filter squelch calibration, FM set-up A only.
	# After dm32-fm-noise-scale, which removed the earlier calibration; after issue82 alone it would
	# be undone by that patch. No gain/RF change, so VHF/UHF digital cannot suffer.
	run('git', 'apply', '--binary', PATCH_DIR / 'fm-weak-squelch-calibration.patch', cwd=tree)
	# FM TSQL squelch tail elimination (Sean): RX-tone channels mute fast on raw tone loss / reverse burst
	# while the carrier is still strong; fades keep the 8-poll tone debounce. No codeplug/CPS change:
	# TSQL is the RX CTCSS tone, Tone is TX-only, DCS is the RX DCS code, already per-channel.
	run('git', 'apply', '--binary', PATCH_DIR / 'fm-tsql.patch', cwd=tree)
	# Digital PTT fast (Sean, Dec 19, 2026): talk-permit hold keys when the beep pattern ends,
	# not after speaker-buffer/route-hold drain; permit caps 600/400 -> 300 ms. FM untouched.
	run('git', 'apply', '--binary', PATCH_DIR / 'digital-ptt-fast.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dual-am-ysf-dgid.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-grant-diagnostics.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-trunk-scrambler-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'morse-send-key-tone.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'aprs-rx-mute.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'monitor-analog-listen.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'squelch-default-quick-menu.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dtmf-sidetone.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-hotspot-rx-padding.patch', cwd=tree)
	# P25 Phase 1: receive Motorola patch grants through the configured talkgroup filter.
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-motorola-patch-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-defer-keyed-rx-status.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'cps-bulk-dmr-privacy.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'cps-protected-backup.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-ignore-stale-voice-terminator.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'nxdn-encrypted-voice-rx.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'aprs-fm-dmr-setup.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'encrypted-scan-late-entry.patch', cwd=tree)
	run('git', 'apply', '--binary', PATCH_DIR / 'adaptive-zone-scan.patch', cwd=tree)
	# DMR: only digital monitor hears every talkgroup; a leftover FM monitor latch no longer does (#289)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-hear-all-fm-monitor-latch.patch', cwd=tree)
	# DMR: an EMB privacy bit no longer mutes a clear call whose LC decoded, and burst F's reverse channel is not
	# privacy (#321)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-emb-pi-call-privacy.patch', cwd=tree)
	# DTMF: no speaker copy of a digit where the sidetone reaches the transmitter and over-deviates it (#311, #326)
	run('git', 'apply', '--binary', PATCH_DIR / 'dtmf-sidetone-off-air.patch', cwd=tree)
	# YSF: DG-ID up and down as side key functions (#307)
	run('git', 'apply', '--binary', PATCH_DIR / 'ysf-dgid-side-keys.patch', cwd=tree)
	# Dual watch: what the Left/Right (P1/P2) keys do by default and when assigned to the zone functions (#308)
	run('git', 'apply', '--binary', PATCH_DIR / 'dual-watch-zone-key-docs.patch', cwd=tree)
	# Stock codeplug import: DCS words are BCD nibbles, not a decimal number (#338)
	run('git', 'apply', '--binary', PATCH_DIR / 'stock-dcs-bcd.patch', cwd=tree)
	# DMR without an AES engine (DMR + FM preset): refuse AES and Enhanced Privacy channels with the mode reason (#338)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-aes-not-in-build.patch', cwd=tree)
	# -C2: ui_svc_stub.c context's last line is the CONFIG_DSTAR #if that the
	# auto-digital nodstar variant writes differently; picker lite/trunk/analog
	# (D-STAR off) must still apply. Insertion target lines are unchanged.
	run('git', 'apply', '--binary', '-C2', PATCH_DIR / 'dm32-zone-scan-lists.patch', cwd=tree)
	# The scan lists' tab count builds in every host test, with the board macro unset
	run('git', 'apply', '--binary', PATCH_DIR / 'dm32-zone-scan-lists-host-build.patch', cwd=tree)
	# DMR: once an LC names a call only its privacy option and a PI header decide; the EMB PI bit is not privacy (#321)
	run('git', 'apply', '--binary', PATCH_DIR / 'dmr-emb-pi-named-call.patch', cwd=tree)
	# VFO: manual AM on every receivable frequency and the 25/8.33 kHz airband step setting (#346, #347)
	# -C1: settings.h/ui_svc.h/docs context includes D-STAR rows (dstar_tx_eq,
	# UI_SET_DSTAR_TX_EQ, D-STAR mic-gain text) absent when D-STAR is off
	# (picker lite/trunk/analog); the inserted lines anchor on their neighbors.
	run('git', 'apply', '--binary', '-C1', PATCH_DIR / 'vfo-am-rx-and-airband-step.patch', cwd=tree)
	# Zone scan: dwell on the control channel of a P25 trunked channel (#324)
	run('git', 'apply', '--binary', PATCH_DIR / 'p25-trunk-zone-scan.patch', cwd=tree)
	# The graphics tests link radio_am.c, which now calls radio_bcast_band
	run('git', 'apply', '--binary', PATCH_DIR / 'vfo-am-rx-gfx-link.patch', cwd=tree)
	# Upstream batch1 (Lyra 055fd172, Dec 23 2026), upstream relative order, plain --binary:
	# bounded scan acquisition/skip/FM pieces (radio-only, no card/home code; scan_start
	# setting excluded, storage collision with card-home), APRS AFSK twist, YSF VW mic
	# start + WIRES-X reply/soft-RX (room/directory chain deferred, codeplug class),
	# NXDN RX matched filter (+232 B flash/+440 B RAM upstream; link/stack-check decides).
	for patch in ('auto-scan-acquisition.patch', 'afsk-twist.patch', 'scan-skip-unknown.patch',
	              'ysf-vw-mic-start.patch', 'ysf-wiresx-reply.patch', 'ysf-wiresx-soft-rx.patch',
	              # Batch2: P25 simulcast equalizer (index-hash chain slot), FM RX continuity
	              # (TSQL forced close keeps 1/2-poll silent tail), weak-UHF 600-900 MHz only.
	              'p25-simulcast.patch', 'fm-rx-continuity.patch', 'weak-uhf-rx.patch',
	              'scan-and-fm-bounded.patch', 'nxdn-rx-filter.patch',
              # Batch3: RFKV channel-tag continuation (root E000, tail F000/D000)
              # + RX64 list extras (root key 0x1F00+list-1). CPS together.
              'rfkv-tag-continuation.patch', 'rx64-list.patch'):
		# p25-simulcast anchors on the q_max local dstar-gmsk-rx adds; the
		# nodstar variant introduces q_max = Q_MAX itself (box is never 1
		# without D-STAR) and keeps the equalize threshold raise at 320.
		if patch == 'p25-simulcast.patch' and not dstar:
			patch = 'p25-simulcast-nodstar.patch'
		# nxdn-rx-filter's fir insertion anchors on the D-STAR box assignment;
		# the nodstar variant anchors on the pre-D-STAR box line instead.
		if patch == 'nxdn-rx-filter.patch' and not dstar:
			patch = 'nxdn-rx-filter-nodstar.patch'
		run('git', 'apply', '--binary', PATCH_DIR / patch, cwd=tree)
	run('git', 'submodule', 'update', '--init', '--depth=1', 'third_party/FreeRTOS-Kernel', cwd=tree)
	# Color/UI patches last, inside prepare(): card-home expects ui-bubble-palettes +
	# my-radio-multimode-ids (COLOR_PATCHES order), and fm-tsql in prepare above touches
	# only radio_sm/docs/radioCoreTest, no card-home file, so it cannot break card anchors.
	# Inside prepare so callers/tests that mock prepare do not really apply card-home to a
	# nonexistent tree (the #147 first-step failure); marker guard stops any double-apply.
	apply_color_patches(tree, phase2, calibration, error, dstar, skip_patches)


# Color-stack patches whose context includes lines a picker build may skip
# (the D-STAR group, or a picker-skipped display patch), applied with
# reduced context so lite/trunk/analog/custom still apply. The lines each
# patch changes are present either way; plain full matches full context
# and is byte-identical. Semantic dependencies get a variant patch or a
# picker cascade skip instead, never a context reduction.
COLOR_PATCH_CONTEXT = {
	# ui_sim.c context's #endif is the CONFIG_DSTAR feature line's
	'my-radio-multimode-ids.patch': '-C2',
	# ui_menus.c s_display context ends with the CONFIG_DSTAR_TX_EQ block
	'displays-advanced-stage1-pro.patch': '-C1',
	# codeplug_modes.h context's last row keeps its continuation backslash
	# only when the D-STAR kind row follows it
	'dpmr-rx-tx.patch': '-C2',
	# ui_menus.c context includes the Pro Home layout row
	'dstar-voice-tone.patch': '-C1',
	# radio_dm32.c context is the D-STAR preamp value dstar-voice-tone sets
	'voice-mic-agc.patch': '-C1',
}


def apply_color_patches(tree, phase2=False, calibration=None, error=None, dstar=False, skip_patches=frozenset()):
	"""Apply the post-prepare color/UI patch list once, to the right tree.

	prepare() resets the tree to PIN and removes the marker, so the normal
	full/multimode/dmr-fm and Phase 2 flows always apply the list. A second
	call on the same prepared tree (the double-apply that failed #146 at
	card-home-ui.patch's first hunk) is a no-op when the marker hashes match,
	and a tree that is not the pinned checkout is refused instead of being
	patched by mistake.
	"""
	if out('git', 'rev-parse', 'HEAD', cwd=tree) != PIN:
		raise SystemExit('%s is not at %s: refusing to apply color patches to the wrong tree' % (tree, PIN))
	# Voice mic AGC after D-STAR batch1, dstar-gated; reuses existing Mic AGC toggle,
	# Sean mic 1-20 byte/menu/CPS fields unchanged (M17/D-STAR AGC-on bypass manual).
	names = (('p25-phase2.patch',) if phase2 else ()) + COLOR_PATCHES + BATCH2_POST_COLOR_PATCHES + \
		(DSTAR_BATCH1_PATCHES + ('voice-mic-agc.patch',) if dstar else ()) + \
		(('ram-reclaim.patch',) if phase2 else ()) + ('shared-engine-voice-end.patch', 'ui-stack.patch', 'nxdn-state-idle-fix.patch')
	if skip_patches:
		print('skipping patches: %s' % ', '.join(sorted(set(names) & set(skip_patches))), flush=True)
		names = tuple(name for name in names if name not in skip_patches)
	stamp = '\n'.join(
		'%s %s' % (name, hashlib.sha256((PATCH_DIR / name).read_bytes()).hexdigest())
		for name in names) + '\n'
	stamp += ''.join('%s transformed\n' % name for name in names
	                 if picker_patch_transform(name, dstar, skip_patches, phase2))
	marker = tree / COLOR_MARKER
	if marker.exists():
		if marker.read_text() == stamp:
			return False
		raise SystemExit('%s already has color patches from a different patch set: re-run prepare() on it first' % tree)
	for name in names:
		# --unidiff-zero: zero-context replacement hunks (talkaround ui_sim.c:3291)
		# search for their removed line instead of failing on line shift;
		# hunks with context still check it exactly.
		context = (COLOR_PATCH_CONTEXT[name],) if name in COLOR_PATCH_CONTEXT else ()
		transform = picker_patch_transform(name, dstar, skip_patches, phase2)
		if transform is not None:
			data = transform(
				(PATCH_DIR / name).read_bytes().replace(b'\r\n', b'\n'))
			subprocess.run(['git', 'apply', '--binary', '--unidiff-zero', *context, '-'],
			               input=data, cwd=tree, check=True)
		else:
			run('git', 'apply', '--binary', '--unidiff-zero', *context, PATCH_DIR / name, cwd=tree)
		if name == 'p25-phase2.patch' and calibration:
			from p25_phase2_profiles import write_profiles
			try:
				write_profiles(tree, 'dm32', calibration)
			except (KeyError, OSError, TypeError, ValueError) as exc:
				if error is not None:
					error(str(exc))
				raise
	marker.write_text(stamp)
	return True


def check_monitor_cw():
	"""Run portable RX scan and Morse tests using a native compiler, not C-SKY."""
	root = ROOT / 'experimental/monitor-cw'
	with tempfile.TemporaryDirectory(prefix='dm32-monitor-cw-') as tmp:
		binary = Path(tmp) / 'monitor-cw-test'
		run(*shlex.split(os.environ.get('HOSTCC', 'cc')), '-std=c11',
		    '-Wall', '-Wextra', '-Werror', '-pedantic', '-Os',
		    root / 'test.c', '-o', binary)
		run(binary)
	with tempfile.TemporaryDirectory(prefix='dm32-imet-') as tmp:
		binary = Path(tmp) / 'imet-test'
		run(*shlex.split(os.environ.get('HOSTCC', 'cc')), '-std=c11',
		    '-Wall', '-Wextra', '-Werror', '-pedantic', '-Os',
		    ROOT / 'experimental/sonde/test_imet.c', '-lm', '-o', binary)
		run(binary)


def main():
	ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
	ap.add_argument('--tree', type=Path,
	                help='dedicated build directory (must be empty on first use)')
	ap.add_argument('--cross', default=os.environ.get('CROSS', str(ROOT / 'toolchain/bin/csky-elf-')))
	ap.add_argument('--jobs', type=int, default=min(os.cpu_count() or 2, 8))
	ap.add_argument('--variant', choices=RELEASE_VARIANTS, default='full', help='firmware preset')
	ap.add_argument('--preset', choices=tuple(PICKER_PRESETS), default=None,
	                help='MR513 feature-picker preset (plain full variant, one plain bin); '
	                     'omit for the legacy plain build')
	ap.add_argument('--features', default=None, metavar='NAME=on|off,...',
	                help='custom feature list for --preset custom, comma-separated; '
	                     'starts from mr513-full: ' + ', '.join(PICKER_FEATURES))
	ap.add_argument('--picker-validate-only', action='store_true',
	                help='resolve and print the picker selection, then exit without building')
	ap.add_argument('--without', action='append', choices=OPTIONAL_MODULES, default=[], metavar='MODULE',
	                help='omit a module (repeatable): ' + ', '.join(OPTIONAL_MODULES))
	ap.add_argument('--with', dest='with_modules', action='append', choices=EXPERIMENTAL_MODULES, default=[],
	                metavar='EXPERIMENTAL_MODULE',
	                help='enable a module (repeatable; Frequency Scan and Morse are already on): ' + ', '.join(EXPERIMENTAL_MODULES))
	ap.add_argument('--dstar', action=argparse.BooleanOptionalAction, default=True,
	                help='build experimental D-STAR DV for the VFO and stored channels (RF unverified)')
	ap.add_argument('--no-m17', action='store_true', help='build with CONFIG_M17=n (M17 voice; Codec 2 real time on the MCU unverified)')
	ap.add_argument('--no-mdc1200', action='store_true', help='build with CONFIG_MDC1200=n (MDC-1200 ID on FM channels)')
	ap.add_argument('--p25-phase2', action='store_true',
	                help='enable experimental P25 Phase 2 trunked voice')
	ap.add_argument('--p25-phase2-calibration', type=Path, metavar='FILE',
	                help='measured per-board RF profiles for Phase 2 transmit')
	ap.add_argument('--no-dstar-tx-eq', action='store_true',
	                help='build the D-STAR TX EQ disabled variant in its own --tree (dPMR excluded, network off on the make line; #287/#291)')
	ap.add_argument('--bench-tx-1p25m', action='store_true',
	                help='write the 220–230 MHz bench build with a separate name and output directory')
	ap.add_argument('--monitor-cw-tests-only', action='store_true',
	                help='run native Monitor Scan/CW regression tests without fetching or building firmware')
	args = ap.parse_args()
	if args.p25_phase2_calibration and not args.p25_phase2:
		ap.error('--p25-phase2-calibration requires --p25-phase2')
	if args.p25_phase2 and 'p25' in args.without:
		ap.error('--p25-phase2 requires P25')
	if set(args.without) & set(args.with_modules):
		ap.error('the same module cannot be both enabled and disabled')
	picker_name, picker_features = picker_resolve(args.preset, args.features)
	if picker_features is not None:
		if args.variant != 'full' or args.without or args.with_modules or args.no_m17 \
		        or args.no_mdc1200 or not args.dstar or args.p25_phase2 or args.bench_tx_1p25m or args.no_dstar_tx_eq:
			ap.error('the feature picker owns feature selection: do not combine --preset/--features '
			         'with --variant/--without/--with/--no-m17/--no-mdc1200/--no-dstar/--p25-phase2/--bench-tx-1p25m/--no-dstar-tx-eq')
		picker_print(picker_name, picker_features)
		if args.picker_validate_only:
			return
	elif args.picker_validate_only:
		ap.error('--picker-validate-only needs --preset or --features')
	check_monitor_cw()
	if args.monitor_cw_tests_only:
		return
	tree = (args.tree or ROOT / 'build' / ('p25-phase2' if args.p25_phase2 else 'current')).resolve()
	disabled = set(args.without)
	if picker_features is not None:
		for mode in ('p25', 'nxdn', 'ysf', 'dstar', 'm17'):
			if not picker_features[mode]:
				disabled.add(mode)
		if not picker_features['mdc1200']:
			disabled.add('mdc1200')
	if not args.dstar or args.variant != 'full' or 'p25' in disabled:
		disabled.add('dstar')
	if 'satellite' in args.with_modules:
		disabled.update(('dstar', 'm17'))
	if args.no_m17 or args.variant != 'full' or {'p25', 'nxdn', 'ysf'} <= disabled:
		disabled.add('m17')
	if args.no_mdc1200 or 'aprs' in disabled:
		disabled.add('mdc1200')
	dstar = 'dstar' not in disabled
	# P25 Phase 2 TDMA is in the plain full build too (Sean, Dec 12, 2026): the
	# style/theme deletions freed the flash it needs. DMR call replay is back on
	# in the plain build too (Sean, Dec 14, 2026: replay last call) -- whether
	# replay + Phase 2 fit RAM together is exactly what this build tests; the
	# link/stack-check is the proof. --p25-phase2 keeps working, keeps replay
	# off, and only adds the -p25p2 version suffix and the calibration profile;
	# the patch is applied once either way. Reduced variants and --without p25
	# stay Phase 1.
	phase2 = args.p25_phase2 or (args.variant == 'full' and 'p25' not in disabled)
	skip_patches = picker_skip_patches(picker_features)
	if dpmr_excluded(args.variant, args.p25_phase2, args.bench_tx_1p25m,
	                 args.no_dstar_tx_eq, picker_features):
		print('dPMR excluded from this extra/network-on variant (#285/#287); '
		      'the plain network-off build keeps it')
		skip_patches = skip_patches | {'dpmr-rx-tx.patch'}
	if sstv_excluded(args.variant, args.p25_phase2, args.bench_tx_1p25m,
	                 args.no_dstar_tx_eq, picker_features):
		print('SSTV excluded from this extra/network-on variant; '
		      'the plain network-off build keeps it')
		skip_patches = skip_patches | {'sstv-rx.patch'}
	prepare(tree, dstar, phase2, args.p25_phase2_calibration, ap.error,
	        skip_patches)
	run('python3', tree / 'tools/i18n.py', '--sync', cwd=tree)
	# The version is this repository's commit, the time its commit time: the patched tree is never committed
	version = out('git', 'rev-parse', '--short=8', 'HEAD', cwd=ROOT)
	git_time = out('git', 'log', '-1', '--format=%ct', 'HEAD', cwd=ROOT)
	p25_phase2_options = ()
	if phase2:
		if args.p25_phase2:
			version += '-p25p2'
		# DMR_REPLAY was the RAM trade for Phase 2 (docs/p25-phase2.md). The plain
		# full build now turns it back on (Sean, Dec 14, 2026) and lets the link
		# and stack-check prove whether both fit; the experimental --p25-phase2
		# image keeps it off, unchanged. AIR_RAW is already off by default.
		replay = 'n' if args.p25_phase2 else 'y'
		p25_phase2_options = ('CONFIG_P25=y', 'CONFIG_P25_TRUNK=y', f'CONFIG_DMR_REPLAY={replay}', 'CONFIG_AIR_RAW=n')
	# Reserve more main RAM for the private D-STAR build while keeping the host link and APRS enabled.
	dstar_options = ('CONFIG_NET_HTTP=n', 'CONFIG_SFR=n') if dstar or 'satellite' in args.with_modules or phase2 else ()
	# Network stack off in the plain full build (Sean, Dec 28, 2026): no PPP/IP gateway, so
	# NET_TCP/NET_KISS/MDNS/TFTP/TFTP_IDDB/DMR_CONTROL_STATION and the DMR air queue follow it
	# off (config/features.mk defaults; platform/hrc7000/config.mk takes PPP along). HOSTLINK,
	# DEBUGLINK, HOTSPOT and APRS stay on: the serial MMDVM hotspot, serial KISS TNC/iGate and
	# the CPS/debug-link settings path (DL_CMD_SETTINGS) do not use the IP stack. The reduced
	# variants and the experimental Phase 2 / bench images keep the stack, unchanged.
	network_options = ('CONFIG_DMR_IP_GATEWAY=n', 'CONFIG_NET_PPP=n') \
		if args.variant == 'full' and not args.p25_phase2 and not args.bench_tx_1p25m else ()
	eq_options = ('CONFIG_DSTAR_TX_EQ=n', 'BUILD=build/dm32-no-dstar-tx-eq') \
		if args.no_dstar_tx_eq else ()
	if args.no_dstar_tx_eq:
		version += '-no-dstar-tx-eq'
	variant = ('VARIANT=' + args.variant,) if args.variant != 'full' else ()
	bench_options = ()
	if args.bench_tx_1p25m:
		variant_suffix = '' if args.variant == 'full' else '-' + args.variant
		bench_options = (f'BUILD=build/dm32{variant_suffix}-bench-1p25m',)
		version += '-bench-1p25m'
	custom = args.without or args.with_modules or not args.dstar or args.no_m17 or args.no_mdc1200 or bench_options or args.p25_phase2 or args.no_dstar_tx_eq
	preset = 'custom' if custom else args.variant
	if picker_features is not None:
		preset = picker_make_preset(picker_name)
	options = {name: 'n' for key, name in OPTIONAL_MODULES.items() if key in disabled}
	options['M17'] = 'n' if 'm17' in disabled else 'y'
	options['MDC1200'] = 'n' if 'mdc1200' in disabled else 'y'
	options['DSTAR'] = 'y' if dstar else 'n'
	options.update({name: 'y' if key in args.with_modules or (key in SIGNAL_MODULES and key not in disabled)
	                else 'n' for key, name in EXPERIMENTAL_MODULES.items()})
	run('make', '-j%d' % args.jobs, 'BOARD=dm32', 'CROSS=' + args.cross, 'GITVERSION=' + version,
	    'GITDIRTY=', 'RFOUNDRY_GIT_TIME=' + git_time, 'RFOUNDRY_PRESET=' + preset, *variant, *bench_options,
	    *(f'CONFIG_{name}={value}' for name, value in options.items()), *dstar_options, *network_options, *eq_options, *p25_phase2_options,
	    *(picker_config_options(picker_features) if picker_features is not None else ()), 'all', 'stack-check', cwd=tree)


if __name__ == '__main__':
	main()
