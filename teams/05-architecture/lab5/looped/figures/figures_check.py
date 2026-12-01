#!/usr/bin/env python3
"""Checks of the figures (not collected by pytest: the name does not start with test_).

    python figures/figures_check.py        (needs fonttools==4.68.0 and brotli==1.2.1 for the regeneration check)

1. every SVG parses as XML, and there is a light and a dark file for each figure;
2. regenerating from the results files gives the same bytes as the committed files;
3. the numbers drawn are the numbers in the results files (re-read here, formatted independently of make_figures.py);
4. light and dark hold the same text;
5. the loop figure: three passes, a 6 s loop, motion only under prefers-reduced-motion: no-preference, a rule that
   turns it off under reduce, and nothing highlighted in the static frame;
6. no em-dash and no home path in any SVG.
"""
import json
import re
import sys
import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
LOOPED = HERE.parent
RES = LOOPED / 'inkling2_mini' / 'results'
NAMES = ['loop', 'bpb', 'speed', 'screen', 'map']
PASSES = ['1', '2', '3', '4', '5', '6']
NS = '{http://www.w3.org/2000/svg}'
sys.path.insert(0, str(HERE))


def texts(path):
    root = ET.parse(path).getroot()
    return [''.join(t.itertext()) for t in root.iter(NS + 'text')], root


def load(name):
    return json.loads((RES / name).read_text(encoding='utf-8'))


