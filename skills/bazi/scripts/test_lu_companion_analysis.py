#!/usr/bin/env python3
"""Regression checks for the companion arithmetic and input boundary."""
import json
import subprocess
import sys
import tempfile
import unittest
from copy import deepcopy
from pathlib import Path

from lu_companion_analysis import analyze, classify_tiaohou, pillars_from_chart, ten_god


class CompanionTests(unittest.TestCase):
    def test_supplied_du_example(self):
        result = analyze(['戊子', '庚申', '乙丑', '壬午'])
        self.assertEqual(result['tiaohou']['total_score'], -6)
        self.assertEqual(result['tiaohou']['classification'], '中和')
        self.assertEqual(result['strength_evidence']['same_side'], {'main': 3, 'secondary': 2})
        self.assertEqual(result['strength_evidence']['other_side'], {'main': 5, 'secondary': 3})
        self.assertIsNone(result['strength_evidence']['strength_level'])

    def test_supplied_kangxi_example(self):
        result = analyze(['甲午', '戊辰', '戊申', '丁巳'])
        self.assertEqual(result['tiaohou']['total_score'], 24)
        self.assertEqual(result['strength_evidence']['same_side'], {'main': 6, 'secondary': 3})
        self.assertEqual(result['strength_evidence']['other_side'], {'main': 2, 'secondary': 4})
        self.assertNotIn('子', [p['ganzhi'][1] for p in result['positions']])
        self.assertEqual([x['gan'] for x in result['positions'][1]['hidden']], ['戊', '乙', '癸'])

    def test_repeats_keep_all_four_positions(self):
        result = analyze(['丙午'] * 4)
        self.assertEqual(len(result['positions']), 4)
        self.assertEqual(result['tiaohou']['stem_total'], 24)
        self.assertEqual(result['tiaohou']['branch_total'], 24)
        self.assertEqual(result['tiaohou']['month_bonus'], 4)
        self.assertEqual(result['tiaohou']['total_score'], 52)

    def test_threshold_endpoints(self):
        self.assertEqual([classify_tiaohou(x) for x in [-7, -6, 6, 7]], ['偏寒湿', '中和', '中和', '偏暖燥'])

    def test_illegal_or_missing_pillars(self):
        for pillars in [[], ['戊子'] * 3, ['甲丑', '庚申', '乙丑', '壬午'], ['戊子', '庚申', None, '壬午']]:
            with self.subTest(pillars=pillars), self.assertRaises(ValueError):
                analyze(pillars)

    def test_chart_reader_preserves_input(self):
        names = ['年', '月', '日', '时']
        values = ['戊子', '庚申', '乙丑', '壬午']
        chart = {'pillars': {n: {'gan': p[0], 'zhi': p[1], 'ganzhi': p} for n, p in zip(names, values)},
                 'day_master': {'gan': '乙'}, 'warnings': ['original warning']}
        original = deepcopy(chart)
        self.assertEqual(list(pillars_from_chart(chart)), values)
        analyze(pillars_from_chart(chart))
        self.assertEqual(chart, original)

    def test_inconsistent_chart_rejected(self):
        chart = {'pillars': {n: {'ganzhi': p} for n, p in zip(['年', '月', '日', '时'], ['戊子', '庚申', '乙丑', '壬午'])}}
        chart['day_master'] = {'gan': '甲'}
        with self.assertRaises(ValueError):
            pillars_from_chart(chart)
        chart.pop('day_master')
        chart['pillars']['月']['gan'] = '辛'
        with self.assertRaises(ValueError):
            pillars_from_chart(chart)
        chart['pillars'].pop('时')
        with self.assertRaises(ValueError):
            pillars_from_chart(chart)

    def test_ten_god_polarity(self):
        self.assertEqual(ten_god('乙', '庚'), '正官')
        self.assertEqual(ten_god('乙', '壬'), '正印')
        self.assertEqual(ten_god('戊', '甲'), '七杀')
        self.assertEqual(ten_god('戊', '丁'), '正印')

    def test_cli_success_and_failure(self):
        script = Path(__file__).with_name('lu_companion_analysis.py')
        good = subprocess.run([sys.executable, '-X', 'utf8', str(script), '--pillars', '戊子', '庚申', '乙丑', '壬午'], capture_output=True, text=True, encoding='utf-8')
        self.assertEqual(good.returncode, 0, good.stderr)
        self.assertEqual(json.loads(good.stdout)['tiaohou']['total_score'], -6)
        with tempfile.TemporaryDirectory() as temporary:
            path = Path(temporary) / 'missing-hour.json'
            path.write_text(json.dumps({'pillars': {'年': {'ganzhi': '戊子'}}}), encoding='utf-8')
            bad = subprocess.run([sys.executable, '-X', 'utf8', str(script), '--chart-json', str(path)], capture_output=True, text=True, encoding='utf-8')
            self.assertEqual(bad.returncode, 2)
            self.assertFalse(json.loads(bad.stdout)['ok'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
