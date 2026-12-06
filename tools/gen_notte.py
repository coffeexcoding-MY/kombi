#!/usr/bin/env python3
"""gen_notte.py - writes apps/cluster_themes/hud/layouts/notte.json

The Notte theme (Dec 5 2026): a chrome-ringed rev counter in the middle (a charcoal scale band, yellow and red zones with
glowing arcs, a hub with its own chrome ring, the speed, its unit, the gear in a box, the
gearbox's AUTO / MANUAL under it), the tach passing behind the bottom panel's border; a header band whose blue-lit foot
sweeps up round the bezel (the drive mode left; the range and the clock right). Left panel: Waze's map ("Show Waze map
inside the theme"; the next turn's card over it while a route sends turns), or four readings (oil, coolant, intake,
outside). Right panel: now playing (an art tile with a note, the song, the artist, the progress). Temperature pods at
the sides (coolant left, oil right: a scale's ribbon). Along the bottom: the fuel, boost (intake with
Show boost off) and oil pressure.

Four effect layers (shaders.js): nobase the backdrop, notach the rev counter, noneedle the needle (over the numbers),
nobars the bottom gauges; the pods are a picture (twice, mirrored). Every word and number is a text layer.

    python3 tools/gen_notte.py .
"""
import json
import math
import sys

W, H = 1920, 660
CX, CY = 960, 318                  # the tach's centre
RO, RF = 306, 281.85               # the bezel's outer radius, the face's (the chrome is 16 px across the top)
BY = 546                           # the bottom panel's top border (the tach passes behind it)
FAST = 45


