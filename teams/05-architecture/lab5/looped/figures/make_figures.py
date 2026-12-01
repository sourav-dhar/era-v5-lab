#!/usr/bin/env python3
"""The README's figures, light and dark:  python figures/make_figures.py  (needs fonttools and brotli, see svgkit.py)

loop      the Inkling loop: prelude, the middle layers run 3 times with a gated message between passes, coda
bpb       held-out bits per byte against the number of passes, released model and variable-loop model
speed     decode speed against the number of passes, released model
screen    the Mac early screen: R, AR, IM (held-out bpb at step 0 and 300, step time), with the no-ranking caveat
map       what is in this note: the result in the repository, the log in the release asset

Every number drawn is read from a results file in this folder, never typed in:
  inkling2_mini/results/summary_tables.json   bpb and its 95% interval of the released model, speed and layer visits
  inkling2_mini/results/followups_numbers.json   the same for the variable-loop model, and the 3-to-1 pass increase
  inkling2_mini/results/meta_loop_released_iq4nl.json   the layer layout and the declared pass count
  screen/results/summary.json   the early screen (made by screen/build_summary.py)
  logs.sha256   the files of the log tarball (LOGS.md)
The loop figure moves only under prefers-reduced-motion: no-preference; its static frame is complete.
--static writes the loop figure without any animation (for previews and tests).
"""
from __future__ import annotations

import argparse, json
from pathlib import Path

import svgkit as kit
from svgkit import Svg, header, dot, est

HERE = Path(__file__).resolve().parent
LOOPED = HERE.parent
RES = LOOPED / 'inkling2_mini' / 'results'
PASSES = ['1', '2', '3', '4', '5', '6']


def load() -> dict:
    j = lambda p: json.loads((p).read_text(encoding='utf-8'))
    tables, follow = j(RES / 'summary_tables.json'), j(RES / 'followups_numbers.json')
    meta, extra = j(RES / 'meta_loop_released_iq4nl.json'), j(RES / 'a1_extra_stats.json')
    screen = j(LOOPED / 'screen' / 'results' / 'summary.json')
    logs = [line.split(None, 1)[1].strip() for line in (LOOPED / 'logs.sha256').read_text().splitlines() if line.strip()]
    rel = {t: dict(point=tables['bootstrap'][t]['pooled_point'], lo=tables['bootstrap'][t]['pooled'][0],
                   hi=tables['bootstrap'][t]['pooled'][1]) for t in PASSES}
    var = {t: follow['v1_bpb'][t]['pooled'] for t in PASSES}
    d = dict(
        rel=rel, var=var,
        rel_1_over_3=follow['v1d_rel_increase_3_to_1']['released_iq4nl']['pooled'], var_1_over_3=follow['v1_rel_vs_3']['1']['pooled'],
        layers=meta['inkling2_loop.block_count'], start=meta['inkling2_loop.loop.start'],
        end=meta['inkling2_loop.loop.end'], count=meta['inkling2_loop.loop.count'],
        gate_rank=meta['inkling2_loop.loop.gate_rank'], varying=meta['inkling2_loop.loop.varying'],
        tg={t: tables['a2'][t]['tg_tps_mean'] for t in PASSES}, visits={t: tables['a2'][t]['layer_visits'] for t in PASSES},
        speed_ratio=extra['a2_fit']['tg_tps_mean']['speed_ratio_1p_over_3p'],
        screen=screen, logs=logs)
    return d


def fmt(x, n=3):
    return f'{x:.{n}f}'


def sig(x, n=3):
    return f'{x:+.1f}'


# ---------------------------------------------------------------------------------------------------------- loop
def arrow(s, x, y, col, d='right', w=1.5):
    """An open arrowhead whose tip is at (x, y)."""
    pts = {'right': [(x - 8, y - 4), (x, y), (x - 8, y + 4)], 'down': [(x - 4, y - 8), (x, y), (x + 4, y - 8)]}[d]
    s.add('<path d="M' + ' L'.join(f'{a:.1f} {b:.1f}' for a, b in pts) +
          f'" stroke="{col}" stroke-width="{w}" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')


