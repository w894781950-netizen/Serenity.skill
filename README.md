# Serenity Bottleneck Arbitrage · A股产业链瓶颈套利

> "当所有人都在挖金子，你要买的是铲子、铲子的钢材、钢材的矿山。"  
> — Serenity 方法论

## 这是什么

一套 AI 驱动的 A 股产业链瓶颈分析系统。核心理念：

1. **识别超级趋势** — 当前最大的产业浪潮（AI / 量子 / 太空 / 核聚变...）
2. **拆解物理供应链** — 不停留在概念层面，拆到具体的物理环节
3. **定位瓶颈层** — 第一层（共识/已定价）、第二层（正在发现）、第三层（隐蔽瓶颈）
4. **六因子交叉验证** — 可替代性 / 产能弹性 / 客户验证 / 稀释风险 / 地缘风险 / 估值
5. **可视化** — Mermaid 产业链地图，你的股票在哪个环节一目了然

## 快速开始

```bash
pip install requests akshare

# 中线分析：AI产业链第三层瓶颈
python scripts/bottleneck.py --mode mid --sector AI

# 短线精选：量能+概念热度
python scripts/scalp.py

# 名字溢价猎手：扫全市场
python scripts/name_hunter.py
```

## 使用 Codex Skill

将本仓库放到 `~/.agents/skills/serenity-bottleneck/`，然后在 Codex 中说：

> "帮我分析 AI 产业链第三层瓶颈"  
> "短线选股"  
> "找名字溢价航天股"

## 文件结构

```
serenity-bottleneck/
├── SKILL.md              # Codex Skill 定义（触发条件+规范）
├── README.md
└── scripts/
    ├── bottleneck.py     # 通用分析引擎（参数化，不限AI）
    ├── data_fetch.py     # 腾讯行情API工具模块
    ├── scalp.py          # 短线精选（27支候选，实战验证）
    └── name_hunter.py    # 全市场名字溢价扫描器
```

## 数据源

| 接口 | 状态 | 用途 |
|------|:--:|------|
| 腾讯行情 `web.sqt.gtimg.cn` | ✅ | 主力：实时行情批量拉取 |
| akshare `stock_info_a_code_name` | ✅ | 股票代码/名称缓存 |
| 东方财富 `push2.eastmoney.com` | ⚠️ | 沙箱环境被封，直连可用 |

## 六因子框架

| 因子 | 含义 | 中线权重 | 短线权重 |
|------|------|:--:|:--:|
| 可替代性 | 客户换掉它的难度 | ⭐⭐⭐ | ⭐⭐ |
| 产能弹性 | 扩产速度和储备 | ⭐⭐ | ⭐ |
| 客户验证 | 进入核心供应链 | ⭐⭐ | ⭐ |
| 稀释风险 | 定增/减持概率 | ⭐⭐ | ⭐ |
| 地缘风险 | 制裁影响 | ⭐⭐ | ⭐ |
| 估值合理 | PE水位 | ⭐⭐⭐ | ⭐ |

## 风险警告

本工具仅供研究参考，不构成投资建议。A股有风险，投资需谨慎。

## License

MIT