def build(fonts):
    cell = lambda f: fonts[f]['cellHeight']
    widgets = []

    def text(id_, x, ymid, w, t, font, color='fg', align='center', **kw):
        x0 = x if align == 'left' else x - w if align == 'right' else x - w / 2.0
        d = {'id': id_, 'type': 'text', 'z': 5, 'x': int(round(x0)), 'y': int(round(ymid - cell(font) / 2.0)), 'w': int(w),
             'h': cell(font), 'text': t, 'font': font, 'color': color, 'align': align}
        d.update({k: v for k, v in kw.items() if v is not None})
        widgets.append(d)

    def icon(id_, name, cx, cy, sz, color='icon', **kw):
        d = {'id': id_, 'type': 'icon', 'icon': name, 'z': 5, 'x': int(round(cx - sz / 2.0)), 'y': int(round(cy - sz / 2.0)),
             'w': sz, 'h': sz, 'color': color}
        d.update({k: v for k, v in kw.items() if v is not None})
        widgets.append(d)

    CARD = [214, 234, 470, 326]
    TILE = [1296, 250, 176]
    PROG = [1296, 1704, 458]
    # --- the effect layers: the backdrop (the map in the left panel), the rev counter, the needle, the pods, the gauges
    widgets.append({'id': 'base', 'type': 'nobase', 'class': 'content', 'z': 0, 'x': 0, 'y': 0, 'w': W, 'h': H, 'conn': 0,
                    'geo': [CX, CY, RO, BY], 'card': CARD, 'tile': TILE, 'prog': PROG,
                    'hole': [176, 158, 524, 356], 'holeWhen': 'mapUp', 'holeInset': 0, 'holeAim': [0.5, 0.5]})
    widgets.append({'id': 'tach', 'type': 'notach', 'class': 'content', 'z': 1, 'x': CX - RO - 2, 'y': CY - RO - 2,
                    'w': 2 * RO + 4, 'h': BY - (CY - RO - 2), 'conn': 0, 'tach': [CX, CY, RO], 'cut': BY})
    NR = int(math.ceil(RF)) + 3
    widgets.append({'id': 'needle', 'type': 'noneedle', 'class': 'content', 'z': 6, 'x': CX - NR, 'y': CY - NR, 'w': 2 * NR,
                    'h': BY - (CY - NR), 'conn': 1, 'tach': [CX, CY, RF], 'cut': BY})
    # the pods: a picture (hud/pics/notte_pod.json, drawn on the Mac from the approved mockup), mirrored for the right
    widgets.append({'id': 'pod_l', 'type': 'icon', 'icon': 'picture', 'pic': 'notte_pod', 'class': 'content', 'z': 1, 'x': 0,
                    'y': 226, 'w': 200, 'h': 296, 'own': True, 'conn': 2})
    widgets.append({'id': 'pod_r', 'type': 'icon', 'icon': 'picture', 'pic': 'notte_pod', 'flip': True, 'class': 'content', 'z': 1,
                    'x': W - 200, 'y': 226, 'w': 200, 'h': 296, 'own': True, 'conn': 1})
    # the reading's mark on each pod's ribbon: the ribbon's middle and width down the panel (the mockup's own curve)
    def spline(pts, n=24):
        out = []
        for i in range(len(pts) - 1):
            p0, p1, p2, p3 = pts[max(i - 1, 0)], pts[i], pts[i + 1], pts[min(i + 2, len(pts) - 1)]
            for q in range(n):
                t = q / n
                out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * t + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * t * t
                                        + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * t ** 3) for j in (0, 1)))
        return out + [pts[-1]]
    cen = spline([(13 + x * 0.66, 199.5 + y * 0.73) for x, y in ((116, 62), (74, 80), (46, 108), (32, 145), (45, 228), (58, 300),
                                                                 (80, 362), (104, 388), (132, 398))])
    wid = lambda t: 0.73 * (6 + 16 * t / 0.08 if t < 0.08 else 22 if t < 0.36 else 22 - 9 * (t - 0.36) / 0.52 if t < 0.88
                            else max(2.0, 13 - 80 * (t - 0.88)))
    curve, last = [], 0
    for i, (x, y) in enumerate(cen):
        if y >= 250 and y - last >= 6:
            curve.append([round(y, 1), round(x, 1), round(wid(i / (len(cen) - 1.0)), 1)])
            last = y
    widgets.append({'id': 'mark_l', 'type': 'nomark', 'class': 'content', 'z': 2, 'x': 16, 'y': 240, 'w': 110, 'h': 256, 'conn': 2,
                    'curve': curve, 'pod': {'signal': 'coolant', 'us': [270, 195, 120], 'metric': [130, 90, 50]}})
    widgets.append({'id': 'mark_r', 'type': 'nomark', 'class': 'content', 'z': 2, 'x': W - 126, 'y': 240, 'w': 110, 'h': 256, 'conn': 1,
                    'curve': curve, 'pod': {'flip': True, 'signal': 'oil', 'us': [300, 210, 120], 'metric': [150, 100, 50]}})
    bars = [
        {'x0': 638, 'x1': 926, 'y': 639, 'signal': 'boost', 'min': 0, 'max': 2.758, 'alt': 'intake', 'altMin': 0, 'altMax': 100,
         'altWhen': 'showBoost'},
        {'x0': 998, 'x1': 1286, 'y': 639, 'signal': 'oilP', 'min': 0, 'max': 6.205},
    ]
    widgets.append({'id': 'bars', 'type': 'nobars', 'class': 'content', 'z': 1, 'x': 180, 'y': 556, 'w': 1140, 'h': H - 556,
                    'conn': 0, 'fuel': [290, 560, 586, 614], 'bars': bars, 'div': [CX, 568, 640]})

    # --- the rev counter: 0..8 round the band (8 red), 1/min x1000 curved over the hub, the speed, its unit, the gear's box
    rr = 219.7
    for k in range(9):
        a = math.radians(-128 + 30 * k)
        text('n%d' % k, CX + rr * math.sin(a), CY - rr * math.cos(a), 72, str(k), 'no_num', 'red8' if k == 8 else 'fg', rate=60000)
    # "1/min x1000" curved along the gap between the hub and the band: a picture (tools/gen_notte_pics.py)
    widgets.append({'id': 'rpm_u', 'type': 'icon', 'icon': 'picture', 'pic': 'notte_rpm', 'z': 5, 'x': CX - 75, 'y': CY - 172 - 14 - 1,
                    'w': 150, 'h': 46})
    text('speed', CX, 267, 250, '{{speed}}', 'no_spd', 'fg', rate=FAST, own=True)
    text('speed_u', CX, 330, 80, '{{u:speedLc}}', 'no_mph', 'soft')
    # the gear alone in its box (P, R or N out of drive)
    text('gear', CX, 392, 110, '{{gearnum}}', 'no_gear', 'fg', rate=FAST)
    text('progW', CX, 446, 130, '{{progWord}}', 'no_word', 'soft')

    # --- the header: the drive mode left; the range and the clock right
    text('mode', 440, 97, 320, '{{mode}}', 'no_head', 'fg')
    icon('fuel_h', 'fuel', 1312, 97, 36)
    text('range', 1338, 98, 150, '{{range}} {{u:distLc}}', 'no_head', 'fg', 'left')
    text('clock', 1506, 98, 136, '{{time}} {{ampm}}', 'no_head', 'fg', 'left')

    # --- the left panel: Waze's map with the next turn's card, or four readings
    text('veh_h', 456, 190, 200, 'Vehicle', 'no_panel', 'fg', showWhen='!mapUp', rate=500)
    widgets.append({'id': 'turn', 'type': 'nav', 'z': 5, 'x': CARD[0] + 14, 'y': CARD[1] + 10, 'w': 230, 'h': 72, 'color': 'fg',
                    'align': 'left', 'toggle': '!navDirections=off'})
    cells = [('oil', 'OIL TEMP', '{{oil}}', 345, 0), ('coolant', 'COOLANT', '{{coolant}}', 566, 0),
             ('intake', 'INTAKE', '{{intake}}', 345, 1), ('outside', 'OUTSIDE', '{{ambientN}}', 566, 1)]
    for key, lab, val, cx, row in cells:
        ly, vy = 282 + 112 * row, 320 + 112 * row          # each pair centred in its cell of the grid (Dec 6 2026)
        hide = True if row == 0 and cx < 455 else None         # under the turn card while a turn shows
        text('r_%s_l' % key, cx, ly, 200, lab, 'no_rlab', 'muted', showWhen='!mapUp', rate=500, navHide=hide)
        text('r_%s_v' % key, cx + 18, vy, 110, val, 'no_rval', 'fg', 'right', showWhen='!mapUp', rate=500, navHide=hide)
        text('r_%s_u' % key, cx + 22, vy + 3, 40, '{{u:temp}}', 'no_unit', 'soft', 'left', showWhen='!mapUp', rate=500, navHide=hide)

    # --- the right panel: now playing (heading, art tile, song and its progress centred down the panel, Dec 6 2026)
    text('np_h', 1500, 220, 220, 'Now Playing', 'no_panel', 'fg', rate=60000)
    icon('note', 'note', TILE[0] + TILE[2] / 2.0, TILE[1] + TILE[2] / 2.0, 72, 'accent')
    text('song', 1494, TILE[1] + 44, 232, '{{mediaTitle}}', 'no_title', 'fg', 'left', ellipsis=True)
    text('artist', 1494, TILE[1] + 84, 232, '{{mediaArtist}}', 'no_artist', 'soft', 'left', ellipsis=True)
    text('idle', 1494, TILE[1] + 64, 232, 'Nothing playing', 'no_artist', 'muted', 'left', showWhen='!media', rate=1000)
    text('t_el', PROG[0], PROG[2] + 26, 80, '{{mediaElapsed}}', 'no_time', 'times', 'left')
    text('t_left', PROG[1], PROG[2] + 26, 80, '{{mediaLeft}}', 'no_time', 'times', 'right')

    # --- the pods' scales: coolant left, oil right; in degrees F or C as the readings show
    def pod(side, marks, icon_name, isz):
        X = (lambda x: x) if side == 'l' else (lambda x: W - x)
        for us, (hot, mid, cold), unit in ((True, marks[0], '°F'), (False, marks[1], '°C')):
            tg = 'uTemp=us' if us else 'uTemp=metric'
            sfx = side + ('f' if us else 'c')
            text('p_hot_' + sfx, X(100.4), 269.6, 50, hot, 'no_pnum', 'hot', toggle=tg, rate=60000)
            text('p_unit_' + sfx, X(94.5), 313.4, 40, unit, 'no_punit', 'fg', toggle=tg, rate=60000)
            text('p_mid_' + sfx, X(96.5), 362.3, 50, mid, 'no_pnum', 'fg', toggle=tg, rate=60000)
            text('p_cold_' + sfx, X(105.7), 463.0, 50, cold, 'no_pnum', 'fg', toggle=tg, rate=60000)
        icon('p_icon_' + side, icon_name, X(94.5), 413.4, isz)
    pod('l', (('270', '195', '120'), ('130', '90', '50')), 'coolant', 36)
    pod('r', (('300', '210', '120'), ('150', '100', '50')), 'oilcan', 38)

    # --- the bottom: the fuel's pump and marks; boost (or intake) and oil pressure
    icon('fuel_b', 'fuel', 228, 598, 54)
    for v, x in (('0', 292), ('1/2', 423), ('1', 552)):
        text('f_' + v.replace('/', ''), x, 638, 40, v, 'no_fuel', 'fg', rate=60000)
    for key, cx, ic, lab, val, unit, tg in (('boost', 790, 'turbo', 'Boost', '{{boost}}', '{{u:boostLc}}', 'showBoost'),
                                           ('intake', 790, 'intake', 'Intake', '{{intake}}', '{{u:temp}}', '!showBoost'),
                                           ('oilP', 1150, 'oilcan', 'Oil Pressure', '{{oilP}}', '{{u:boostLc}}', None)):
        icon('b_%s_i' % key, ic, cx - 126, 588, 46, toggle=tg)
        text('b_%s_l' % key, cx + 6, 568, 220, lab, 'no_lab', 'label', toggle=tg, rate=60000)
        text('b_%s_v' % key, cx + 14, 603, 130, val, 'no_val', 'fg', 'right', toggle=tg, rate=FAST if key == 'boost' else None)
        text('b_%s_u' % key, cx + 21, 607, 60, unit, 'no_unit', 'soft', 'left', toggle=tg)

    # --- the strip: covered, nothing in it; BMW's gear and programme block left clear
    widgets += [
        {'id': 'strip_cover_l', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 0, 'y': 660, 'w': 1214, 'h': 60,
         'color': 'bg', 'stripRow': 'l'},
        {'id': 'strip_cover_r', 'type': 'fill', 'class': 'content', 'z': 0, 'x': 1525, 'y': 660, 'w': 395, 'h': 60,
         'color': 'bg', 'stripRow': 'r'},
    ]
    # connections: the backdrop, the tach and the middle on 0; the right side (and the needle) on 1; the left side on 2
    for w in widgets:
        if 'conn' in w or w['id'].startswith('strip'):
            continue
        if w['x'] >= 1215:
            w['conn'] = 1
        elif w['x'] + w['w'] <= 705:
            w['conn'] = 2
    for w in widgets:
        if w['type'] == 'text' and 'rate' not in w and not w.get('own'):
            toks = [t.split('}}')[0] for t in w['text'].split('{{')[1:]]
            if any(t in ('oil', 'intake', 'oilP', 'coolant', 'mode', 'range', 'mediaTitle', 'mediaArtist', 'mediaElapsed',
                         'mediaLeft', 'progWord', 'ambientN', 'time') for t in toks):
                continue
            w['rate'] = 2000 if all(t.startswith('u:') for t in toks) else 1000
    return {
        'schemaVersion': 2,
        'name': 'Notte',
        'theme': 'notte',
        'mapLive': True,
        '_about': 'A chrome-ringed rev counter between Waze\'s map (or four readings) and now playing, temperature pods at '
                  'the sides, the fuel, boost and oil pressure along the bottom; generated by tools/gen_notte.py (edit that and '
                  'regenerate): nobase draws the backdrop and the panels, notach the rev counter, noneedle the needle, nobars '
                  'the bottom gauges; the pods are a picture. Nothing in the strip.',
        'widgets': widgets,
    }


if __name__ == '__main__':
    root = sys.argv[1] if len(sys.argv) > 1 else '.'
    fdir = root + '/apps/cluster_themes/hud/fonts/'
    names = ('no_num', 'no_spd', 'no_mph', 'no_gear', 'no_word', 'no_head', 'no_panel', 'no_pnum',
             'no_punit', 'no_fuel', 'no_lab', 'no_val', 'no_unit', 'no_rlab', 'no_rval', 'no_title', 'no_artist', 'no_time')
    fonts = {}
    for f in names:
        j = json.load(open(fdir + f + '.json'))
        fonts[f] = {'cellHeight': j['cellHeight'], 'glyphs': j['glyphs']}
    path = root + '/apps/cluster_themes/hud/layouts/notte.json'
    with open(path, 'w') as f:
        json.dump(build(fonts), f, indent=2)
    print('wrote ' + path)