def gate(s, x, y, col, cls=''):
    s.add(f'<g{cls}><rect x="{x - 9:.1f}" y="{y - 9:.1f}" width="18" height="18" rx="5" fill="{s.p["bg"]}" stroke="{col}" '
          f'stroke-width="2"/><circle cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="{col}"/></g>')


def loop(theme, static, d):
    s = Svg(theme, 424)
    p = s.p
    n, a, b, k = d['layers'], d['start'], d['end'], d['count']
    pre, core, coda = a, b - a, n - b
    visits = pre + core * k + coda
    assert k == 3, 'the drawing has three passes'
    assert visits == d['visits'][str(k)], 'layer visits of the 3-pass run do not match the speed table'
    header(s, 'INKLING 2 MINI · THE LOOP',
           f'A middle block that runs {k} times',
           f'{n} layers: a prelude of {pre}, a core of {core} that runs {k} passes, a coda of {coda}; '
           f'{visits} layer visits per token at {k} passes')
    x_pre, w_pre, x_core, w_core, x_coda, w_coda = 36, 118, 210, 380, 700, 144
    lane_h, lane_gap, y0 = 40, 26, 130
    lanes = [y0 + i * (lane_h + lane_gap) for i in range(k)]
    top, bottom = lanes[0], lanes[-1] + lane_h
    cols = [p['navy'], p['brass'], p['green']]
    grey = p['muted']
    xg = x_core + w_core
    xbus = xg + 24
    cy = lambda i: lanes[i] + lane_h / 2

    def box(x, w, label, sub):
        s.add(f'<rect x="{x}" y="{top}" width="{w}" height="{bottom - top}" rx="12" fill="{p["card"]}" stroke="{p["line"]}"/>'
              f'<rect x="{x}" y="{top + 16}" width="3" height="{bottom - top - 32}" rx="1.5" fill="{p["accent"]}"/>')
        s.text(x + 20, (top + bottom) / 2 - 4, label, 'lab2')
        s.text(x + 20, (top + bottom) / 2 + 14, sub, 'sl')

    box(x_pre, w_pre, 'Prelude', f'layers 0 to {a - 1}')
    box(x_coda, w_coda, 'Coda', f'layers {b} to {n - 1}')
    # the prelude output starts every pass
    xs = x_pre + w_pre
    s.add(f'<path d="M{xs} {cy(1):.1f} H{xs + 30} M{xs + 30} {cy(0):.1f} V{cy(2):.1f}" stroke="{grey}" stroke-width="1.5" fill="none"/>')
    for i in range(k):
        s.add(f'<path d="M{xs + 30} {cy(i):.1f} H{x_core - 6}" stroke="{grey}" stroke-width="1.5" fill="none"/>')
        arrow(s, x_core - 2, cy(i), grey)
    # the coda reads the last pass
    s.add(f'<path d="M{xg + 2} {cy(2):.1f} H{x_coda - 6}" stroke="{grey}" stroke-width="1.5" fill="none"/>')
    arrow(s, x_coda - 2, cy(2), grey)
    # the message bank: outputs of passes 1 and 2 go onto a bus; a gate on the branch below each source feeds the next pass
    gap = lambda i: lanes[i] - lane_gap / 2
    x_in, x_gate = xg - 50, xg - 100
    s.add(f'<path d="M{xg + 2} {cy(0):.1f} H{xbus} V{gap(2):.1f} M{xg + 2} {cy(1):.1f} H{xbus}" stroke="{grey}" '
          f'stroke-width="1.5" fill="none" stroke-linecap="round"/>')
    for yy in (cy(0), cy(1)):
        s.add(f'<circle cx="{xbus}" cy="{yy:.1f}" r="3" fill="{grey}"/>')
    s.text(xbus + 12, (cy(0) + cy(1)) / 2 + 3, 'bank', 'ax')
    for i in (1, 2):
        s.add(f'<path d="M{xbus} {gap(i):.1f} H{x_in} V{lanes[i] - 4:.1f}" stroke="{grey}" stroke-width="1.5" fill="none" '
              f'stroke-linecap="round" stroke-linejoin="round"/>')
        arrow(s, x_in, lanes[i] - 1, grey, 'down')
        gate(s, x_gate, gap(i), grey)
    # the three passes, and (animated only) the highlight of the pass and of the message into it
    for i, y in enumerate(lanes):
        s.add(f'<rect x="{x_core}" y="{y}" width="{w_core}" height="{lane_h}" rx="10" fill="{p["card"]}" stroke="{p["line"]}"/>'
              f'<rect x="{x_core}" y="{y + 12}" width="3" height="{lane_h - 24}" rx="1.5" fill="{cols[i]}"/>')
        s.text(x_core + 20, y + lane_h / 2 - 3, f'Pass {i + 1}', 'lab2')
        s.text(x_core + 20, y + lane_h / 2 + 13, f'layers {a} to {b - 1}', 'sl')
        if not static:
            s.add(f'<rect class="hl h{i + 1}" x="{x_core - 1}" y="{y - 1}" width="{w_core + 2}" height="{lane_h + 2}" rx="11" '
                  f'fill="{cols[i]}" fill-opacity=".14" stroke="{cols[i]}" stroke-width="2" opacity="0"/>')
            if i:
                s.add(f'<g class="hl h{i + 1}" opacity="0"><path d="M{xbus} {gap(i):.1f} H{x_in} V{lanes[i] - 4:.1f}" '
                      f'stroke="{cols[i]}" stroke-width="2.5" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>')
    s.text(36, bottom + 34, 'The prelude output starts every pass. Each pass after the first also gets a gated message built from the outputs',
           'lab', maxw=808)
    s.text(36, bottom + 52, f'of the passes before it. The coda reads the last pass. In the released file the gate has rank '
                            f'{d["gate_rank"]} and the declared pass count is {k}.', 'lab', maxw=808)
    ly = bottom + 88
    x = 36
    for kind, label in (('box', 'prelude and coda: once'), ('gate', 'gate on a message'),
                        ('bus', 'message bank: earlier passes'), ('hl', 'highlight: the current pass')):
        if kind == 'hl' and static:
            continue
        if kind == 'box':
            s.add(f'<rect x="{x}" y="{ly - 10}" width="14" height="14" rx="4" fill="{p["card"]}" stroke="{p["line"]}"/>'
                  f'<rect x="{x}" y="{ly - 7}" width="3" height="8" rx="1.5" fill="{p["accent"]}"/>')
        elif kind == 'gate':
            s.add(f'<rect x="{x}" y="{ly - 10}" width="14" height="14" rx="4" fill="{p["bg"]}" stroke="{grey}" stroke-width="2"/>'
                  f'<circle cx="{x + 7}" cy="{ly - 3}" r="2" fill="{grey}"/>')
        elif kind == 'bus':
            s.add(f'<circle cx="{x + 7}" cy="{ly - 3}" r="3" fill="{grey}"/><path d="M{x + 7} {ly - 12} V{ly + 6}" stroke="{grey}" '
                  f'stroke-width="1.5"/>')
        else:
            s.add(f'<rect x="{x}" y="{ly - 10}" width="14" height="14" rx="4" fill="{p["navy"]}" fill-opacity=".14" '
                  f'stroke="{p["navy"]}" stroke-width="2"/>')
        s.text(x + 22, ly, label, 'lab')
        x += 22 + est(label, 'lab') + 30
    css = ''
    if not static:
        css = ('@media (prefers-reduced-motion:no-preference){'
               '@keyframes step{0%{opacity:0}4%{opacity:1}29%{opacity:1}33.3%{opacity:0}100%{opacity:0}}'
               '.hl{animation:step 6s ease-in-out infinite}.h2{animation-delay:2s}.h3{animation-delay:4s}}'
               '@media (prefers-reduced-motion:reduce){.hl{animation:none;opacity:0}}')
    return s.render('The Inkling loop',
                    f'{n} layers: prelude layers 0 to {a - 1}, a core of layers {a} to {b - 1} that runs {k} passes, with a '
                    f'gated message built from earlier passes feeding each later pass, and a coda of layers {b} to {n - 1}. '
                    f'{visits} layer visits per token.', css)


