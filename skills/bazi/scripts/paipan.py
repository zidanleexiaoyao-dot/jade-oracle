#!/usr/bin/env python3
"""Deterministic 八字排盘. Never guess pillars — run this script.

Calendar math (立春, 十二节, 日柱) is delegated to lunar_python (6tail).
School defaults are documented in the JSON `school` field.
"""
from __future__ import annotations

import argparse
import json
import math
import sys
from dataclasses import dataclass
from datetime import datetime, timedelta
from typing import Any, Optional
from zoneinfo import ZoneInfo

try:
    from lunar_python import Lunar, Solar
except ImportError:
    sys.stderr.write(
        "Missing dependency. Install with:\n  pip install lunar_python\n"
    )
    sys.exit(2)


GAN = list("甲乙丙丁戊己庚辛壬癸")
ZHI = list("子丑寅卯辰巳午未申酉戌亥")
GAN_WX = {
    "甲": "木", "乙": "木", "丙": "火", "丁": "火", "戊": "土",
    "己": "土", "庚": "金", "辛": "金", "壬": "水", "癸": "水",
}
ZHI_WX = {
    "子": "水", "丑": "土", "寅": "木", "卯": "木", "辰": "土", "巳": "火",
    "午": "火", "未": "土", "申": "金", "酉": "金", "戌": "土", "亥": "水",
}
YANG_GAN = set("甲丙戊庚壬")
SHISHEN = {
    ("same", True): "比肩",
    ("same", False): "劫财",
    ("I_gen", True): "食神",
    ("I_gen", False): "伤官",
    ("I_ke", True): "偏财",
    ("I_ke", False): "正财",
    ("ke_me", True): "七杀",
    ("ke_me", False): "正官",
    ("gen_me", True): "偏印",
    ("gen_me", False): "正印",
}
# 生: 木火土金水木
GEN = {"木": "火", "火": "土", "土": "金", "金": "水", "水": "木"}
KE = {"木": "土", "土": "水", "水": "火", "火": "金", "金": "木"}

# 本气, 中气, 余气 (empty string if none)
HIDDEN = {
    "子": [("癸", "本气")],
    "丑": [("己", "本气"), ("癸", "中气"), ("辛", "余气")],
    "寅": [("甲", "本气"), ("丙", "中气"), ("戊", "余气")],
    "卯": [("乙", "本气")],
    "辰": [("戊", "本气"), ("乙", "中气"), ("癸", "余气")],
    "巳": [("丙", "本气"), ("戊", "中气"), ("庚", "余气")],
    "午": [("丁", "本气"), ("己", "中气")],
    "未": [("己", "本气"), ("丁", "中气"), ("乙", "余气")],
    "申": [("庚", "本气"), ("壬", "中气"), ("戊", "余气")],
    "酉": [("辛", "本气")],
    "戌": [("戊", "本气"), ("辛", "中气"), ("丁", "余气")],
    "亥": [("壬", "本气"), ("甲", "中气")],
}

NAYIN = {
    "甲子": "海中金", "乙丑": "海中金", "丙寅": "炉中火", "丁卯": "炉中火",
    "戊辰": "大林木", "己巳": "大林木", "庚午": "路旁土", "辛未": "路旁土",
    "壬申": "剑锋金", "癸酉": "剑锋金", "甲戌": "山头火", "乙亥": "山头火",
    "丙子": "涧下水", "丁丑": "涧下水", "戊寅": "城头土", "己卯": "城头土",
    "庚辰": "白蜡金", "辛巳": "白蜡金", "壬午": "杨柳木", "癸未": "杨柳木",
    "甲申": "泉中水", "乙酉": "泉中水", "丙戌": "屋上土", "丁亥": "屋上土",
    "戊子": "霹雳火", "己丑": "霹雳火", "庚寅": "松柏木", "辛卯": "松柏木",
    "壬辰": "长流水", "癸巳": "长流水", "甲午": "沙中金", "乙未": "沙中金",
    "丙申": "山下火", "丁酉": "山下火", "戊戌": "平地木", "己亥": "平地木",
    "庚子": "壁上土", "辛丑": "壁上土", "壬寅": "金箔金", "癸卯": "金箔金",
    "甲辰": "覆灯火", "乙巳": "覆灯火", "丙午": "天河水", "丁未": "天河水",
    "戊申": "大驿土", "己酉": "大驿土", "庚戌": "钗钏金", "辛亥": "钗钏金",
    "壬子": "桑柘木", "癸丑": "桑柘木", "甲寅": "大溪水", "乙卯": "大溪水",
    "丙辰": "沙中土", "丁巳": "沙中土", "戊午": "天上火", "己未": "天上火",
    "庚申": "石榴木", "辛酉": "石榴木", "壬戌": "大海水", "癸亥": "大海水",
}

# 日干 → 长生落支 (阳干顺排, 阴干逆排)
CHANGSHENG_START = {
    "甲": "亥", "乙": "午", "丙": "寅", "丁": "酉",
    "戊": "寅", "己": "酉", "庚": "巳", "辛": "子",
    "壬": "申", "癸": "卯",
}
CHANGSHENG_NAMES = ["长生", "沐浴", "冠带", "临官", "帝旺", "衰", "病", "死", "墓", "绝", "胎", "养"]

