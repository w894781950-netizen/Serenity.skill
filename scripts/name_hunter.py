# -*- coding: utf-8 -*-
import sys, io, requests, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from datetime import datetime

# Hand-picked name premium candidates
CANDIDATES = [
    # 🚀 航天/太空系
    ("航天发展","000547","航天"),
    ("航天科技","000901","航天"),
    ("航天彩虹","002389","航天+无人机"),
    ("航天智装","300455","航天"),
    ("航天晨光","600501","航天"),
    ("航天长峰","600855","航天"),
    ("航天环宇","688523","航天"),
    ("航天南湖","688552","航天"),
    ("中天火箭","003009","火箭"),
    ("中国卫星","600118","卫星"),
    # ⭐ 泰坦兄弟
    ("泰坦科技","688133","泰坦"),
    # 🌌 银河系
    ("银河电子","002519","银河"),
    ("银河微电","688689","银河"),
    # ⚔️ 军工/防务
    ("长城军工","601606","军工"),
    ("雷科防务","002413","防务"),
    ("天和防务","300397","防务"),
    ("三角防务","300775","防务"),
    # 🔬 前沿科技名
    ("国盾量子","688027","量子"),
    ("西部超导","688122","超导"),
    ("中无人机","688297","无人机"),
    ("机器人","300024","机器人"),
    # 🏭 弹性小盘名
    ("德恩精工","300780","精工"),
    ("博众精工","688097","精工"),
    ("海天精工","601882","精工"),
]

# Fetch all in one batch
symbols = []
for name, code, theme in CANDIDATES:
    prefix = "sh" if code.startswith("6") else "sz"
    symbols.append(f"{prefix}{code}")

url = "https://web.sqt.gtimg.cn/q=" + ",".join(symbols)
r = requests.get(url, headers={"User-Agent":"Mozilla/5.0"}, timeout=15)
r.encoding = "gbk"

results = []
for line in r.text.strip().split("\n"):
    match = re.match(r'v_(\w+)="(.+)"', line.strip())
    if not match:
        continue
    sym = match.group(1)
    parts = match.group(2).split("~")
    if len(parts) < 46:
        continue
    
    # Find matching candidate
    name_cn = parts[1]
    code_cn = parts[2]
    theme = "?"
    for n, c, t in CANDIDATES:
        if c == code_cn:
            theme = t
            break
    
    try:
        price = float(parts[3])
        pct = float(parts[32])
        turnover = float(parts[38])
        pe = float(parts[39])
        mv = float(parts[45])
        amp = float(parts[43])
        
        # Score
        s_mv = 5 if mv < 5 else (4 if mv < 10 else (3 if mv < 50 else (2 if mv < 200 else 1)))
        s_pe = 5 if pe > 200 or pe < 0 else (4 if pe > 100 else (3 if pe > 50 else (2 if pe > 25 else 1)))
        s_pct = 5 if pct > 7 else (4 if pct > 3 else (3 if pct > 0 else (2 if pct > -3 else 1)))
        s_turnover = 5 if turnover > 15 else (4 if turnover > 10 else (3 if turnover > 5 else (2 if turnover > 2 else 1)))
        
        # Theme heat
        if theme in ("航天","火箭","卫星"): s_theme = 5
        elif theme in ("泰坦","银河","无人机","量子"): s_theme = 4
        elif theme in ("军工","防务","超导"): s_theme = 3
        else: s_theme = 2
        
        total = s_theme*2 + s_mv*1.5 + s_pe + s_pct + s_turnover
        
        results.append({
            "name": name_cn, "code": code_cn, "theme": theme,
            "price": price, "pct": pct, "pe": pe, "mv": mv,
            "turnover": turnover, "amp": amp,
            "total": total, "s_mv": s_mv, "s_theme": s_theme,
            "s_pe": s_pe, "s_pct": s_pct, "s_turnover": s_turnover,
        })
    except:
        continue

results.sort(key=lambda x: x["total"], reverse=True)

print("=" * 90)
print("  🎯 A股 名字溢价狩猎地图")
print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M')}")
print("=" * 90)

print(f"\n{'排':<3} {'股票':<8} {'代码':<8} {'主题':<10} {'总分':<5} {'现价':<8} {'涨跌':<8} {'市值亿':<8} {'PE':<8} {'换手%':<7}")
print("-" * 85)

for i, r in enumerate(results):
    mark = "⭐" if i < 8 else "  "
    pe_s = f"{r['pe']:.0f}" if r['pe'] and r['pe'] > 0 else "亏损"
    chg = "🔥" if r['pct'] > 9 else ("⚡" if r['pct'] > 5 else ("🟢" if r['pct'] > 0 else "🔴"))
    print(f"{mark}{i+1:<2} {r['name']:<8} {r['code']:<8} {r['theme']:<10} {r['total']:<5.1f} "
          f"{r['price']:<8.2f} {chg}{r['pct']:+.1f}% {'':<2} {r['mv']:<8.0f} {pe_s:<8} {r['turnover']:<6.1f}%")

# Highlight the "next 泰坦" type
print("\n" + "=" * 90)
print("  🔥 最像泰坦股份的下一批目标（航天名+小市值+高PE/亏损）")
print("=" * 90)

titan_like = [r for r in results if r["theme"] in ("航天","火箭","泰坦","银河") and r["mv"] < 200]
titan_like.sort(key=lambda x: x["total"], reverse=True)

for r in titan_like[:6]:
    print(f"""
  ⭐ {r['name']}({r['code']})  主题:{r['theme']}  市值:{r['mv']:.0f}亿  PE:{r['pe']:.0f if r['pe'] > 0 else '亏损'}
     现价:{r['price']:.2f}  {'🟢' if r['pct']>0 else '🔴'}{r['pct']:+.1f}%  换手:{r['turnover']:.1f}%  振幅:{r['amp']:.1f}%
     市值:{'▓'*r['s_mv']}{'░'*(5-r['s_mv'])} 主题热度:{'▓'*r['s_theme']}{'░'*(5-r['s_theme'])} PE离谱度:{'▓'*r['s_pe']}{'░'*(5-r['s_pe'])}""")

print(f"""
  ⚠️ 高风险投机列表，非投资建议
  {datetime.now().strftime('%Y-%m-%d %H:%M')}
""")
