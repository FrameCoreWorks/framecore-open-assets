"""Button Sounds (joshwcomeau/button-sounds): 55 recorded clicks and toggles, MIT, pinned commit.

Josh W. Comeau recorded real keyboards, mice, gamepads, toggles and latches (two sets, synth-on/off, are synthesised)
and released the audio files under the MIT licence. Each sound is one sprite file: 1000 ms of silence, then a "down"
(press) sample every second for 190 ms and an "up" (release) sample 200 ms later for 790 ms, with 4 to 8 pairs per
sound (upstream `docs/raw-audio-files.md` and `package/src/core/sprite-data.ts`). The index below was read from that
pinned tree on 2026-12-07, so a search makes no request; a download reads one WAV or MP3 from
raw.githubusercontent.com. `runtime.py slice` cuts a downloaded sprite into single press/release files.
"""
import re

from core import asset, variant

PIN = '0bd72bd34e58ad6a7f2c1d4f2e42102b6bc62802'
REPO = 'https://github.com/joshwcomeau/button-sounds'
BASE = f'https://raw.githubusercontent.com/joshwcomeau/button-sounds/{PIN}/package/'
LICENSE_URL = f'{REPO}/blob/{PIN}/LICENSE'
CREATOR = 'Josh W. Comeau'
NOTICE = 'Copyright (c) 2026-present Josh Comeau'
SILENCE_MS, DOWN_MS, UP_OFFSET_MS, UP_MS = 1000, 190, 200, 790

# (id, pairs, upstream category, title). Pairs from sprite-data.ts; titles follow the upstream playground, with two
# upstream copy-paste titles corrected from the id (asus-kbd-hard/medium, mx-master-3).
SOUNDS = (
    ('asus-kbd-hard', 5, 'keyboard', 'ASUS keyboard (hard)'),
    ('asus-kbd-medium', 6, 'keyboard', 'ASUS keyboard (medium)'),
    ('asus-kbd-soft', 8, 'keyboard', 'ASUS keyboard (soft)'),
    ('asus-kbd-space', 6, 'keyboard', 'ASUS keyboard (space)'),
    ('asus-mouse', 7, 'mouse', 'ASUS mouse'),
    ('camera-latch', 5, 'misc', 'Camera latch'),
    ('carson-microflip', 5, 'misc', 'Carson MicroFlip'),
    ('ergo-mx', 6, 'mouse', 'Logitech MX Ergo trackball mouse'),
    ('guitar-toggle-off', 6, 'toggle', 'Guitar toggle (off)'),
    ('guitar-toggle-on', 6, 'toggle', 'Guitar toggle (on)'),
    ('halo-hard', 6, 'keyboard', 'NuPhy Halo75 V2 (vigorous)'),
    ('halo-shift', 7, 'keyboard', 'NuPhy Halo75 V2 (shift)'),
    ('halo-soft', 6, 'keyboard', 'NuPhy Halo75 V2 (gentle)'),
    ('halo-space', 7, 'keyboard', 'NuPhy Halo75 V2 (space)'),
    ('heated-blanket', 7, 'misc', 'Heated blanket'),
    ('hi75-hard', 6, 'keyboard', 'EPOMAKER x LEOBOG Hi75 (hard)'),
    ('hi75-knob', 8, 'keyboard', 'EPOMAKER x LEOBOG Hi75 (knob)'),
    ('hi75-medium', 8, 'keyboard', 'EPOMAKER x LEOBOG Hi75 (medium)'),
    ('hi75-soft', 7, 'keyboard', 'EPOMAKER x LEOBOG Hi75 (gentle)'),
    ('hi75-space', 6, 'keyboard', 'EPOMAKER x LEOBOG Hi75 (space)'),
    ('iidx', 4, 'gamepad', 'Beatmania IIDX buttons'),
    ('kvm-switch', 5, 'misc', 'KVM switch'),
    ('led-blacklight', 4, 'misc', 'LED blacklight'),
    ('lock-closed', 5, 'toggle', 'Lock (closed)'),
    ('lock-open', 6, 'toggle', 'Lock (open)'),
    ('low-thumps', 6, 'misc', 'Rubber buttons'),
    ('mx-master-3', 4, 'mouse', 'Logitech MX Master 3 mouse'),
    ('popper-dice', 5, 'misc', 'Dice popper'),
    ('popper-empty', 5, 'misc', 'Dice popper (empty)'),
    ('ps5-clicky', 7, 'gamepad', 'PS5 controller (clicky)'),
    ('ps5-double', 8, 'gamepad', 'PS5 controller (double)'),
    ('ps5-dull', 7, 'gamepad', 'PS5 controller (dull)'),
    ('ps5-paddle', 6, 'gamepad', 'PS5 controller (paddle)'),
    ('ps5-snappy', 8, 'gamepad', 'PS5 controller (snappy)'),
    ('raddy-high', 6, 'misc', 'Raddy radio (high)'),
    ('raddy-low', 5, 'misc', 'Raddy radio (low)'),
    ('raddy-medium', 6, 'misc', 'Raddy radio (medium)'),
    ('rival-3', 7, 'mouse', 'SteelSeries Rival 3 (left click)'),
    ('rival-3-middle', 6, 'mouse', 'SteelSeries Rival 3 (middle click)'),
    ('sd-clicky', 4, 'gamepad', 'Steam Deck (clicky)'),
    ('sd-distorted', 5, 'gamepad', 'Steam Deck (distorted)'),
    ('sd-metallic', 7, 'gamepad', 'Steam Deck (metallic)'),
    ('sd-resonant', 6, 'gamepad', 'Steam Deck (resonant)'),
    ('sd-squelchy', 6, 'gamepad', 'Steam Deck (squelchy)'),
    ('sd-standard', 7, 'gamepad', 'Steam Deck (standard)'),
    ('synth-off', 8, 'toggle', 'Synthesised button (off)'),
    ('synth-on', 8, 'toggle', 'Synthesised button (on)'),
    ('tonal-off', 4, 'toggle', 'Tonal toggle (off)'),
    ('tonal-on', 4, 'toggle', 'Tonal toggle (on)'),
    ('treadmill-flinty', 4, 'misc', 'Treadmill remote (flinty)'),
    ('treadmill-pitched', 4, 'misc', 'Treadmill remote (pitched)'),
    ('treadmill-sharp', 4, 'misc', 'Treadmill remote (sharp)'),
    ('uhk-medium', 7, 'keyboard', 'UHK60 keyboard (medium)'),
    ('uhk-soft', 6, 'keyboard', 'UHK60 keyboard (gentle)'),
    ('uhk-space', 4, 'keyboard', 'UHK60 keyboard (space)'),
)
SYNONYMS = {
    'keyboard': 'keyboard key keys keystroke keystrokes typing type typewriter mechanical',
    'mouse': 'mouse click clicks trackball',
    'gamepad': 'gamepad controller game gaming joystick',
    'toggle': 'toggle switch flip latch',
    'misc': 'device gadget',
}
COMMON = 'button buttons click clicks press release tap ui interface'