CHONG = {("子", "午"), ("丑", "未"), ("寅", "申"), ("卯", "酉"), ("辰", "戌"), ("巳", "亥")}
LIUHE = {("子", "丑"), ("寅", "亥"), ("卯", "戌"), ("辰", "酉"), ("巳", "申"), ("午", "未")}
SANHE = {
    ("申", "子", "辰"): "水",
    ("亥", "卯", "未"): "木",
    ("寅", "午", "戌"): "火",
    ("巳", "酉", "丑"): "金",
}
HAI = {("子", "未"), ("丑", "午"), ("寅", "巳"), ("卯", "辰"), ("申", "亥"), ("酉", "戌")}
PO = {("子", "酉"), ("丑", "辰"), ("寅", "亥"), ("卯", "午"), ("巳", "申"), ("未", "戌")}
GAN_HE = {("甲", "己"), ("乙", "庚"), ("丙", "辛"), ("丁", "壬"), ("戊", "癸")}
GAN_CHONG = {("甲", "庚"), ("乙", "辛"), ("丙", "壬"), ("丁", "癸")}

YIMA = {"申": "寅", "子": "寅", "辰": "寅", "寅": "申", "午": "申", "戌": "申",
        "巳": "亥", "酉": "亥", "丑": "亥", "亥": "巳", "卯": "巳", "未": "巳"}
TAOHUA = {"申": "酉", "子": "酉", "辰": "酉", "寅": "卯", "午": "卯", "戌": "卯",
          "巳": "午", "酉": "午", "丑": "午", "亥": "子", "卯": "子", "未": "子"}
HUAGAI = {"申": "辰", "子": "辰", "辰": "辰", "寅": "戌", "午": "戌", "戌": "戌",
          "巳": "丑", "酉": "丑", "丑": "丑", "亥": "未", "卯": "未", "未": "未"}
TIANYI = {
    "甲": ["丑", "未"], "戊": ["丑", "未"], "乙": ["子", "申"], "己": ["子", "申"],
    "丙": ["亥", "酉"], "丁": ["亥", "酉"], "壬": ["卯", "巳"], "癸": ["卯", "巳"],
    "庚": ["寅", "午"], "辛": ["寅", "午"],
}

SEASON = {
    "寅": "春", "卯": "春", "辰": "春",
    "巳": "夏", "午": "夏", "未": "夏",
    "申": "秋", "酉": "秋", "戌": "秋",
    "亥": "冬", "子": "冬", "丑": "冬",
}

# 极简调候提示：日干 × 季节。只作线索，不作铁口用神。
TIAOHOU = {
    ("甲", "春"): "疏土、泄秀，忌再堆比劫争旺",
    ("甲", "夏"): "需水制火、根气防枯",
    ("甲", "秋"): "金气当令，宜印比护身、土培金勿过",
    ("甲", "冬"): "寒木喜火暖局，水多反冻",
    ("乙", "春"): "木旺宜疏泄，金宜少而有制",
    ("乙", "夏"): "火炎木焚，水为救",
    ("乙", "秋"): "金旺克木，印比并见较稳",
    ("乙", "冬"): "寒湿宜火暖、土培",
    ("丙", "春"): "木火通明，忌水过多灭火",
    ("丙", "夏"): "火燥需水润、金收",
    ("丙", "秋"): "火弱金旺，木生火、火制金",
    ("丙", "冬"): "寒火最需木生、火助，水为挑战",
    ("丁", "春"): "木生丁火有气，防木多火塞",
    ("丁", "夏"): "炎上宜水、甲木引通",
    ("丁", "秋"): "金旺泄火，要根与印",
    ("丁", "冬"): "灯火怕寒水，木火为暖",
    ("戊", "春"): "木克土，宜火生土、金泄秀",
    ("戊", "夏"): "燥土喜水润、金泄",
    ("戊", "秋"): "金泄土气，火印有用",
    ("戊", "冬"): "寒湿土要火暖",
    ("己", "春"): "木克湿土，火暖土、金泄为顺",
    ("己", "夏"): "燥己宜水，防火土过炎",
    ("己", "秋"): "金多土虚，火印补气",
    ("己", "冬"): "湿寒宜火，水为困",
    ("庚", "春"): "木旺金缺火炼，土生金",
    ("庚", "夏"): "火克金，土印为救、水为泄",
    ("庚", "秋"): "金旺宜火制、水泄，忌再堆金",
    ("庚", "冬"): "寒金要火暖，土生有情",
    ("辛", "春"): "木旺克土泄金源，火炼要适度",
    ("辛", "夏"): "火旺金熔，水润、土印",
    ("辛", "秋"): "金气足，火有制则清",
    ("辛", "冬"): "寒金宜火，水多金沉",
    ("壬", "春"): "木泄水，金生水有源",
    ("壬", "夏"): "火旺水干，金生水、水克火",
    ("壬", "秋"): "金水相涵，防金冷水寒无火",
    ("壬", "冬"): "水旺宜火土，忌再添水",
    ("癸", "春"): "木泄弱癸，金印生身",
    ("癸", "夏"): "火土蒸发，金水为救",
    ("癸", "秋"): "金水清，微火调候更活",
    ("癸", "冬"): "寒水要火，土止水",
}