class Figures(unittest.TestCase):
    def test_parse_and_pairs(self):
        for n in NAMES:
            for theme in ('light', 'dark'):
                path = HERE / f'{n}-{theme}.svg'
                self.assertTrue(path.exists(), path)
                root = ET.parse(path).getroot()
                self.assertEqual(root.tag, NS + 'svg')
                self.assertTrue(root.find(NS + 'title').text and root.find(NS + 'desc').text)
                self.assertLess(path.stat().st_size, 200_000)

    def test_regeneration_is_byte_identical(self):
        try:
            import fontTools, brotli  # noqa: F401
        except ImportError:
            self.skipTest('needs fonttools==4.68.0 and brotli==1.2.1 (pip install them) to regenerate the SVGs')
        import make_figures
        d = make_figures.load()
        with tempfile.TemporaryDirectory() as tmp:
            for n, fn in make_figures.FIGS.items():
                for theme in ('light', 'dark'):
                    self.assertEqual(fn(theme, False, d), (HERE / f'{n}-{theme}.svg').read_text(encoding='utf-8'),
                                     f'{n}-{theme}.svg differs from a fresh run')

    def test_numbers_match_the_results_files(self):
        tables, follow = load('summary_tables.json'), load('followups_numbers.json')
        extra = load('a1_extra_stats.json')
        screen = json.loads((LOOPED / 'screen' / 'results' / 'summary.json').read_text())
        meta = load('meta_loop_released_iq4nl.json')
        bpb, _ = texts(HERE / 'bpb-light.svg')
        want = []
        for t in ('1', '3', '6'):
            want.append(f'{tables["bootstrap"][t]["pooled_point"]:.3f}')
            want.append(f'{follow["v1_bpb"][t]["pooled"]["point"]:.3f}')
        r1 = follow['v1d_rel_increase_3_to_1']['released_iq4nl']['pooled']
        v1 = follow['v1_rel_vs_3']['1']['pooled']
        for x in (r1, v1):
            want.append(f'{x["point"] * 100:+.1f}% [{x["lo"] * 100:.1f}, {x["hi"] * 100:.1f}]')
        for w in want:
            self.assertIn(w, bpb, w)
        # the headline claims of the README: +51.6% [49.3, 53.9] and +3.5% [3.3, 3.8]
        self.assertIn('+51.6% [49.3, 53.9]', bpb)
        self.assertIn('+3.5% [3.3, 3.8]', bpb)
        # every drawn mark's value, from the description
        desc = ET.parse(HERE / 'bpb-light.svg').getroot().find(NS + 'desc').text
        for t in PASSES:
            self.assertIn(f'{t} passes {tables["bootstrap"][t]["pooled_point"]:.4f}', desc)
            self.assertIn(f'{t} passes {follow["v1_bpb"][t]["pooled"]["point"]:.4f}', desc)
        speed, _ = texts(HERE / 'speed-light.svg')
        for t in PASSES:
            self.assertIn(f'{tables["a2"][t]["tg_tps_mean"]:.1f}', speed)
            self.assertIn(str(tables['a2'][t]['layer_visits']), speed)
        ratio = tables['a2']['1']['tg_tps_mean'] / tables['a2']['3']['tg_tps_mean']
        self.assertAlmostEqual(ratio, extra['a2_fit']['tg_tps_mean']['speed_ratio_1p_over_3p'], places=3)
        self.assertTrue(any(f'1 pass is {ratio:.2f}x as fast' in s for s in speed))
        scr, _ = texts(HERE / 'screen-light.svg')
        for a in ('R', 'AR', 'IM'):
            self.assertIn(f'{screen[a]["step300_bpb"]:.3f}', scr)
            self.assertIn(f'{screen[a]["s_per_step_median"]:.2f} s', ' '.join(scr))
            self.assertIn(f'{screen[a]["real_tokens_per_s_median"]:.0f} real tok/s', ' '.join(scr))
        self.assertIn(f'{screen["IM"]["s_per_step_median"] / screen["R"]["s_per_step_median"]:.2f}x R', ' '.join(scr))
        joined = ' '.join(scr)
        self.assertIn('NO RANKING IS CLAIMED', joined)
        self.assertIn('One seed, 300 steps, gradient clipping applied on 300 of 300 steps', joined)
        loop, _ = texts(HERE / 'loop-light.svg')
        j = ' '.join(loop)
        for want in (f'layers 0 to {meta["inkling2_loop.loop.start"] - 1}', f'layers {meta["inkling2_loop.loop.start"]} to '
                     f'{meta["inkling2_loop.loop.end"] - 1}', f'layers {meta["inkling2_loop.loop.end"]} to '
                     f'{meta["inkling2_loop.block_count"] - 1}', f'{tables["a2"]["3"]["layer_visits"]} layer visits',
                     f'rank {meta["inkling2_loop.loop.gate_rank"]}'):
            self.assertIn(want, j)
        logs = (LOOPED / 'logs.sha256').read_text().splitlines()
        mp, _ = texts(HERE / 'map-light.svg')
        self.assertIn(f'{len(logs)} files, numbers only; sha256 in LOGS.md', mp)

    def test_light_and_dark_hold_the_same_text(self):
        for n in NAMES:
            self.assertEqual(texts(HERE / f'{n}-light.svg')[0], texts(HERE / f'{n}-dark.svg')[0], n)
            a, b = ((HERE / f'{n}-{t}.svg').read_text() for t in ('light', 'dark'))
            self.assertNotEqual(a, b)

    def test_loop_animation_contract(self):
        svg = (HERE / 'loop-light.svg').read_text(encoding='utf-8')
        self.assertIn('@media (prefers-reduced-motion:no-preference){', svg)
        self.assertIn('@media (prefers-reduced-motion:reduce){.hl{animation:none;opacity:0}}', svg)
        self.assertIn('animation:step 6s ease-in-out infinite', svg)
        self.assertIn('.h2{animation-delay:2s}.h3{animation-delay:4s}', svg)
        css = re.search(r'<style>(.*)</style>', svg, re.S).group(1)
        self.assertEqual(len(re.findall(r'animation:', css)), 2)      # the loop and the reduce rule's off switch
        t, root = texts(HERE / 'loop-light.svg')
        for i in (1, 2, 3):
            self.assertIn(f'Pass {i}', t)
        for el in root.iter():
            if 'hl' in (el.get('class') or '').split():
                self.assertEqual(el.get('opacity'), '0', 'static frame: nothing highlighted')

    def test_hygiene(self):
        for p in HERE.glob('*.svg'):
            s = p.read_text(encoding='utf-8')
            self.assertNotIn(chr(0x2014), s)
            self.assertNotIn('/' + 'Users/', s)


if __name__ == '__main__':
    unittest.main(verbosity=2)