# ----------------------------------------------------------------------------------------------------------- bpb
def axes(s, x0, x1, y_of, ticks, fmt_t):
    p = s.p
    for t in ticks:
        y = y_of(t)
        s.add(f'<line x1="{x0}" y1="{y:.1f}" x2="{x1}" y2="{y:.1f}" stroke="{p["grid"]}" stroke-width="1"/>')
        s.text(x0 - 10, y + 4, fmt_t(t), 'ax', 'end')


def key(s, x, y, col, label, hollow=False, line=True):
    if line:
        s.add(f'<line x1="{x}" y1="{y - 4}" x2="{x + 24}" y2="{y - 4}" stroke="{col}" stroke-width="2" stroke-linecap="round"/>')
    dot(s, x + 12, y - 4, col, 5, hollow=hollow)
    s.text(x + 34, y, label, 'lab')
    return x + 34 + est(label, 'lab')


def bpb(theme, static, d):
    s = Svg(theme, 480)
    p = s.p
    rel, var = d['rel'], d['var']
    header(s, 'PART A · INKLING 2 MINI ON A MAC · HELD-OUT BITS PER BYTE',
           'Off its trained count, the released model loses',
           '180 held-out documents, one run per cell; bars are 95% intervals of a slice-stratified document bootstrap')
    x0, x1, top, bottom = 92, 844, 152, 352
    lo_v, hi_v = 0.40, 0.80
    y_of = lambda v: bottom - (v - lo_v) / (hi_v - lo_v) * (bottom - top)
    x_of = lambda i: x0 + (i + .5) / 6 * (x1 - x0)
    axes(s, x0, x1, y_of, [0.4, 0.5, 0.6, 0.7, 0.8], lambda t: f'{t:.1f}')
    s.text(36, top - 18, 'bits per byte', 'ax')
    for i, t in enumerate(PASSES):
        s.text(x_of(i), bottom + 22, t, 'nb', 'middle')
    s.text((x0 + x1) / 2, bottom + 44, 'passes through the middle block', 'ax', 'middle')
    series = [(rel, p['brass'], -9, {'3'}), (var, p['navy'], 9, {'1', '2', '3', '4', '5'})]
    for data, col, dx, in_dist in series:
        pts = [(x_of(i) + dx, y_of(data[t]['point'])) for i, t in enumerate(PASSES)]
        s.add('<polyline points="' + ' '.join(f'{x:.1f},{y:.1f}' for x, y in pts) + f'" fill="none" stroke="{col}" '
              f'stroke-width="2" stroke-linejoin="round" stroke-linecap="round"/>')
        for i, t in enumerate(PASSES):
            x = x_of(i) + dx
            y1, y2 = y_of(data[t]['hi']), y_of(data[t]['lo'])
            s.add(f'<path d="M{x:.1f} {y1:.1f} V{y2:.1f} M{x - 3.5:.1f} {y1:.1f} H{x + 3.5:.1f} M{x - 3.5:.1f} {y2:.1f} '
                  f'H{x + 3.5:.1f}" stroke="{col}" stroke-width="1.5" fill="none" stroke-linecap="round"/>')
        for i, t in enumerate(PASSES):
            dot(s, x_of(i) + dx, y_of(data[t]['point']), col, 5, hollow=t not in in_dist)
    # direct labels, selectively: the first count, the declared count and the last
    L = lambda x, y, t, anchor: s.text(x, y, t, 'nb', anchor)
    L(x_of(0) - 9 + 14, y_of(rel['1']['point']) - 2, fmt(rel['1']['point']), 'start')
    L(x_of(0) + 9, y_of(var['1']['lo']) + 20, fmt(var['1']['point']), 'middle')
    L(x_of(2) - 9 - 12, y_of(rel['3']['lo']) + 20, fmt(rel['3']['point']), 'end')
    L(x_of(2) + 9 + 12, y_of(var['3']['lo']) + 20, fmt(var['3']['point']), 'start')
    L(x_of(5) - 9, y_of(rel['6']['hi']) - 12, fmt(rel['6']['point']), 'middle')
    L(x_of(5) + 9, y_of(var['6']['lo']) + 22, fmt(var['6']['point']), 'middle')
    # callout: what one pass costs (upper right, free area)
    r1, v1 = d['rel_1_over_3'], d['var_1_over_3']
    cx, cy, cw = 520, 158, 324
    s.add(f'<rect x="{cx}" y="{cy}" width="{cw}" height="76" rx="10" fill="{p["card"]}" stroke="{p["line"]}"/>')
    s.text(cx + 16, cy + 22, 'ONE PASS INSTEAD OF 3, RELATIVE LOSS', 'cap')
    for j, (data, col, name) in enumerate(((r1, p['brass'], 'released model'), (v1, p['navy'], 'variable-loop model'))):
        yy = cy + 44 + 20 * j
        s.add(f'<circle cx="{cx + 20}" cy="{yy - 4}" r="4" fill="{col}"/>')
        s.text(cx + 32, yy, name, 'lab')
        s.text(cx + cw - 16, yy, f'{sig(data["point"] * 100)}% [{data["lo"] * 100:.1f}, {data["hi"] * 100:.1f}]', 'nb', 'end')
    # legend
    ly = 424
    x = key(s, 36, ly, p['brass'], 'released model (declares 3 passes)')
    key(s, x + 28, ly, p['navy'], 'variable-loop research model (trained for 1 to 5)')
    dot(s, 48, ly + 20, p['muted'], 5, hollow=True)
    s.text(70, ly + 24, 'hollow: out of distribution (OOD), a count the model was not trained for. Filled: in distribution.',
           'lab', maxw=774)
    return s.render('Held-out bits per byte against the number of passes',
                    'Released model: ' + ', '.join(f'{t} passes {fmt(rel[t]["point"], 4)}' for t in PASSES) +
                    '. Variable-loop model: ' + ', '.join(f'{t} passes {fmt(var[t]["point"], 4)}' for t in PASSES) +
                    '. Every count but 3 is out of distribution for the released model; 6 is outside the variable-loop '
                    'model\'s training range.')


