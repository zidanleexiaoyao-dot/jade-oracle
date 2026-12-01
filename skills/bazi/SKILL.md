---
name: bazi
description: >
  四柱八字专业排盘与解盘 (BaZi / Four Pillars). Use when the user mentions
  八字, 四柱, 排盘, 生辰八字, 天干地支, 日主, 十神, 大运, 流年, 喜用神,
  格局, 伤官配印, 食神生财, 五行旺衰, 命局, bazi, ba zi, four pillars.
  Also use for 陆致极, 命运的求索, 中国命理学简史及推演方法, BaZi history,
  八字命理学进阶教程, 四视角分析, or the supplied companion 调候计分 scheme.
  Also when they want 命运/性格/事业/婚姻/财运 AND explicitly want 八字.
  Do NOT use for Western astrology, 紫微斗数, 奇门, 六爻, or 合婚配对
  (those are ziwei-doushu / qimen-dunjia / hehun) unless they asked for 八字.
  NEVER invent 四柱: run scripts/paipan.py, or only interpret a chart the user pasted.
---

# 八字排盘与解盘

两截工作：**四柱必须由脚本（或用户贴出的盘）给出；解盘可以文学化，但不得改柱。**

本技能综合《子平真诠》《滴天髓》《穷通宝鉴》《渊海子平》的推演顺序，不在正文堆古诀。口诀与盘面冲突时，**以盘面推演为准**。

## 陆致极《命运的求索》知识

已加入这部书的主题学习笔记。问命理学史、书中观点、术语或流派比较时，先读 [学习索引](references/lu-zhiji-reading-guide.md)，再按问题加载对应笔记；这类问题无需出生资料。做个人命盘仍执行本技能的脚本及资料规则。

区分本技能原有默认口径与作者口径，尤其是“用神”的不同含义、取格范围及调候优先的问题。用户明确要求按本书分析时，依 [方法辨析](references/lu-zhiji-methods.md) 说明所用分支及差异；默认排盘口径不变；用户明确选择陆氏夜子时时，按下文选项由脚本重排，不手改四柱。书中“虚神”只可标记为学说推论，不作为实有干支加入计算。涉及准确性、医学、心理学或宿命论时，读 [局限与证据边界](references/lu-zhiji-limits.md)。

## 两份补充材料的整合应用

用户提供的部署稿与理论整理稿已合并为 [四视角整合指导](references/lu-zhiji-integrated-system.md)。完整陆氏解盘按强弱、调候、格局、形象四个视角展开，再分析岁运及用户关心的现实主题；单一问题只加载相关部分。需要图解长报告时使用 [整合模板](references/lu-zhiji-report-template.md)，不再重复下面的八段长模板。

需要材料中的调候分数或量化报告时，读取 [补充计分说明](references/lu-zhiji-companion-scoring.md)，在已有完整四柱后运行 `scripts/lu_companion_analysis.py`。工具提供逐柱分项、总分及主气/其他藏气统计，不自动判九级强弱、取用神或推出健康与人生事件。将该分值标为用户补充方案；《进阶教程》第一章所供笔记的三张表与之相符，但原书表页仍未独立核验。九级语言仅在有充分定性证据且需要细分时使用。缺时辰不可给完整S；虚神不加入实有干支或算式。

原书、补充稿与现有口径的冲突已在整合指导中列明，尤其是取格、运限、巳的中余气顺序及康熙例“辰不藏甲”的区别。采用说明过的规则，不把相互矛盾的文本拼成一个结论。

## 陆致极《八字命理学进阶教程》

用户提供的序、前言及第 1–13 章研读笔记已按主题整合，先读 [进阶索引](references/lu-zhiji-advanced-index.md)，再选模型、干支/岁运、六亲、学业/事业/财富或历史局限的参考。只有用户要进阶解释、相关专题或比较流派时加载；一般解盘不需要逐章阅读。按书中方法解释时标明章页和二次笔记来源，区分可核实的四柱数据与所采口径；进阶条件不替代原有排盘规则。疾病、寿命与灾祸只用于文献讨论，不从本人的盘给诊断、预警或具体日期。

## 默认口径（写进命盘档案，勿暗中更换）