HOUR_ZHI = [
    (23, "子"), (1, "丑"), (3, "寅"), (5, "卯"), (7, "辰"), (9, "巳"),
    (11, "午"), (13, "未"), (15, "申"), (17, "酉"), (19, "戌"), (21, "亥"),
]

PLACES = {
    "beijing": ("Asia/Shanghai", 116.4074, 39.9042, "北京"),
    "北京": ("Asia/Shanghai", 116.4074, 39.9042, "北京"),
    "shanghai": ("Asia/Shanghai", 121.4737, 31.2304, "上海"),
    "上海": ("Asia/Shanghai", 121.4737, 31.2304, "上海"),
    "guangzhou": ("Asia/Shanghai", 113.2644, 23.1291, "广州"),
    "广州": ("Asia/Shanghai", 113.2644, 23.1291, "广州"),
    "shenzhen": ("Asia/Shanghai", 114.0579, 22.5431, "深圳"),
    "深圳": ("Asia/Shanghai", 114.0579, 22.5431, "深圳"),
    "hongkong": ("Asia/Hong_Kong", 114.1694, 22.3193, "香港"),
    "香港": ("Asia/Hong_Kong", 114.1694, 22.3193, "香港"),
    "taipei": ("Asia/Taipei", 121.5654, 25.0330, "台北"),
    "台北": ("Asia/Taipei", 121.5654, 25.0330, "台北"),
    "bangkok": ("Asia/Bangkok", 100.5018, 13.7563, "曼谷"),
    "曼谷": ("Asia/Bangkok", 100.5018, 13.7563, "曼谷"),
    "chonburi": ("Asia/Bangkok", 100.9847, 13.3611, "春武里"),
    "春武里": ("Asia/Bangkok", 100.9847, 13.3611, "春武里"),
    "sriracha": ("Asia/Bangkok", 100.9286, 13.1738, "诗里拉查"),
    "sri racha": ("Asia/Bangkok", 100.9286, 13.1738, "诗里拉查"),
    "pattaya": ("Asia/Bangkok", 100.8825, 12.9236, "芭提雅"),
    "singapore": ("Asia/Singapore", 103.8198, 1.3521, "新加坡"),
    "新加坡": ("Asia/Singapore", 103.8198, 1.3521, "新加坡"),
}


def _has_pair(rules: set[tuple[str, str]], a: str, b: str) -> bool:
    return (a, b) in rules or (b, a) in rules


def gan_index(g: str) -> int:
    return GAN.index(g)


def zhi_index(z: str) -> int:
    return ZHI.index(z)


def time_zhi_at(hour: int, minute: int) -> str:
    hm = hour * 60 + minute
    # 23:00-00:59 子, 01:00-02:59 丑, ...
    if hm >= 23 * 60 or hm < 60:
        return "子"
    for start, name in HOUR_ZHI[1:]:
        if start * 60 <= hm < (start + 2) * 60:
            return name
    return "亥"


def minutes_to_zhi_boundary(hour: int, minute: int) -> int:
    hm = hour * 60 + minute
    boundaries = [0, 60, 180, 300, 420, 540, 660, 780, 900, 1020, 1140, 1260, 1380, 1440]
    return min(abs(hm - b) if b != 1440 else min(hm, 1440 - hm) for b in boundaries)


def shishen(day_gan: str, other: str) -> str:
    me, ot = GAN_WX[day_gan], GAN_WX[other]
    same_polarity = (day_gan in YANG_GAN) == (other in YANG_GAN)
    if me == ot:
        rel = "same"
    elif GEN[me] == ot:
        rel = "I_gen"
    elif KE[me] == ot:
        rel = "I_ke"
    elif KE[ot] == me:
        rel = "ke_me"
    else:
        rel = "gen_me"
    return SHISHEN[(rel, same_polarity)]


def pillar_ss(day_gan: str, gan: str, zhi: str) -> dict[str, Any]:
    hidden = [
        {"gan": g, "qi": qi, "shishen": shishen(day_gan, g), "wuxing": GAN_WX[g]}
        for g, qi in HIDDEN[zhi]
    ]
    gz = gan + zhi
    return {
        "gan": gan,
        "zhi": zhi,
        "ganzhi": gz,
        "gan_shishen": shishen(day_gan, gan),
        "zhi_benqi_shishen": hidden[0]["shishen"],
        "hidden": hidden,
        "nayin": NAYIN[gz],
        "gan_wuxing": GAN_WX[gan],
        "zhi_wuxing": ZHI_WX[zhi],
    }


def changsheng(day_gan: str, zhi: str) -> str:
    start = zhi_index(CHANGSHENG_START[day_gan])
    target = zhi_index(zhi)
    if day_gan in YANG_GAN:
        offset = (target - start) % 12
    else:
        offset = (start - target) % 12
    return CHANGSHENG_NAMES[offset]


def kongwang_of(day_gz: str) -> str:
    if day_gz not in NAYIN:  # Keys cover all 60 valid stem–branch pairs.
        return ""
    # Walk back to 甲, then take the two branches not used by that 旬.
    start = zhi_index(day_gz[1]) - gan_index(day_gz[0])
    return ZHI[(start + 10) % 12] + ZHI[(start + 11) % 12]


def equation_of_time_minutes(dt_utc: datetime) -> float:
    n = int(dt_utc.timetuple().tm_yday)
    b = math.radians((360.0 / 365.0) * (n - 81))
    return 9.87 * math.sin(2 * b) - 7.53 * math.cos(b) - 1.5 * math.sin(b)