# --------------------------------------------------------------------------------------------------------- speed
def speed(theme, static, d):
    s = Svg(theme, 428)
    p = s.p
    tg, visits = d['tg'], d['visits']
    header(s, 'PART A · INKLING 2 MINI ON A MAC · GENERATION SPEED',
           'Decode time follows the layer visits',
           'Released model, 128 greedy tokens at batch 1, mean of 3 repetitions after a warm-up; weights are shared across passes')
    x0, x1, top, bottom = 108, 844, 148, 292
    hi = 45
    y_of = lambda v: bottom - v / hi * (bottom - top)
    x_of = lambda i: x0 + (i + .5) / 6 * (x1 - x0)
    axes(s, x0, x1, y_of, [0, 10, 20, 30, 40], lambda t: f'{t}')
    s.text(36, top - 14, 'tokens per second', 'ax')
    for i, t in enumerate(PASSES):
        x, v = x_of(i), tg[t]
        yv = y_of(v)
        s.add(f'<path d="M{x - 12:.1f} {bottom} V{yv + 4:.1f} Q{x - 12:.1f} {yv:.1f} {x - 8:.1f} {yv:.1f} '
              f'H{x + 8:.1f} Q{x + 12:.1f} {yv:.1f} {x + 12:.1f} {yv + 4:.1f} V{bottom} Z" fill="{p["brass"]}"/>')
        s.text(x, yv - 8, f'{v:.1f}', 'nb', 'middle')
        s.text(x, bottom + 22, t, 'nb', 'middle')
        s.text(x, bottom + 40, f'{visits[t]}', 'ax', 'middle')
        s.text(x, bottom + 56, 'declared' if t == str(d['count']) else 'OOD', 'ax', 'middle')
    s.text(x0 - 14, bottom + 22, 'passes', 'ax', 'end')
    s.text(x0 - 14, bottom + 40, 'layer visits', 'ax', 'end')
    s.text(x0 - 14, bottom + 56, 'status', 'ax', 'end')
    ratio, ideal = tg['1'] / tg['3'], visits['3'] / visits['1']
    assert abs(ratio - d['speed_ratio']) < 1e-3, 'speed ratio of the fit and of the table differ'
    s.add(f'<rect x="36" y="{bottom + 74}" width="808" height="46" rx="10" fill="{p["soft"]}"/>')
    s.text(52, bottom + 94, f'1 pass is {ratio:.2f}x as fast as {d["count"]} passes; exactly proportional to layer visits would be '
                            f'{ideal:.2f}x.', 'lab', maxw=776)
    s.text(52, bottom + 110, 'Prompt processing, KV memory and the straight-line fit are in inkling2_mini/README.md.', 'lab',
           maxw=776)
    return s.render('Generation speed against the number of passes',
                    'Tokens per second at 1 to 6 passes: ' + ', '.join(f'{t} passes {tg[t]:.1f}' for t in PASSES) +
                    '. Layer visits ' + ', '.join(str(visits[t]) for t in PASSES) + '.')