def words(text):
    return {w for w in re.split(r'[^a-z0-9]+', str(text).lower()) if w}


def sprite(pairs):
    down = [[SILENCE_MS * n, DOWN_MS] for n in range(1, pairs + 1)]
    return {'layout': 'button-sounds/1', 'pairs': pairs, 'down_ms': down,
            'up_ms': [[start + UP_OFFSET_MS, UP_MS] for start, _ in down]}


def search(client, query, category, limit):
    terms = words(query)
    ranked = []
    for sid, pairs, kind, title in SOUNDS:
        name = words(sid) | words(title)
        group = words(kind + ' ' + SYNONYMS[kind])
        hit = 3 * len(terms & name) + 2 * len(terms & group) + len(terms & words(COMMON))
        if terms and not hit:
            continue
        ranked.append((-hit, sid, pairs, kind, title))
    out = []
    for _, sid, pairs, kind, title in sorted(ranked)[:limit]:
        layout = sprite(pairs)
        notes = [f'MIT licence: commercial use allowed; keep the notice "{NOTICE}" and the MIT permission text with '
                 'the sound files you ship (a credit line in the film itself is not required).',
                 f'Sprite file: {SILENCE_MS} ms of silence, then {pairs} press samples ({DOWN_MS} ms) each followed '
                 f'200 ms later by a release sample ({UP_MS} ms). Run `runtime.py slice` on the downloaded file to '
                 'get single press/release files.']
        if sid.startswith('synth-'):
            notes.append('Synthesised, not recorded.')
        out.append(asset('buttonsounds', sid, title, CREATOR, f'{REPO}/tree/{PIN}',
                         [variant(BASE + f'audio/{sid}.wav', f'{sid}.wav', format='WAV 48 kHz stereo (32-bit float)',
                                  sprite=layout),
                          variant(BASE + f'assets/{sid}.mp3', f'{sid}.mp3', format='MP3 192 kbps stereo',
                                  sprite=layout)],
                         LICENSE_URL, category, notes, license_id='MIT'))
    return out