def apply_true_solar(local: datetime, longitude: float) -> tuple[datetime, dict[str, Any]]:
    utc = local.astimezone(ZoneInfo("UTC"))
    offset_h = local.utcoffset().total_seconds() / 3600.0
    meridian = offset_h * 15.0
    eot = equation_of_time_minutes(utc)
    lon_corr = 4.0 * (longitude - meridian)
    delta = lon_corr + eot
    tst = local + timedelta(minutes=delta)
    return tst, {
        "longitude": longitude,
        "timezone_meridian": round(meridian, 4),
        "longitude_correction_min": round(lon_corr, 2),
        "equation_of_time_min": round(eot, 2),
        "total_correction_min": round(delta, 2),
        "civil_local": local.isoformat(timespec="minutes"),
        "true_solar_local": tst.isoformat(timespec="minutes"),
    }


def solar_from_naive(dt: datetime) -> Solar:
    return Solar.fromYmdHms(dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)


def jieqi_moments(*years: int) -> list[tuple[str, datetime]]:
    """节气时刻，按北京时间（与 lunar_python 一致）。"""
    bj = ZoneInfo("Asia/Shanghai")
    out: list[tuple[str, datetime]] = []
    seen: set[tuple[str, str]] = set()
    for year in years:
        lunar = solar_from_naive(datetime(year, 6, 15, 12, 0)).getLunar()
        for name, solar in lunar.getJieQiTable().items():
            if name.isascii():
                continue
            dt = datetime(
                solar.getYear(), solar.getMonth(), solar.getDay(),
                solar.getHour(), solar.getMinute(), solar.getSecond(),
                tzinfo=bj,
            )
            key = (name, dt.isoformat())
            if key in seen:
                continue
            seen.add(key)
            out.append((name, dt))
    return out


def time_gan_from_day(day_gan: str, zhi: str) -> str:
    """五鼠遁：甲己还加甲，乙庚丙作初，丙辛从戊起，丁壬庚子居，戊癸壬子。"""
    return GAN[(gan_index(day_gan) % 5 * 2 + zhi_index(zhi)) % 10]


def is_night_zi(hour: int, minute: int) -> bool:
    return hour == 23


def is_early_zi(hour: int, minute: int) -> bool:
    return hour == 0


def find_relations(zhis: list[tuple[str, str]], gans: list[tuple[str, str]]) -> dict[str, list[str]]:
    """zhis/gans: list of (label, char)."""
    rel: dict[str, list[str]] = {
        "六冲": [], "六合": [], "三合": [], "半合": [], "六害": [], "相破": [],
        "三刑": [], "自刑": [], "天干五合": [], "天干相冲": [],
    }
    for i in range(len(zhis)):
        for j in range(i + 1, len(zhis)):
            a, b = zhis[i][1], zhis[j][1]
            lab = f"{zhis[i][0]}{a}–{zhis[j][0]}{b}"
            if _has_pair(CHONG, a, b):
                rel["六冲"].append(lab)
            if _has_pair(LIUHE, a, b):
                rel["六合"].append(lab)
            if _has_pair(HAI, a, b):
                rel["六害"].append(lab)
            if _has_pair(PO, a, b):
                rel["相破"].append(lab)
            if a == b and a in "辰午酉亥":
                rel["自刑"].append(lab)
            if {a, b} == {"子", "卯"}:
                rel["三刑"].append(lab)
    zset = [z for _, z in zhis]
    for trio, wx in SANHE.items():
        present = [p for p in trio if p in zset]
        if len(present) == 3:
            rel["三合"].append("".join(trio) + f"（{wx}）")
        elif len(present) == 2 and trio[1] in present:
            rel["半合"].append("".join(present) + f"（{wx}）")
    # 寅巳申 / 丑戌未
    for group in (("寅", "巳", "申"), ("丑", "戌", "未")):
        hit = [g for g in group if g in zset]
        if len(hit) >= 2:
            rel["三刑"].append("".join(hit))
    for i in range(len(gans)):
        for j in range(i + 1, len(gans)):
            a, b = gans[i][1], gans[j][1]
            lab = f"{gans[i][0]}{a}–{gans[j][0]}{b}"
            if _has_pair(GAN_HE, a, b):
                rel["天干五合"].append(lab)
            if _has_pair(GAN_CHONG, a, b):
                rel["天干相冲"].append(lab)
    return {k: v for k, v in rel.items() if v}


def element_counts(pillars: list[dict[str, Any]]) -> dict[str, float]:
    """本气 1.0 / 中气 0.5 / 余气 0.3；天干 1.0。粗算用。"""
    c = {"木": 0.0, "火": 0.0, "土": 0.0, "金": 0.0, "水": 0.0}
    qi_w = {"本气": 1.0, "中气": 0.5, "余气": 0.3}
    for p in pillars:
        c[p["gan_wuxing"]] += 1.0
        for h in p["hidden"]:
            c[h["wuxing"]] += qi_w[h["qi"]]
    return {k: round(v, 2) for k, v in c.items()}