# ------------------------------------------------------------------------------------------------------- screen
def screen(theme, static, d):
    s = Svg(theme, 440)
    p = s.p
    sc = d['screen']
    arms = ['R', 'AR', 'IM']
    col = {'R': p['navy'], 'AR': p['brass'], 'IM': p['green']}
    header(s, 'PART B · MAC EARLY SCREEN · BELOW THE 49M TO 100M PROTOCOL',
           'Three arms, one seed: a cost, not a ranking',
           'Dry run 2 shape, 176M parameters, about 1.6M real tokens, one seed, fp32 on an Apple-silicon GPU')
    lx0, lx1 = 100, 400
    vlo, vhi = 2.10, 2.45
    x_of = lambda v: lx0 + (v - vlo) / (vhi - vlo) * (lx1 - lx0)
    s.text(36, 134, 'HELD-OUT BITS PER BYTE, STEP 0 TO STEP 300', 'cap')
    rows = {a: 168 + i * 46 for i, a in enumerate(arms)}
    for v in (2.1, 2.2, 2.3, 2.4):
        s.add(f'<line x1="{x_of(v):.1f}" y1="150" x2="{x_of(v):.1f}" y2="{rows["IM"] + 24}" stroke="{p["grid"]}" stroke-width="1"/>')
        s.text(x_of(v), rows['IM'] + 40, f'{v:.1f}', 'ax', 'middle')
    for a in arms:
        y = rows[a]
        v0, v3 = sc[a]['step0_bpb'], sc[a]['step300_bpb']
        s.text(36, y + 4, a, 'nb')
        s.add(f'<line x1="{x_of(v0):.1f}" y1="{y}" x2="{x_of(v3):.1f}" y2="{y}" stroke="{col[a]}" stroke-width="2"/>')
        dot(s, x_of(v0), y, col[a], 5, hollow=True)
        dot(s, x_of(v3), y, col[a], 5)
        s.text(x_of(v3) + 14, y + 4, fmt(v3), 'nb')
    dot(s, 42, rows['IM'] + 62, p['muted'], 5, hollow=True)
    s.text(54, rows['IM'] + 66, 'step 0 (untrained)', 'lab')
    dot(s, 188, rows['IM'] + 62, p['muted'], 5)
    s.text(200, rows['IM'] + 66, 'step 300', 'lab')
    rx0, rx1 = 520, 690
    smax = 12.0
    sx = lambda v: rx0 + v / smax * (rx1 - rx0)
    s.text(500, 134, 'SECONDS PER STEP (MEDIAN) AND COST', 'cap')
    ratio = sc['IM']['s_per_step_median'] / sc['R']['s_per_step_median']
    for a in arms:
        y = rows[a]
        v = sc[a]['s_per_step_median']
        s.add(f'<path d="M{rx0} {y - 9} H{sx(v) - 4:.1f} Q{sx(v):.1f} {y - 9} {sx(v):.1f} {y - 5} V{y + 5} '
              f'Q{sx(v):.1f} {y + 9} {sx(v) - 4:.1f} {y + 9} H{rx0} Z" fill="{col[a]}"/>')
        s.text(rx0 - 12, y + 4, a, 'nb', 'end')
        s.text(sx(v) + 10, y + 4, f'{v:.2f} s' + (f'  ({ratio:.2f}x R)' if a == 'IM' else ''), 'nb')
        s.text(rx0, y + 24, f'{sc[a]["real_tokens_per_s_median"]:.0f} real tok/s, {sc[a]["mps_driver_memory_gb"]:.1f} GB MPS',
               'sl')
    clip = {sc[a]['clipping_applied_steps'] for a in arms}
    steps = {sc[a]['steps_done'] for a in arms}
    assert len(clip) == 1 and len(steps) == 1, 'arms differ in steps or clipping'
    nclip, nsteps = clip.pop(), steps.pop()
    s.add(f'<rect x="36" y="338" width="808" height="76" rx="12" fill="{p["soft"]}"/>'
          f'<rect x="36" y="352" width="3" height="48" rx="1.5" fill="{p["red"]}"/>')
    s.text(54, 362, 'NO RANKING IS CLAIMED', 'cap')
    s.text(54, 382, f'One seed, {nsteps} steps, gradient clipping applied on {nclip} of {nclip} steps in every arm, and an early '
                    'router collapse in all three.', 'lab', maxw=776)
    r = sc['R']
    s.text(54, 400, f'The pooled number rises because the training text is English only: for R, English {r["english_step0"]:.2f} to '
                    f'{r["english_step300"]:.2f}, Indic mean {r["indic_mean_step0"]:.2f} to {r["indic_mean_step300"]:.2f}.',
           'lab', maxw=776)
    return s.render('Mac early screen of arms R, AR and IM',
                    'Held-out bits per byte at step 300: ' + ', '.join(f'{a} {sc[a]["step300_bpb"]:.4f}' for a in arms) +
                    '. Median seconds per step: ' + ', '.join(f'{a} {sc[a]["s_per_step_median"]:.2f}' for a in arms) +
                    f'. One seed, {nsteps} steps; no ranking is claimed.')


