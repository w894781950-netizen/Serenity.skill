# -*- coding: utf-8 -*-
"""腾讯行情API工具模块 · 支持批量拉取和单股查询"""
import requests, re

def fetch_batch(codes, timeout=15):
    """批量拉取A股实时行情
    
    Args:
        codes: list of stock codes, e.g. ["002156", "600584"]
        timeout: request timeout in seconds
    
    Returns:
        dict: {code: {name, price, pct_chg, turnover, pe, mv_total, mv_float, amplitude, high, low}}
    """
    symbols = []
    for code in codes:
        prefix = "sh" if code.startswith("6") else "sz"
        symbols.append(f"{prefix}{code}")
    
    # Split into batches of 50 to avoid URL too long
    all_results = {}
    batch_size = 50
    for i in range(0, len(symbols), batch_size):
        batch = symbols[i:i+batch_size]
        url = "https://web.sqt.gtimg.cn/q=" + ",".join(batch)
        r = requests.get(url, headers={"User-Agent": "Mozilla/5.0"}, timeout=timeout)
        r.encoding = "gbk"
        
        for line in r.text.strip().split("\n"):
            match = re.match(r'v_(\w+)="(.+)"', line.strip())
            if not match: continue
            parts = match.group(2).split("~")
            if len(parts) < 46: continue
            
            try:
                code = parts[2]
                all_results[code] = {
                    "name": parts[1],
                    "price": float(parts[3]),
                    "prev_close": float(parts[4]),
                    "open": float(parts[5]),
                    "volume": float(parts[6]),
                    "pct_chg": float(parts[32]),
                    "high": float(parts[33]),
                    "low": float(parts[34]),
                    "turnover": float(parts[38]),
                    "pe": float(parts[39]),
                    "amplitude": float(parts[43]),
                    "mv_float": float(parts[44]) * 1e8,
                    "mv_total": float(parts[45]) * 1e8,
                    "pb": float(parts[46]) if parts[46] else 0,
                }
            except (ValueError, IndexError):
                continue
    
    return all_results

def fetch_one(code):
    """拉取单支股票行情"""
    results = fetch_batch([code])
    return results.get(code)

def fetch_all():
    """获取所有A股代码和名称（需要akshare）"""
    try:
        import akshare as ak
        df = ak.stock_info_a_code_name()
        return list(zip(df["code"], df["name"]))
    except:
        return []