def strength_notes(day_gan: str, month_zhi: str, pillars: dict[str, Any]) -> dict[str, Any]:
    me = GAN_WX[day_gan]
    yin = [k for k, v in GEN.items() if v == me][0]  # 生我者
    ben = HIDDEN[month_zhi][0][0]
    de_ling = GAN_WX[ben] == me
    de_yin_ling = GAN_WX[ben] == yin
    roots = []
    for pos, p in pillars.items():
        for h in p["hidden"]:
            if h["wuxing"] == me:
                roots.append(f"{pos}支{p['zhi']}{h['qi']}{h['gan']}")
    trans = []
    for pos, p in pillars.items():
        if pos == "日":
            continue
        if p["gan_wuxing"] == me:
            trans.append(f"{pos}干{p['gan']}比劫")
        elif p["gan_wuxing"] == yin:
            trans.append(f"{pos}干{p['gan']}印")
    no_root = len(roots) == 0
    return {
        "day_master": day_gan,
        "day_wuxing": me,
        "season": SEASON[month_zhi],
        "month_benqi": ben,
        "de_ling_bijie": de_ling,
        "month_is_yin": de_yin_ling,
        "roots": roots,
        "tougan_support": trans,
        "no_root": no_root,
        "from_pattern_warning": no_root,
        "tiao_hou_hint": TIAOHOU[(day_gan, SEASON[month_zhi])],
        "note": "强弱只给线索：月令权重最高，通根次之，透干再次。无根才考虑从格，不要默认从格。",
    }


def gods(day_gan: str, year_zhi: str, day_zhi: str) -> dict[str, Any]:
    return {
        "空亡_日柱": "",
        "驿马": sorted({YIMA[year_zhi], YIMA[day_zhi]}),
        "桃花": sorted({TAOHUA[year_zhi], TAOHUA[day_zhi]}),
        "华盖": sorted({HUAGAI[year_zhi], HUAGAI[day_zhi]}),
        "天乙贵人": TIANYI[day_gan],
        "note": "神煞只作标签，不驱动解盘结论。",
    }


@dataclass
class Birth:
    civil_local: datetime
    tz_name: str
    longitude: Optional[float]
    sex: Optional[str]  # male/female/None
    place: str
    calendar_in: str
    lunar_text: str
    hour_unknown: bool
    true_solar_mode: str
    night_zi_time_gan: str


def parse_place(place: str) -> tuple[Optional[str], Optional[float], Optional[float], str]:
    if not place:
        return None, None, None, ""
    key = place.strip().lower()
    # try exact then first token
    for k, v in PLACES.items():
        if k.lower() == key or k == place.strip():
            return v
    compact = place.strip().replace(" ", "").lower()
    for k, v in PLACES.items():
        if k.lower().replace(" ", "") in compact or compact in k.lower().replace(" ", ""):
            return v
    return None, None, None, place