# ----------------------------------------------------------------------------------------------------------- map
REBUILD = ['inkling2_mini/make_report.py', 'inkling2_mini/make_followup_report.py', 'inkling2_mini/a1_extra_stats.py',
           'screen/build_summary.py', 'arithmetic/arm_arith.py']   # the scripts that rebuild a summary
REPO_ROWS = [   # what is drawn, what it is, the files it stands for (all checked to exist)
    ('README.md', 'the result: Parts A and B, the screen', ['README.md']),
    ('PATCH.md', 'the harness change, how to apply it', ['PATCH.md']),
    ('harness_loop.patch', 'the patch itself, as text', ['harness_loop.patch']),
    ('arms/', 'the four arm files', ['arms']),
    ('tests/', '30 checks; run_checks.sh runs them', ['tests', 'run_checks.sh']),
    ('planted_bugs.py', '29 planted bugs, what caught each', ['planted_bugs.py', 'planted_bugs_results.txt']),
    ('summary tables', 'tables and the small JSONs they use',
     ['inkling2_mini/results/summary_tables.md', 'inkling2_mini/results/summary_tables.json',
      'inkling2_mini/results/followups_numbers.json', 'inkling2_mini/results/a1_extra_stats.json',
      'screen/results/summary.md', 'screen/results/summary.json']),
    ('scripts', 'rebuild the numbers and figures', REBUILD + ['figures/make_figures.py']),
]


