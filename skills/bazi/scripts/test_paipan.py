#!/usr/bin/env python3
"""Regression checks for pillars and chart annotations. Run: python3 scripts/test_paipan.py"""
from __future__ import annotations

import sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

sys.path.insert(0, str(Path(__file__).resolve().parent))
from paipan import Birth, compute, find_relations, format_markdown, kongwang_of, time_gan_from_day, time_zhi_at


BJ = "Asia/Shanghai"


def birth(dt: datetime, sex="male", **kw) -> Birth:
    return Birth(
        civil_local=dt,
        tz_name=BJ,
        longitude=kw.get("longitude", 116.4),
        sex=sex,
        place="北京",
        calendar_in="solar",
        lunar_text="",
        hour_unknown=kw.get("hour_unknown", False),
        true_solar_mode=kw.get("true_solar_mode", "off"),
        night_zi_time_gan=kw.get("night_zi_time_gan", "day_pillar"),
    )


def gz(data, key):
    return data["pillars"][key]["ganzhi"]


def assert_eq(label, got, expected):
    if got != expected:
        raise SystemExit(f"FAIL {label}: got {got!r} expected {expected!r}")
    print(f"  ok {label} = {got}")


def check_kongwang():
    stems = "甲乙丙丁戊己庚辛壬癸"
    branches = "子丑寅卯辰巳午未申酉戌亥"
    expected_by_xun = ("戌亥", "申酉", "午未", "辰巳", "寅卯", "子丑")
    for i in range(60):
        gz = stems[i % 10] + branches[i % 12]
        assert kongwang_of(gz) == expected_by_xun[i // 10], gz
    assert kongwang_of("甲丑") == ""
    assert kongwang_of("") == ""
    print("  ok all 60 日柱空亡 values")


def check_relations():
    cases = (
        ("六冲", "子午 丑未 寅申 卯酉 辰戌 巳亥", False),
        ("六合", "子丑 寅亥 卯戌 辰酉 巳申 午未", False),
        ("六害", "子未 丑午 寅巳 卯辰 申亥 酉戌", False),
        ("相破", "子酉 丑辰 寅亥 卯午 巳申 未戌", False),
        ("天干五合", "甲己 乙庚 丙辛 丁壬 戊癸", True),
        ("天干相冲", "甲庚 乙辛 丙壬 丁癸", True),
    )
    for kind, groups, heavenly in cases:
        for a, b in groups.split():
            for left, right in ((a, b), (b, a)):
                pairs = [("年", left), ("月", right)]
                rel = find_relations([], pairs) if heavenly else find_relations(pairs, [])
                assert rel.get(kind) == [f"年{left}–月{right}"], (kind, left, right)
    assert find_relations([("年", "子"), ("月", "寅")], [("年", "甲"), ("月", "乙")]) == {}
    print("  ok all 33 relationship pairs in both directions")


def main():
    tz = ZoneInfo(BJ)
    check_kongwang()
    check_relations()

    print("time tables")
    assert_eq("noon zhi", time_zhi_at(12, 0), "午")
    assert_eq("23:30 zhi", time_zhi_at(23, 30), "子")
    assert_eq("00:30 zhi", time_zhi_at(0, 30), "子")
    assert_eq("03:30 zhi", time_zhi_at(3, 30), "寅")
    assert_eq("丙+子", time_gan_from_day("丙", "子"), "戊")
    assert_eq("丙+午", time_gan_from_day("丙", "午"), "甲")
    assert_eq("丙+寅", time_gan_from_day("丙", "寅"), "庚")

    print("1990-01-01 12:00 CST male")
    d = compute(birth(datetime(1990, 1, 1, 12, 0, tzinfo=tz)))
    assert_eq("年", gz(d, "年"), "己巳")
    assert_eq("月", gz(d, "月"), "丙子")
    assert_eq("日", gz(d, "日"), "丙寅")
    assert_eq("时", gz(d, "时"), "甲午")
    assert d["luck"]["direction"] == "逆行"
    assert "时干甲印" in d["strength"]["tougan_support"]
    assert [(h["gan"], h["qi"]) for h in d["pillars"]["年"]["hidden"]] == [
        ("丙", "本气"), ("戊", "中气"), ("庚", "余气"),
    ]
    assert "丙、戊、庚" in d["school"]["hidden_stems"]
    assert "丙、戊、庚" in format_markdown(d)

    print("1990-01-07 12:00 CST — 壬申日空亡")
    d = compute(birth(datetime(1990, 1, 7, 12, 0, tzinfo=tz)))
    assert_eq("日", gz(d, "日"), "壬申")
    assert_eq("空亡", d["shensha"]["空亡_日柱"], "戌亥")

    print("1990-01-01 23:30 night zi — 日柱不进日, 时干配当天")
    d = compute(birth(datetime(1990, 1, 1, 23, 30, tzinfo=tz)))
    assert_eq("年", gz(d, "年"), "己巳")
    assert_eq("日", gz(d, "日"), "丙寅")
    assert_eq("时", gz(d, "时"), "戊子")
    lu = compute(birth(datetime(1990, 1, 1, 23, 30, tzinfo=tz), night_zi_time_gan="next"))
    assert [gz(lu, k) for k in ("年", "月", "日")] == [gz(d, k) for k in ("年", "月", "日")]
    assert_eq("陆氏时", gz(lu, "时"), "庚子")
    assert "陆氏夜子时" in format_markdown(lu)

    print("1990-01-02 00:30 early zi — 日柱进次日")
    d = compute(birth(datetime(1990, 1, 2, 0, 30, tzinfo=tz)))
    assert_eq("日", gz(d, "日"), "丁卯")
    assert_eq("时", gz(d, "时"), "庚子")
    lu = compute(birth(datetime(1990, 1, 2, 0, 30, tzinfo=tz), night_zi_time_gan="next"))
    assert lu["pillars"] == d["pillars"]

    print("1990-01-01 03:30 寅时")
    d = compute(birth(datetime(1990, 1, 1, 3, 30, tzinfo=tz)))
    assert_eq("时", gz(d, "时"), "庚寅")

    print("立春 1990-02-04 10:14 CST")
    d = compute(birth(datetime(1990, 2, 4, 10, 0, tzinfo=tz)))
    assert_eq("立春前 年", gz(d, "年"), "己巳")
    d = compute(birth(datetime(1990, 2, 4, 10, 30, tzinfo=tz)))
    assert_eq("立春后 年", gz(d, "年"), "庚午")
    assert_eq("立春后 月", gz(d, "月"), "戊寅")

    print("Thailand 1990-02-04 09:20 ICT = 10:20 CST, after 立春")
    bkk = ZoneInfo("Asia/Bangkok")
    d = compute(Birth(
        civil_local=datetime(1990, 2, 4, 9, 20, tzinfo=bkk),
        tz_name="Asia/Bangkok",
        longitude=100.5,
        sex="male",
        place="曼谷",
        calendar_in="solar",
        lunar_text="",
        hour_unknown=False,
        true_solar_mode="off",
        night_zi_time_gan="day_pillar",
    ))
    assert_eq("曼谷立春后 年", gz(d, "年"), "庚午")
    assert_eq("曼谷当地时辰", gz(d, "时")[1], "巳")  # 09:20 = 巳, not 午

    print("hour unknown")
    d = compute(birth(datetime(1990, 1, 1, 12, 0, tzinfo=tz), hour_unknown=True))
    assert "时" not in d["pillars"]
    assert len(d["hour_alternatives"]) == 12
    assert d["strength"]["tougan_support"] == ["月干丙比劫"]
    assert "时干丙比劫" not in format_markdown(d)

    print("ALL PASSED")


if __name__ == "__main__":
    main()
