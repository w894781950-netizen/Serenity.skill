# -*- coding: utf-8 -*-
"""Serenity 短线精选 V3 · 腾讯行情API · 全网通"""
import sys, io, time, json, re
if sys.platform == "win32":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding='utf-8')

from datetime import datetime
import requests

# ═══════════ CONFIG ═══════════
CANDIDATES = [
    ("通富微电","002156",2,"先进封装","AMD CoWoS封测"),
    ("长电科技","600584",2,"先进封装","Chiplet封测龙头"),
    ("沪电股份","002463",2,"高多层PCB","NV AI服务器PCB"),
    ("深南电路","002916",2,"PCB+ABF","ABF载板+高层PCB"),
    ("兴森科技","002436",2,"ABF载板","国产ABF先行者"),
    ("英维克","002837",2,"液冷散热","NV液冷供应链"),
    ("高澜股份","300499",2,"液冷散热","华为液冷"),
    ("麦格米特","002851",2,"服务器电源","AI电源突破"),
    ("欧陆通","300870",2,"服务器电源","服务器电源"),
    ("胜宏科技","300476",2,"高多层PCB","AI-PCB弹性标的"),
    ("晶方科技","603005",2,"先进封装","CIS封装"),
    ("申菱环境","301018",2,"液冷散热","液冷精密空调"),
    ("铜冠铜箔","301217",3,"HVLP铜箔","PCB上游咽喉"),
    ("诺德股份","600110",3,"铜箔","锂电转HVLP"),
    ("菲利华","300395",3,"半导体石英","石英耗材"),
    ("石英股份","603688",3,"高纯石英砂","石英砂国产替代"),
    ("华特气体","688268",3,"电子特气","特气龙头"),
    ("金宏气体","688106",3,"电子特气","大宗气体+特气"),
    ("圣泉集团","605589",3,"封装树脂","PPO替代BT树脂"),
    ("东材科技","601208",3,"电子材料","光学膜+树脂"),
    ("新莱应材","300260",3,"管阀件","洁净管阀件"),
    ("江丰电子","300666",3,"靶材","溅射靶材"),
    ("太极实业","600667",3,"洁净室","Fab建设"),
    ("亚翔集成","603929",3,"洁净室","洁净室工程"),
    ("铂科新材","300811",2,"芯片电感","AI芯片电感"),
    ("景旺电子","603228",2,"软硬板","AI终端PCB"),
    ("联瑞新材","688300",3,"硅微粉","封装填料"),
]

BOTTLENECK = {
    "华特气体":5,"菲利华":5,"圣泉集团":5,"铜冠铜箔":5,"兴森科技":5,
    "通富微电":4,"长电科技":4,"深南电路":4,"新莱应材":4,"石英股份":4,
    "沪电股份":3,"英维克":3,"江丰电子":3,"金宏气体":3,"东材科技":3,
    "麦格米特":3,"胜宏科技":3,"晶方科技":3,"景旺电子":3,"联瑞新材":3,"铂科新材":3,
    "高澜股份":2,"欧陆通":2,"诺德股份":2,"太极实业":2,"亚翔集成":2,"申菱环境":2,
}

# ═══════════ DATA FETCH (Tencent API) ═══════════
def fetch_all_tencent(candidates):
    """Fetch all candidates in a single batch request via Tencent API"""
    # Build symbol list
    symbols = []
    code_map = {}
    for name, code, layer, sector, note in candidates:
        prefix = "sh" if code.startswith("6") else "sz"
        sym = f"{prefix}{code}"
        symbols.append(sym)
        code_map[sym] = (name, code, layer, sector, note)
    
    url = "https://web.sqt.gtimg.cn/q=" + ",".join(symbols)
    
    try:
        r = requests.get(url, headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
        }, timeout=15)
        r.encoding = "gbk"
        text = r.text
    except Exception as e:
        print(f"请求失败: {e}")
        return []
    
    results = []
    # Parse each line: v_sz002156="51~通富微电~002156~69.30~..."
    for line in text.strip().split("\n"):
        if not line.strip() or '="' not in line:
            continue
        
        # Extract symbol
        match = re.match(r'v_(\w+)="(.+)"', line.strip())
        if not match:
            continue
        
        sym = match.group(1)
        data_str = match.group(2)
        parts = data_str.split("~")
        
        if sym not in code_map or len(parts) < 40:
            continue
        
        name, code, layer, sector, note = code_map[sym]
        
        try:
            price = float(parts[3]) if parts[3] else 0
            if price <= 0:
                continue
            
            prev_close = float(parts[4]) if parts[4] else 0
            pct_chg = float(parts[32]) if parts[32] else 0
            high = float(parts[33]) if parts[33] else 0
            low = float(parts[34]) if parts[34] else 0
            open_p = float(parts[5]) if parts[5] else 0
            volume = float(parts[6]) if parts[6] else 0
            turnover = float(parts[38]) if parts[38] else 0
            pe = float(parts[39]) if parts[39] else 0
            amplitude = float(parts[43]) if parts[43] else 0
            
            # Market cap (in 亿, need to convert to 元)
            mv_float = float(parts[44]) * 1e8 if parts[44] else 0
            mv_total = float(parts[45]) * 1e8 if parts[45] else 0
            
            results.append({
                "name": name, "code": code, "layer": layer,
                "sector": sector, "note": note,
                "price": price, "prev_close": prev_close,
                "pct_chg": pct_chg, "high": high, "low": low,
                "open": open_p, "volume": volume,
                "turnover": turnover, "pe": pe,
                "amplitude": amplitude,
                "mv_float": mv_float, "mv_total": mv_total,
            })
        except (ValueError, IndexError):
            continue
    
    return results