def kinds(logs):
    per_doc = [f for f in logs if f.endswith('.jsonl') and 'perdoc' in f]
    sanity = [f for f in logs if f.endswith('.jsonl') and 'sanity' in f]
    meta = [f for f in logs if f.endswith('.meta.json')]
    screen = [f for f in logs if f.startswith('screen/')]
    run = [f for f in logs if f.endswith('.json') and f not in meta and f not in screen]
    assert len(per_doc) + len(sanity) + len(meta) + len(screen) + len(run) == len(logs)
    return per_doc, sanity, meta, run, screen


def map_(theme, static, d):
    s = Svg(theme, 424)
    p = s.p
    for _, _, files in REPO_ROWS:
        for f in files:
            assert (LOOPED / f).exists(), f
    per_doc, sanity, meta, run, screen = kinds(d['logs'])
    header(s, 'WHAT IS IN THIS NOTE',
           'The result stays in the repository; the log is a release asset',
           'Every number in the README traces to a file on the left or, through a rebuild script, to the tarball on the right')
    ly, lh = 116, 292
    lx, lw, rx, rw = 36, 424, 540, 304
    for x, w, col in ((lx, lw, p['navy']), (rx, rw, p['brass'])):
        s.add(f'<rect x="{x}" y="{ly}" width="{w}" height="{lh}" rx="12" fill="{p["card"]}" stroke="{p["line"]}"/>'
              f'<rect x="{x}" y="{ly + 20}" width="3" height="{lh - 40}" rx="1.5" fill="{col}"/>')
    s.text(lx + 22, ly + 30, 'IN THE REPOSITORY · THE RESULT', 'cap')
    y = ly + 62
    for name, what, _ in REPO_ROWS:
        s.text(lx + 22, y, name, 'nb', maxw=160)
        s.text(lx + 186, y, what, 'lab', maxw=lw - 186 - 12)
        y += 28
    s.text(rx + 22, ly + 30, 'RELEASE ASSET · THE LOG', 'cap')
    s.text(rx + 22, ly + 62, 'looped-note-logs-v1.tar.gz', 'file')
    s.text(rx + 22, ly + 82, f'{len(d["logs"])} files, numbers only; sha256 in LOGS.md', 'lab')
    items = [(len(per_doc), 'per-document losses'), (len(sanity), '17-digit sanity files'),
             (len(run), 'run records: slice totals, speed'), (len(meta), 'command and timing records'),
             (len(screen), 'per-step records, one per arm')]
    yy = ly + 118
    for n_, what in items:
        s.text(rx + 22, yy, str(n_), 'nb')
        s.text(rx + 56, yy, what, 'lab', maxw=rw - 56 - 14)
        yy += 28
    s.text(rx + 22, ly + lh - 16, 'the tests do not need any of it', 'lab')
    xm = (lx + lw + rx) / 2
    s.add(f'<path d="M{lx + lw + 8} {ly + lh / 2:.1f} H{rx - 8}" stroke="{p["muted"]}" stroke-width="1.5" fill="none" stroke-linecap="round"/>')
    arrow(s, rx - 6, ly + lh / 2, p['muted'])
    s.text(xm, ly + lh / 2 - 10, 'rebuild', 'ax', 'middle')
    s.text(xm, ly + lh / 2 + 22, f'{len(REBUILD)} scripts', 'ax', 'middle')
    return s.render('What is in this note',
                    f'The result stays in the repository: README, patch, arms, tests, planted bugs, scripts and summary tables. '
                    f'The log is a release asset of {len(d["logs"])} files: {len(per_doc)} per-document files, '
                    f'{len(sanity)} sanity files, {len(run)} run records, {len(meta)} command and timing records and '
                    f'{len(screen)} per-step records of the screen. {len(REBUILD)} scripts rebuild the summaries from them.')


FIGS = dict(loop=loop, bpb=bpb, speed=speed, screen=screen, map=map_)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--static', action='store_true', help='the loop figure without animation (for previews and tests)')
    ap.add_argument('--out', type=Path, default=HERE)
    a = ap.parse_args()
    d = load()
    a.out.mkdir(parents=True, exist_ok=True)
    for name, fn in FIGS.items():
        for theme in kit.PAL:
            (a.out / f'{name}-{theme}.svg').write_text(fn(theme, a.static, d), encoding='utf-8')
    print(f'wrote {2 * len(FIGS)} SVGs to {a.out}')


if __name__ == '__main__':
    main()
