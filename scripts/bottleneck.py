# -*- coding: utf-8 -*-
"""
Serenity 产业链瓶颈套利 · 通用分析引擎

用法:
    python bottleneck.py --mode mid|short|hunt [--sector AI|航天|...]

输入: 候选股列表（由AI根据当前趋势生成）
输出: 排名表 + 六因子详情 + Mermaid产业链图
"""

import sys, io, json, requests, re, time, argparse
from datetime import datetime

if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

# ═══════════════════════════════════════
# DATA LAYER
# ═══════════════════════════════════════

def fetch_batch(codes):
    """Fetch real-time data for a list of stock codes via Tencent API"""
    symbols = []
    for code in codes:
        prefix = "sh" if code.startswith("6") else "sz"
        symbols.append(f"{prefix}{code}")
    
    url = "https://web.sqt.gtimg.cn/q=" + ",".join(symbols)
    r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=15)
    r.encoding = "gbk"
    
    results = {}
    for line in r.text.strip().split("\n"):
        match = re.match(r'v_(\w+)="(.+)"', line.strip())
        if not match: continue
        sym = match.group(1)
        parts = match.group(2).split("~")
        if len(parts) < 46: continue
        
        try:
            results[parts[2]] = {
                "name": parts[1],
                "price": float(parts[3]),
                "prev_close": float(parts[4]),
                "pct_chg": float(parts[32]),
                "high": float(parts[33]),
                "low": float(parts[34]),
                "turnover": float(parts[38]),
                "pe": float(parts[39]),
                "amplitude": float(parts[43]),
                "mv_float": float(parts[44]) * 1e8,
                "mv_total": float(parts[45]) * 1e8,
            }
        except (ValueError, IndexError):
            continue
    return results


# ═══════════════════════════════════════
# SCORING ENGINE
# ═══════════════════════════════════════

def score_mid(stock, bottleneck_score):
    """中线六因子：瓶颈壁垒为主"""
    f1 = bottleneck_score  # 由AI根据产业链分析预设
    
    f2 = 3  # 产能弹性（默认中性，可后续接入季报数据）
    
    f3 = 3  # 客户验证（默认中性）
    
    mv = stock.get("mv_total", 0)
    f4 = 5 if mv > 1e11 else (4 if mv > 5e10 else (3 if mv > 2e10 else 2))
    
    f5 = 3  # 地缘风险（默认中性）
    
    pe = stock.get("pe", 0)
    f6 = 5 if 0 < pe < 25 else (4 if pe < 40 else (3 if pe < 60 else (2 if pe < 100 else 1)))
    
    return {
        "f1": f1, "f2": f2, "f3": f3, "f4": f4, "f5": f5, "f6": f6,
        "total": f1*1.5 + f2 + f3 + f4 + f5 + f6*1.5,
    }

def score_short(stock, bottleneck_score):
    """短线六因子：量能+趋势为主"""
    f1 = bottleneck_score
    
    turnover = stock.get("turnover", 0)
    f2 = 5 if turnover > 15 else (4 if turnover > 10 else (3 if turnover > 5 else (2 if turnover > 2 else 1)))
    
    mv = stock.get("mv_total", 0)
    f3 = 5 if mv < 5e9 else (4 if mv < 1e10 else (3 if mv < 3e10 else (2 if mv < 1e11 else 1)))
    
    pct = stock.get("pct_chg", 0)
    f4 = 5 if pct > 7 else (4 if pct > 3 else (3 if pct > 0 else (2 if pct > -3 else 1)))
    
    mvf = stock.get("mv_float", 0)
    f5 = 5 if mvf < 5e9 else (4 if mvf < 2e10 else (3 if mvf < 5e10 else (2 if mvf < 1e11 else 1)))
    
    pe = stock.get("pe", 0)
    f6 = 5 if 0 < pe < 25 else (4 if pe < 40 else (3 if pe < 60 else (2 if pe < 100 else 1)))
    
    return {
        "f1": f1, "f2": f2, "f3": f3, "f4": f4, "f5": f5, "f6": f6,
        "total": f1 + f2*1.5 + f3 + f4*1.5 + f5 + f6,
    }

# ═══════════════════════════════════════
# MERMAID GENERATOR
# ═══════════════════════════════════════

def generate_mermaid(trend_name, layers):
    """
    layers = {
        "L1_共识": [("环节名", [("股票名","代码")])],
        "L2_发现中": [...],
        "L3_隐蔽瓶颈": [...],
    }
    """
    lines = ["graph TD"]
    lines.append(f'    TREND["🔮 超级趋势: {trend_name}"]')
    lines.append("    TREND --> L1")
    lines.append("    TREND --> L2")
    lines.append("    TREND --> L3")
    
    for label, nodes in layers.items():
        layer_id = label.replace(" ", "_")
        lines.append(f'    {layer_id}["📊 {label}"]')
        
        for i, (node_name, stocks) in enumerate(nodes):
            node_id = f'{layer_id}_{i}'
            stock_str = "<br/>".join([f"{n}({c})" for n, c in stocks[:3]])
            lines.append(f'    {layer_id} --> {node_id}["{node_name}<br/>{stock_str}"]')
    
    return "\n".join(lines)


# ═══════════════════════════════════════
# MAIN
# ═══════════════════════════════════════

def main():
    parser = argparse.ArgumentParser(description="Serenity产业链瓶颈分析")
    parser.add_argument("--mode", choices=["mid", "short", "hunt"], default="short")
    parser.add_argument("--sector", default="AI")
    args = parser.parse_args()
    
    print(f"  Serenity · {args.sector}产业链瓶颈 · {'中线' if args.mode=='mid' else '短线'}模式")
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M')}")
    
    # This is a template - actual candidates come from AI analysis
    print("\n  ⚡ 此脚本为通用引擎。请由AI提供候选股列表和瓶颈分数后调用。")
    print("  AI应提供JSON格式: {candidates: [{name, code, layer, sector, note, bottleneck_score}]}")

if __name__ == "__main__":
    main()