- 年柱：立春**交节时刻**分年，不是正月初一，也不是 1 月 1 日。
- 月柱：十二节分月（立春寅、惊蛰卯、清明辰、立夏巳、芒种午、小暑未、立秋申、白露酉、寒露戌、立冬亥、大雪子、小寒丑）。
- **夜子时 23:00–00:00**：日柱不进日；时支子；时干按**当天**日干五鼠遁。
- **早子时 00:00–01:00**：日柱进次日；时干按次日日干。
- **巳藏干沿用旧版**：丙本气、戊中气、庚余气（丙、戊、庚）。命盘标明此口径；陆氏笔记采用丙、庚、戊，比较时另注明，不改脚本输出。
- 节气用出生的**绝对时刻**（当地时区转到北京时间再比交节）。时辰用**当地钟表时**。真太阳时仅 `--true-solar on` 或 auto 警示时处理。
- 大运：年干阳男/阴女顺行，阴男/阳女逆行；三天折一岁（一天四月、一时辰十天）。
- 与 `ziwei-doushu` 默认同一套夜子时，便于交叉校验。

日历引擎：`lunar_python`（6tail）。自测：`python3 scripts/test_paipan.py`。

---

## 0. 硬规则

1. **禁止口算四柱**（立春、日柱、海外时区尤其不准）。能跑脚本必须跑；跑失败就停。
2. **不能跑脚本时**：只解用户贴来的现成盘，并标明「未用本脚本复核」。没有现成盘就追问，**不要用模型记忆排一盘「大概对」的八字**。
3. 要素不齐不排。缺历法、日期、时区/地点、性别（若要大运）时先问。缺时辰可排年月日 + 十二时辰候选。
4. **先回显、等确认，再起盘。** 用户已有软件盘：先对脚本，不一致先谈口径，让用户选解哪一盘。
5. 解盘读 [references/ethics.md](references/ethics.md)。健康/法律/财务只做结构提醒，不替代专业意见，不预言死亡。

---

## 1. 先认需求（不要所有请求都从头排）

| 用户要的 | 做法 |
|---|---|
| 术语、流派、某十神含义 | 先解释，再问是否落到自己的盘 |
| 已有截图/软件盘 | 校盘 → 解盘。可跑脚本对照，不先覆盖用户的盘 |
| 某一主题（事业/感情/流年） | 仍要四柱；解盘可侧重该维 |
| 两人配不配 | 转 `hehun`；本技能只提供各自八字结构 |
| 紫微/奇门 | 转对应技能；不要混术语 |

一次追问 1–4 个会改盘的问题。推荐顺序：这次最想看什么 → 是否已有盘 → 公历或农历+年月日+时分 → 性别+地点/时区 → 子时/真太阳时偏好（若有）。

回显（等用户说「对」）：

> 您提供的信息是：公历/农历 YYYY年MM月DD日 HH:MM，时区/地点 X，性别乾造/坤造。将按立春分年、十二节分月、夜子时不换日排盘；时辰用当地钟表时。请确认是否开排。

农历须问闰月；回显里同时写出脚本换算后的公历。中国 1986–1991 夏令时：问清是夏令时还是标准北京时间。

---

## 2. 起盘（只准用脚本或用户贴盘）

在**本技能目录**下运行（`scripts/paipan.py` 与本 `SKILL.md` 同包）：

```bash
pip install -r scripts/requirements.txt   # 一次即可，包名 lunar_python

python3 scripts/paipan.py \
  --date 1990-01-01 --time 12:00 \
  --place 北京 --sex male --both

python3 scripts/paipan.py --calendar lunar \
  --lunar-date 1989-12-5 --time 12:00 \
  --timezone Asia/Shanghai --sex female --both

python3 scripts/paipan.py --date 1990-01-01 --hour-unknown --place 曼谷 --both

python3 scripts/paipan.py --date 1990-01-01 --time 23:50 \
  --place 春武里 --sex male --true-solar on --both
```

`--sex male|female`。`--place`：北京/上海/广州/深圳/香港/台北/曼谷/春武里/诗里拉查/芭提雅/新加坡。其他地点：`--timezone Asia/Bangkok --longitude 100.5`。

排盘用时落在 **23:00–00:00**，若用户要求陆氏解盘或要核对时干不同的旧盘，明确提供两种选择：默认 `--night-zi-time-gan day_pillar` 按当天日干取时干；**陆氏夜子时** `--night-zi-time-gan next` 按次日日干取时干。两种均不换日柱，00:00 后规则相同。用户明确选择陆氏夜子时就用 `next`，否则保留默认；把所选规则写进回显和命盘，勿静默切换。

stdout 的四柱、藏干、大运、流年、`warnings` **禁止手改**。金标对照：[references/examples.md](references/examples.md)。

### 缺信息 / 边界

- 缺时区：停。海外出生不要把当地钟点当北京时间。
- 缺时辰：年月日 + 十二候选；大运若按正午占位，必须写「误差可到数年」。
- 距时辰交界 ≤15 分钟或距节气 ≤30 分钟：主盘用脚本默认，另写争议柱。
- 真太阳时 auto 警示时辰会变：给两种盘，问用钟表时还是真太阳时。

