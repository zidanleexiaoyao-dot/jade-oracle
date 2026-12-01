#!/usr/bin/env python3
"""Describe an existing chart using the user's companion scoring scheme.

This helper never computes birth dates, pillars, luck cycles, or a diagnosis.
It deliberately leaves strength grading and yongshen selection to interpretation.
"""
from __future__ import annotations

import argparse
import json
import sys
from collections import Counter
from pathlib import Path

GAN = '甲乙丙丁戊己庚辛壬癸'
ZHI = '子丑寅卯辰巳午未申酉戌亥'
ELEMENTS = '木火土金水'
GAN_ELEMENT = dict(zip(GAN, '木木火火土土金金水水'))
HIDDEN = {
    '子': '癸', '丑': '己癸辛', '寅': '甲丙戊', '卯': '乙',
    '辰': '戊乙癸', '巳': '丙戊庚', '午': '丁己', '未': '己丁乙',
    '申': '庚壬戊', '酉': '辛', '戌': '戊辛丁', '亥': '壬甲',
}
PILLAR_NAMES = ('年', '月', '日', '时')
VALID_PAIRS = {GAN[i % 10] + ZHI[i % 12] for i in range(60)}
TABLE_PATH = Path(__file__).resolve().parents[1] / 'references' / 'companion-score-table.json'
TABLE = json.loads(TABLE_PATH.read_text(encoding='utf-8'))


def validate_pillars(pillars):
    if not isinstance(pillars, (list, tuple)) or len(pillars) != 4:
        raise ValueError('Four complete pillars are required, in year/month/day/hour order; do not fill an unknown hour.')
    for value in pillars:
        if not isinstance(value, str) or value not in VALID_PAIRS:
            raise ValueError(f'Invalid sexagenary pillar: {value!r}')
    return tuple(pillars)


def pillars_from_chart(data):
    if not isinstance(data, dict) or not isinstance(data.get('pillars'), dict):
        raise ValueError('Expected paipan JSON with a pillars object.')
    source = data['pillars']
    result = []
    for name in PILLAR_NAMES:
        item = source.get(name)
        if not isinstance(item, dict) or not item.get('ganzhi'):
            raise ValueError(f'Missing complete {name} pillar; full-chart scoring is unavailable.')
        pair = item['ganzhi']
        if not isinstance(pair, str) or pair not in VALID_PAIRS:
            raise ValueError(f'Invalid {name} sexagenary pillar: {pair!r}')
        if item.get('gan', pair[:1]) != pair[:1] or item.get('zhi', pair[1:]) != pair[1:]:
            raise ValueError(f'Inconsistent gan/zhi/ganzhi for {name} pillar.')
        result.append(pair)
    result = validate_pillars(result)
    day_master = data.get('day_master', {})
    if isinstance(day_master, dict) and day_master.get('gan', result[2][0]) != result[2][0]:
        raise ValueError('Day master differs from the supplied day pillar.')
    return result


def ten_god(day_gan, other_gan):
    me, other = GAN_ELEMENT[day_gan], GAN_ELEMENT[other_gan]
    same_polarity = GAN.index(day_gan) % 2 == GAN.index(other_gan) % 2
    distance = (ELEMENTS.index(other) - ELEMENTS.index(me)) % 5
    # The cycle 木->火->土->金->水 is generation; two steps is control.
    names = {0: ('比肩', '劫财'), 1: ('食神', '伤官'), 2: ('偏财', '正财'),
             3: ('七杀', '正官'), 4: ('偏印', '正印')}
    return names[distance][0 if same_polarity else 1]


def classify_tiaohou(total):
    if total > TABLE['neutral_max']:
        return '偏暖燥'
    if total < TABLE['neutral_min']:
        return '偏寒湿'
    return '中和'