# ═══════════ SCORING ═══════════
def score_all(stock_data):
    results = []
    for d in stock_data:
        f1 = BOTTLENECK.get(d["name"], 3)
        
        # F2: Volume anomaly (approximate vol_ratio from turnover)
        turnover = d["turnover"]
        if turnover > 15: f2 = 5
        elif turnover > 10: f2 = 4
        elif turnover > 5: f2 = 3
        elif turnover > 3: f2 = 2
        else: f2 = 1
        
        # F3: Concept elasticity (small cap)
        mv = d["mv_total"]
        if mv < 5e9: f3 = 5
        elif mv < 1e10: f3 = 4
        elif mv < 3e10: f3 = 3
        elif mv < 1e11: f3 = 2
        else: f3 = 1
        
        # F4: Short-term momentum
        pct = d["pct_chg"]
        if pct > 7: f4 = 5
        elif pct > 3: f4 = 4
        elif pct > 0: f4 = 3
        elif pct > -3: f4 = 2
        else: f4 = 1
        
        # F5: Hot money suitability
        mvf = d["mv_float"]
        if mvf < 5e9: f5 = 5
        elif mvf < 2e10: f5 = 4
        elif mvf < 5e10: f5 = 3
        elif mvf < 1e11: f5 = 2
        else: f5 = 1
        
        # F6: Valuation safety
        pe = d["pe"]
        if pe <= 0: f6 = 1
        elif pe < 25: f6 = 5
        elif pe < 40: f6 = 4
        elif pe < 60: f6 = 3
        elif pe < 100: f6 = 2
        else: f6 = 1
        
        total = f1 + f2*1.5 + f3 + f4*1.5 + f5 + f6
        
        results.append({
            **d,
            "f1":f1,"f2":f2,"f3":f3,"f4":f4,"f5":f5,"f6":f6,
            "total": total,
        })
    
    results.sort(key=lambda x: x["total"], reverse=True)
    return results

# ═══════════ MAIN ═══════════
def main():
    print("=" * 90, flush=True)
    print("  Serenity 短线精选 · 腾讯行情 · AI产业链瓶颈套利", flush=True)
    print(f"  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", flush=True)
    print("=" * 90, flush=True)
    
    print(f"\n[1] 拉取 {len(CANDIDATES)} 支持仓行情...", flush=True)
    stock_data = fetch_all_tencent(CANDIDATES)
    print(f"  成功: {len(stock_data)}/{len(CANDIDATES)}", flush=True)
    
    if not stock_data:
        print("  ❌ 无数据！", flush=True)
        return
    
    print("\n[2] 六因子交叉验证...", flush=True)
    results = score_all(stock_data)
    
    # Full ranking
    factors = ["瓶颈壁垒","量能异动","概念弹性","短期趋势","游资适配","估值安全"]
    
    print(f"\n{'排':<3} {'股票':<8} {'代码':<8} L {'总分':<6} {'涨跌':<8} {'换手':<6} {'PE':<6} {'流值':<10} {'环节'}")
    print("-" * 95)
    for i, r in enumerate(results):
        mark = "⭐" if i < 6 else "  "
        print(f"{mark}{i+1:<2} {r['name']:<8} {r['code']:<8} {r['layer']} {r['total']:<5.1f} "
              f"{r['pct_chg']:+.2f}%{'':<2} {r['turnover']:<5.1f}% {r['pe']:<6.0f} "
              f"{r['mv_float']/1e8:<10.0f} {r['sector']}", flush=True)
    
    # Top 6 detail
    print("\n" + "=" * 90, flush=True)
    print("  ⭐ 短线精选六支", flush=True)
    print("=" * 90, flush=True)
    
    for i, r in enumerate(results[:6]):
        scores = [r[f"f{j}"] for j in range(1,7)]
        color = "🟢" if r['pct_chg'] > 0 else "🔴"
        print(f"""
  #{i+1} {r['name']}({r['code']}) L{r['layer']} {r['sector']} | {r['total']:.1f}分
     {r['note']}
     {color} {r['price']:.2f}  {r['pct_chg']:+.2f}%  换手:{r['turnover']:.1f}%  振幅:{r['amplitude']:.1f}%  PE:{r['pe']:.0f}  流值:{r['mv_float']/1e8:.0f}亿""", flush=True)
        for j, (fn, sc) in enumerate(zip(factors, scores)):
            print(f"     {fn}: {'▓'*sc}{'░'*(5-sc)} {sc}/5", flush=True)
    
    # Summary
    top6 = results[:6]
    l2_count = sum(1 for r in top6 if r['layer'] == 2)
    l3_count = sum(1 for r in top6 if r['layer'] == 3)
    
    print(f"""
  ╔══════════════════════════════════════════════════════════╗
  ║  组合: {l2_count}×L2 + {l3_count}×L3  等权16%/票
  ║  止损:-5%硬止损  止盈:+10%减半/+15%清仓  周期:3-5天
  ║  风控:大盘跌>1.5%不买  成交<7000亿减半  换手>25%不追
  ╚══════════════════════════════════════════════════════════╝

  {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}  数据:腾讯行情  仅供研究参考
""", flush=True)

if __name__ == "__main__":
    main()