def compute(birth: Birth, now: Optional[datetime] = None) -> dict[str, Any]:
    warnings: list[str] = []
    bj_tz = ZoneInfo("Asia/Shanghai")
    local = birth.civil_local
    tst_info = None
    used = local
    if birth.true_solar_mode in {"on", "auto"}:
        if birth.longitude is None:
            if birth.true_solar_mode == "on":
                raise ValueError("true solar requested but longitude is missing")
            warnings.append("未给经度，真太阳时未校正，仅用当地钟表时。")
        else:
            tst_used, tst_info = apply_true_solar(local, birth.longitude)
            if birth.true_solar_mode == "on":
                used = tst_used
            else:
                # auto: keep civil, warn if 时辰会变
                if time_zhi_at(tst_used.hour, tst_used.minute) != time_zhi_at(local.hour, local.minute):
                    warnings.append(
                        f"真太阳时会把时辰从{time_zhi_at(local.hour, local.minute)}改为"
                        f"{time_zhi_at(tst_used.hour, tst_used.minute)}（校正约"
                        f"{tst_info['total_correction_min']}分钟）。默认仍用钟表时；"
                        f"若要改用真太阳时请重跑 --true-solar on。"
                    )

    beijing = used.astimezone(bj_tz)
    # 年柱月柱：以出生绝对时刻对照北京节气
    solar_bj = solar_from_naive(beijing.replace(tzinfo=None))
    lunar_bj = solar_bj.getLunar()
    ec_bj = lunar_bj.getEightChar()
    ec_bj.setSect(2)

    # 日柱时柱：用排盘用时的当地日期钟点 + 夜子时
    naive_local = used.replace(tzinfo=None)
    solar_loc = solar_from_naive(naive_local)
    lunar_loc = solar_loc.getLunar()
    ec_loc = lunar_loc.getEightChar()
    ec_loc.setSect(2)

    year_gz = ec_bj.getYear()
    month_gz = ec_bj.getMonth()
    day_gz = ec_loc.getDay()  # Exact2: 夜子时不换日
    day_gan, day_zhi = day_gz[0], day_gz[1]

    hour_u, minute_u = used.hour, used.minute
    zhi_t = time_zhi_at(hour_u, minute_u)
    if birth.night_zi_time_gan == "next" and is_night_zi(hour_u, minute_u):
        # 6tail native: 时干用次日日干
        gan_t = lunar_loc.getTimeGan()
    else:
        gan_t = time_gan_from_day(day_gan, zhi_t)
    time_gz = gan_t + zhi_t

    if birth.hour_unknown:
        time_gz = None

    pillars_raw = [
        ("年", year_gz),
        ("月", month_gz),
        ("日", day_gz),
    ]
    if time_gz:
        pillars_raw.append(("时", time_gz))

    named: dict[str, Any] = {}
    for label, gz in pillars_raw:
        p = pillar_ss(day_gan, gz[0], gz[1])
        if label == "日":
            p["gan_shishen"] = "日主"
        p["changsheng"] = changsheng(day_gan, p["zhi"])
        named[label] = p

    zhis = [(lab, named[lab]["zhi"]) for lab in named]
    gans = [(lab, named[lab]["gan"]) for lab in named]
    relations = find_relations(zhis, gans)

    hour_alts = []
    if birth.hour_unknown:
        for z in ZHI:
            g = time_gan_from_day(day_gan, z)
            hour_alts.append(pillar_ss(day_gan, g, z))

    jq_list = jieqi_moments(beijing.year - 1, beijing.year, beijing.year + 1)
    nearest = None
    nearest_sec = 10**12
    for name, moment in jq_list:
        d = abs((beijing - moment).total_seconds())
        if d < nearest_sec:
            nearest_sec = d
            nearest = (name, moment)
    if nearest and nearest_sec <= 30 * 60:
        warnings.append(
            f"距节气「{nearest[0]}」{int(nearest_sec/60)}分钟（{nearest[1].isoformat(timespec='minutes')} 北京时间）。"
            "年柱或月柱可能因交节时刻来源不同而争议，请在命盘档案写明。"
        )

    mins_to_hour = minutes_to_zhi_boundary(hour_u, minute_u)
    if not birth.hour_unknown and mins_to_hour <= 15:
        warnings.append(f"距时辰交界约{mins_to_hour}分钟，时柱存在争议。")

    if not birth.hour_unknown and is_night_zi(hour_u, minute_u):
        warnings.append("夜子时：日柱用当天，时支为子。")
    if not birth.hour_unknown and is_early_zi(hour_u, minute_u):
        warnings.append("早子时：日柱已进次日，时支为子。")

    # 大运
    luck = None
    if birth.sex in {"male", "female"}:
        gender = 1 if birth.sex == "male" else 0
        yun = ec_bj.getYun(gender, 1)
        start_solar = yun.getStartSolar()
        dayuns = []
        for dy in yun.getDaYun(10):
            gz = dy.getGanZhi() or "童限"
            item = {
                "ganzhi": gz,
                "start_age": dy.getStartAge(),
                "end_age": dy.getEndAge(),
                "start_year": dy.getStartYear(),
                "end_year": dy.getEndYear(),
            }
            if gz != "童限" and len(gz) == 2:
                item["gan_shishen"] = shishen(day_gan, gz[0])
                item["zhi_benqi_shishen"] = shishen(day_gan, HIDDEN[gz[1]][0][0])
                item["nayin"] = NAYIN.get(gz, "")
            dayuns.append(item)
        luck = {
            "forward": yun.isForward(),
            "direction": "顺行" if yun.isForward() else "逆行",
            "start_years": yun.getStartYear(),
            "start_months": yun.getStartMonth(),
            "start_days": yun.getStartDay(),
            "jiaoyun_solar": start_solar.toYmd(),
            "steps": dayuns,
        }

    now = now or datetime.now(tz=bj_tz)
    now_bj = now.astimezone(bj_tz)
    solar_now = solar_from_naive(now_bj.replace(tzinfo=None))
    ec_now = solar_now.getLunar().getEightChar()
    liunian = ec_now.getYear()
    liuyue = ec_now.getMonth()

    current_dayun = None
    if luck:
        y = now_bj.year
        for step in luck["steps"]:
            if step["start_year"] <= y <= step["end_year"]:
                current_dayun = step
                break

    # 流年 ±2 around now, 立春换年 already in ec_now.getYear
    liunian_list = []
    for y in range(now_bj.year - 2, now_bj.year + 4):
        s = Solar.fromYmdHms(y, 6, 15, 12, 0, 0).getLunar().getEightChar()
        gz = s.getYear()
        liunian_list.append({
            "year": y,
            "ganzhi": gz,
            "gan_shishen": shishen(day_gan, gz[0]),
            "zhi_benqi_shishen": shishen(day_gan, HIDDEN[gz[1]][0][0]),
            "is_current": gz == liunian and y == now_bj.year,
        })

    four = [named[k] for k in ("年", "月", "日") + (("时",) if "时" in named else ())]
    strength = strength_notes(day_gan, named["月"]["zhi"], named)
    if "时" not in named:
        strength["note"] += " 时柱未知，通根与强弱不完整。"

    shensha = gods(day_gan, named["年"]["zhi"], named["日"]["zhi"])
    shensha["空亡_日柱"] = kongwang_of(day_gz)

    lunar_text = lunar_loc.toString()

    result = {
        "ok": True,
        "school": {
            "year_month": "立春/十二节交节时刻（lunar_python 北京时间）",
            "day": "夜子时（23:00-00:00）日柱不进日；00:00后进次日",
            "time_gan": (
                "五鼠遁配所采用的日干（默认：夜子时配当天）"
                if birth.night_zi_time_gan == "day_pillar"
                else "陆氏夜子时：仅 23:00–00:00 的时干配次日日干（6tail 原生），日柱不换"
            ),
            "hidden_stems": "巳藏干沿用旧版（本气／中气／余气）：" + "、".join(gan for gan, _ in HIDDEN["巳"]),
            "timezone": "节气用出生绝对时刻；时辰用排盘当地钟点（或真太阳时）",
            "yun": "阳年男/阴年女顺行，阴年男/阳年女逆行；三天折一岁",
        },
        "input": {
            "civil_local": local.isoformat(timespec="minutes"),
            "used_local": used.isoformat(timespec="minutes"),
            "beijing": beijing.isoformat(timespec="minutes"),
            "timezone": birth.tz_name,
            "place": birth.place,
            "longitude": birth.longitude,
            "sex": birth.sex,
            "calendar_in": birth.calendar_in,
            "hour_unknown": birth.hour_unknown,
            "true_solar_mode": birth.true_solar_mode,
        },
        "true_solar": tst_info,
        "lunar": lunar_text,
        "pillars": named,
        "day_master": {"gan": day_gan, "wuxing": GAN_WX[day_gan]},
        "relations": relations,
        "strength": strength,
        "counts": element_counts(four),
        "shensha": shensha,
        "luck": luck,
        "current": {
            "now": now_bj.isoformat(timespec="minutes"),
            "liunian": liunian,
            "liuyue": liuyue,
            "dayun": current_dayun,
        },
        "liunian_nearby": liunian_list,
        "hour_alternatives": hour_alts,
        "warnings": warnings,
        "nearest_jieqi": {
            "name": nearest[0] if nearest else None,
            "beijing": nearest[1].isoformat(timespec="minutes") if nearest else None,
            "delta_minutes": int(nearest_sec / 60) if nearest else None,
        },
    }
    return result