def analyze(pillars, input_kind='supplied-four-pillars'):
    pairs = validate_pillars(pillars)
    day_gan = pairs[2][0]
    me = GAN_ELEMENT[day_gan]
    producer = ELEMENTS[(ELEMENTS.index(me) - 1) % 5]
    same_elements = {me, producer}
    main_counts = Counter({e: 0 for e in ELEMENTS})
    secondary_counts = Counter({e: 0 for e in ELEMENTS})
    positions = []
    stem_total = branch_total = 0
    for i, (name, pair) in enumerate(zip(PILLAR_NAMES, pairs)):
        gan, zhi = pair
        main_counts[GAN_ELEMENT[gan]] += 1
        main_counts[GAN_ELEMENT[HIDDEN[zhi][0]]] += 1
        hidden = []
        for j, value in enumerate(HIDDEN[zhi]):
            if j:
                secondary_counts[GAN_ELEMENT[value]] += 1
            hidden.append({'gan': value, 'qi': ('本气', '中气', '余气')[j],
                           'element': GAN_ELEMENT[value], 'ten_god': ten_god(day_gan, value)})
        sg, sz = TABLE['stem_scores'][gan], TABLE['branch_scores'][zhi]
        stem_total += sg
        branch_total += sz
        positions.append({'position': name, 'ganzhi': pair,
                          'gan_ten_god': '日主' if i == 2 else ten_god(day_gan, gan),
                          'hidden': hidden, 'stem_score': sg, 'branch_score': sz})
    bonus = TABLE['month_bonus'][pairs[1][1]]
    total = stem_total + branch_total + bonus
    same_main = sum(main_counts[e] for e in same_elements)
    same_secondary = sum(secondary_counts[e] for e in same_elements)
    return {
        'ok': True, 'scheme_id': TABLE['scheme_id'], 'source_status': TABLE['source_status'],
        'input_kind': input_kind, 'pillars': list(pairs),
        'day_master': {'gan': day_gan, 'element': me},
        'positions': positions,
        'tiaohou': {'stem_total': stem_total, 'branch_total': branch_total,
                    'month_branch': pairs[1][1], 'month_bonus': bonus, 'total_score': total,
                    'classification': classify_tiaohou(total),
                    'neutral_bounds_inclusive': [TABLE['neutral_min'], TABLE['neutral_max']]},
        'strength_evidence': {
            'main_qi_distribution': dict(main_counts),
            'secondary_hidden_distribution': dict(secondary_counts),
            'same_side': {'main': same_main, 'secondary': same_secondary},
            'other_side': {'main': 8 - same_main, 'secondary': sum(secondary_counts.values()) - same_secondary},
            'month_main_element': GAN_ELEMENT[HIDDEN[pairs[1][1]][0]],
            'strength_level': None,
            'grading_note': 'Counts are not strength weights; assess season, roots, support and interactions before any qualitative grade.'
        },
        'limitations': [TABLE['meaning'],
                        'All eight actual positions count, including repeats; virtual or inferred branches are excluded.',
                        'No automatic nine-level strength grade, pattern, yongshen, medical or life-event conclusion.']
    }


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    source = parser.add_mutually_exclusive_group(required=True)
    source.add_argument('--chart-json', type=Path, help='Existing complete JSON output from paipan.py --json')
    source.add_argument('--pillars', nargs=4, metavar=('YEAR', 'MONTH', 'DAY', 'HOUR'),
                        help='Four pillars supplied by the user or a cited chart; never infer them from memory')
    args = parser.parse_args(argv)
    try:
        if args.chart_json:
            data = json.loads(args.chart_json.read_text(encoding='utf-8-sig'))
            result = analyze(pillars_from_chart(data), 'paipan-json')
        else:
            result = analyze(args.pillars)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0
    except (ValueError, TypeError, OSError) as exc:
        print(json.dumps({'ok': False, 'error': str(exc)}, ensure_ascii=False))
        return 2


if __name__ == '__main__':
    raise SystemExit(main())