---

## 3. 解盘前按需加载（不要一次全读）

| 问题 | 读 |
|---|---|
| 任何解盘 | [references/ethics.md](references/ethics.md) |
| 身强、从格、喜用、调候、正格 | [references/strength-and-yongshen.md](references/strength-and-yongshen.md) |
| 十神人生维、校历史事件、与紫微协同、输出骨架 | [references/interpretation.md](references/interpretation.md) |
| 刑冲合害怎么讲 | [references/clashes-and-combinations.md](references/clashes-and-combinations.md) |
| 大运流年 | [references/luck-cycles.md](references/luck-cycles.md) |
| 口诀核对 | [references/ganzhi-tables.md](references/ganzhi-tables.md) |
| 陆致极著作、命理学史、古法与今法 | [references/lu-zhiji-reading-guide.md](references/lu-zhiji-reading-guide.md) → [历史与概念](references/lu-zhiji-history.md) |
| 按本书辨析用神、取格、调候、特殊格 | [references/lu-zhiji-methods.md](references/lu-zhiji-methods.md) |
| 按本书进行多视角分析、讨论康熙命例 | [references/lu-zhiji-multiview.md](references/lu-zhiji-multiview.md) |
| 同八字不同人生、准确率、科学性及现代适用边界 | [references/lu-zhiji-limits.md](references/lu-zhiji-limits.md) |
| 完整四视角分析、两份补充稿及案例订正 | [references/lu-zhiji-integrated-system.md](references/lu-zhiji-integrated-system.md) |
| 调候S分值、主气/藏气统计 | [references/lu-zhiji-companion-scoring.md](references/lu-zhiji-companion-scoring.md) |
| 陆氏结构化图解报告 | [references/lu-zhiji-report-template.md](references/lu-zhiji-report-template.md) |
| 《进阶教程》：取格变通、干支岁运及人生专题 | [references/lu-zhiji-advanced-index.md](references/lu-zhiji-advanced-index.md) |

四柱等排盘字段由原脚本计算；新增补充方案的分值与数量由辅助脚本另算，不能回写或修改原盘。参考文件负责说明解释口径，不凭文字重排四柱。

调候看《穷通宝鉴》线索（脚本 `tiao_hou_hint`），格局看《子平真诠》，旺衰流通看《滴天髓》。不要开篇炫书名。

---

## 4. 完整解盘结构

一般完整解盘按 [references/interpretation.md](references/interpretation.md) 展开；完整陆氏四视角报告可用 [整合模板](references/lu-zhiji-report-template.md) 替代本段结构。原有骨架如下：

```markdown
### 1. 命盘档案
脚本 markdown 原文。口径一句。warnings 置顶。

### 2. 日主强弱与格局
令/地/势 → 偏强、中和、偏弱、或「考虑从格」。正格名称只在月令十神透干后使用。

### 3. 喜用忌神
旺衰一层 + 调候一层；打架时先保日主能用。每条喜用译成行为，不推销改命商品。

### 4. 十神与性格
用盘里实际多的十神。术语第一次出现用现代汉语解释一句。

### 5. 人生维度
事业 / 财运 / 关系（日支当关系宫，不当判决）/ 身心节奏（不诊断）。
用户只问一维可加长该维，其余各一段。

### 6. 大运流年
本命底色 → 当前大运 → 流年触发（冲合）。只详讲去年/今年/明年。

### 7. 已发生事件校验（若用户愿提供）
请用户给 2–4 件带年份的事（升学、换工作、搬迁、关系变化）。
对得上：加强该条逻辑。对不上：先查时区/子时/真太阳时/起运差，再考虑解盘有误。
不要为了迎合而改柱。

### 8. 核心总结
命局特点；最该守的风险（课题口吻）；最值得做的方向；关键年份。
每条挑战配一条转化。
```

神煞最多旁注，不当主轴。

---

## 5. 与其他技能

- 紫微：可交叉验证同一人生题，**各自排盘、不混宫星与十神**。一致则提高稳定性；不一致先查两边口径（尤其子时、时区）。
- 合婚：两人配对走 `hehun`。本技能可先把两造四柱排对交给它。
- 奇门/六爻：不在这里起局。

---

## 6. 结尾（每次完整解盘）

> 温馨提示：四柱八字属于中华传统文化中的命理系统，本解读用于自我观察、关系理解与人生规划的参考。命盘呈现的是结构与倾向，不是不可改变的命令；后天选择、环境与持续行动同样重要。重大决策仍须结合现实条件。健康、法律、财务问题请咨询相应专业人士。