def format_markdown(data: dict[str, Any]) -> str:
    p = data["pillars"]
    order = [k for k in ("年", "月", "日", "时") if k in p]
    dm = data["day_master"]
    lines = []
    lines.append("## 命盘档案（程序输出，勿改四柱）")
    lines.append("")
    lines.append(f"- 日主：{dm['gan']}（{dm['wuxing']}）")
    lines.append(f"- 当地用时：{data['input']['used_local']}（{data['input']['timezone']}）")
    lines.append(f"- 北京对照：{data['input']['beijing']}")
    lines.append(f"- 农历：{data['lunar']}")
    if data["input"]["sex"]:
        lines.append(f"- 性别：{'乾造' if data['input']['sex']=='male' else '坤造'}")
    lines.append(f"- 口径：{data['school']['day']}；{data['school']['time_gan']}")
    lines.append(f"- 藏干口径：{data['school']['hidden_stems']}")
    lines.append("")
    header = "| | " + " | ".join(f"{k}柱" for k in order) + " |"
    sep = "|" + "|".join(["---"] * (len(order) + 1)) + "|"
    def row(title, fn):
        return "| " + title + " | " + " | ".join(fn(p[k]) for k in order) + " |"
    lines += [
        header, sep,
        row("十神", lambda x: x["gan_shishen"]),
        row("天干", lambda x: f"{x['gan']}（{x['gan_wuxing']}）"),
        row("地支", lambda x: f"{x['zhi']}（{x['zhi_wuxing']}）"),
        row("藏干", lambda x: " ".join(f"{h['gan']}{h['shishen']}" for h in x["hidden"])),
        row("纳音", lambda x: x["nayin"]),
        row("长生", lambda x: x["changsheng"]),
    ]
    lines.append("")
    if data["warnings"]:
        lines.append("### 警示")
        for w in data["warnings"]:
            lines.append(f"- {w}")
        lines.append("")
    st = data["strength"]
    lines.append("### 强弱与调候线索（粗算）")
    lines.append(f"- 月令：{p['月']['zhi']}（{st['season']}），本气{st['month_benqi']}；得令比劫={st['de_ling_bijie']}，月令为印={st['month_is_yin']}")
    lines.append(f"- 通根：{', '.join(st['roots']) if st['roots'] else '无'}")
    lines.append(f"- 透干生助：{', '.join(st['tougan_support']) if st['tougan_support'] else '无'}")
    lines.append(f"- 五行粗分：{data['counts']}")
    lines.append(f"- 调候线索：{st['tiao_hou_hint']}")
    lines.append(f"- {st['note']}")
    lines.append("")
    if data["relations"]:
        lines.append("### 刑冲合害")
        for k, v in data["relations"].items():
            lines.append(f"- {k}：{'；'.join(v)}")
        lines.append("")
    luck = data["luck"]
    if luck:
        lines.append("### 大运")
        lines.append(
            f"- {luck['direction']}；起运约{luck['start_years']}年{luck['start_months']}个月"
            f"{luck['start_days']}天；交运公历 {luck['jiaoyun_solar']}"
        )
        cur = data["current"]["dayun"]
        if cur:
            lines.append(f"- 当前大运：{cur['ganzhi']}（{cur.get('gan_shishen','')}）{cur['start_year']}-{cur['end_year']}，虚岁{cur['start_age']}-{cur['end_age']}")
        lines.append("")
        lines.append("| 干支 | 十神 | 起年 | 止年 | 起岁 | 止岁 |")
        lines.append("|---|---|---|---|---|---|")
        for s in luck["steps"]:
            lines.append(
                f"| {s['ganzhi']} | {s.get('gan_shishen','')} | {s['start_year']} | {s['end_year']} | {s['start_age']} | {s['end_age']} |"
            )
        lines.append("")
    lines.append(f"### 流年（立春换年；当前 {data['current']['liunian']}）")
    lines.append("| 公历年 | 干支 | 十神 |")
    lines.append("|---|---|---|")
    for n in data["liunian_nearby"]:
        mark = " ←" if n["is_current"] else ""
        lines.append(f"| {n['year']} | {n['ganzhi']}{mark} | {n['gan_shishen']} |")
    lines.append("")
    if data["hour_alternatives"]:
        lines.append("### 时柱未知：十二时辰候选")
        lines.append(", ".join(x["ganzhi"] for x in data["hour_alternatives"]))
        lines.append("")
    lines.append("解盘时加载 `references/ethics.md` 与 `references/strength-and-yongshen.md`，禁止改动以上四柱。")
    return "\n".join(lines) + "\n"


def build_birth_from_args(args: argparse.Namespace) -> Birth:
    place_tz, place_lon, _lat, place_label = parse_place(args.place or "")
    tz_name = args.timezone or place_tz
    if not tz_name:
        raise ValueError("必须提供 --timezone 或可识别的 --place（如 北京/曼谷/台北）")
    lon = args.longitude if args.longitude is not None else place_lon
    sex = args.sex
    hour_unknown = args.hour_unknown

    if args.calendar == "lunar":
        if not args.lunar_date:
            raise ValueError("农历请用 --lunar-date YYYY-M-D 和 --time HH:MM")
        y, m, d = [int(x) for x in args.lunar_date.split("-")]
        if args.leap_month:
            m = -abs(m)
        hh, mm = 12, 0
        if args.time and not hour_unknown:
            hh, mm = [int(x) for x in args.time.split(":")]
        lunar = Lunar.fromYmdHms(y, m, d, hh, mm, 0)
        solar = lunar.getSolar()
        naive = datetime(solar.getYear(), solar.getMonth(), solar.getDay(), hh, mm)
        lunar_text = lunar.toString()
        calendar_in = "lunar"
    else:
        if not args.date:
            raise ValueError("公历请用 --date YYYY-MM-DD 和 --time HH:MM")
        y, m, d = [int(x) for x in args.date.split("-")]
        hh, mm = 12, 0
        if args.time and not hour_unknown:
            hh, mm = [int(x) for x in args.time.split(":")]
        naive = datetime(y, m, d, hh, mm)
        lunar_text = ""
        calendar_in = "solar"

    tz = ZoneInfo(tz_name)
    local = naive.replace(tzinfo=tz)
    return Birth(
        civil_local=local,
        tz_name=tz_name,
        longitude=lon,
        sex=sex,
        place=place_label or (args.place or ""),
        calendar_in=calendar_in,
        lunar_text=lunar_text,
        hour_unknown=hour_unknown,
        true_solar_mode=args.true_solar,
        night_zi_time_gan=args.night_zi_time_gan,
    )


def main(argv: Optional[list[str]] = None) -> int:
    parser = argparse.ArgumentParser(description="八字排盘（必须由技能调用，禁止口算四柱）")
    parser.add_argument("--calendar", choices=["solar", "lunar"], default="solar")
    parser.add_argument("--date", help="公历 YYYY-MM-DD")
    parser.add_argument("--lunar-date", help="农历 YYYY-M-D（闰月加 --leap-month）")
    parser.add_argument("--leap-month", action="store_true")
    parser.add_argument("--time", help="HH:MM，24h")
    parser.add_argument("--hour-unknown", action="store_true")
    parser.add_argument("--timezone", help="IANA, e.g. Asia/Bangkok, Asia/Shanghai")
    parser.add_argument("--place", help="北京/上海/曼谷/春武里/台北/香港/新加坡 ...")
    parser.add_argument("--longitude", type=float)
    parser.add_argument("--sex", choices=["male", "female"])
    parser.add_argument("--true-solar", choices=["off", "auto", "on"], default="auto")
    parser.add_argument(
        "--night-zi-time-gan", choices=["day_pillar", "next"], default="day_pillar",
        help="夜子时（23:00–00:00）日柱不换。day_pillar（默认）：时干按当天；next（陆氏）：时干按次日。",
    )
    parser.add_argument("--now", help="流年参照 YYYY-MM-DD")
    parser.add_argument("--json", action="store_true")
    parser.add_argument("--both", action="store_true", help="先 markdown 再 JSON")
    args = parser.parse_args(argv)

    try:
        birth = build_birth_from_args(args)
        now = None
        if args.now:
            now = datetime.fromisoformat(args.now).replace(tzinfo=ZoneInfo(birth.tz_name))
        data = compute(birth, now=now)
    except Exception as e:
        err = {"ok": False, "error": str(e)}
        print(json.dumps(err, ensure_ascii=False, indent=2))
        return 1

    if args.json and not args.both:
        print(json.dumps(data, ensure_ascii=False, indent=2))
    elif args.both:
        print(format_markdown(data))
        print("\n<!-- JSON -->\n")
        print(json.dumps(data, ensure_ascii=False, indent=2))
    else:
        print(format_markdown(data))
    return 0


if __name__ == "__main__":
    sys.exit(main())
