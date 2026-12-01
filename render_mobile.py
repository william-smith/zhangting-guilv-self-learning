#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 candidates_YYYY-MM-DD.md 渲染为手机友好的响应式 HTML 报告。

用法: python3 render_mobile.py 2026-12-01 [工作目录]
产出: candidates_YYYY-MM-DD.html（卡片式布局，手机单列 / PC 多列）
"""
import os
import re
import sys
import html as html_mod


def inline(text):
    """轻量行内 markdown：转义 HTML 后处理 **加粗**。"""
    s = html_mod.escape(text)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return s


def parse(md_path):
    with open(md_path, encoding="utf-8") as f:
        lines = f.read().splitlines()
    title = lines[0].lstrip("# ").strip() if lines else "开盘前涨停候选"
    quotes = [l[2:].strip() for l in lines if l.startswith("> ")]
    headers, rows = [], []
    for line in lines:
        if not line.startswith("|"):
            continue
        parts = [p.strip() for p in line.strip().strip("|").split("|")]
        # 分隔行: |------|------|
        if parts and all(p and set(p) <= set("-: ") for p in parts):
            continue
        if not headers and parts and parts[0] == "排名":
            headers = parts
            continue
        if headers and parts and parts[0].isdigit() and len(parts) == len(headers):
            rows.append(dict(zip(headers, parts)))
    weights = []
    for line in lines:
        m = re.match(r"-\s+(\w+):\s+权重\s+([\d.]+)", line.strip())
        if m:
            weights.append((m.group(1), m.group(2)))
    return title, quotes, rows, weights


def pct_color(v):
    try:
        return "up" if float(v) > 0 else ("down" if float(v) < 0 else "")
    except (ValueError, TypeError):
        return ""


def render(date_str, workdir="."):
    md_path = os.path.join(workdir, "candidates_%s.md" % date_str)
    out_path = os.path.join(workdir, "candidates_%s.html" % date_str)
    title, quotes, rows, weights = parse(md_path)

    meta_html = "".join("<p>%s</p>" % inline(q) for q in quotes)

    cards = []
    for r in rows:
        rank = r.get("排名", "")
        top_cls = " top3" if rank in ("1", "2", "3") else ""
        chg = r.get("近10日%", "0")
        cells = [
            ("量比", r.get("量比", "")),
            ("近20日涨停", r.get("近20日涨停", "")),
            ("创20日高", r.get("创20日高", "")),
            ("均线多头", r.get("均线多头", "")),
            ("近10日%", r.get("近10日%", ""), pct_color(chg)),
            ("流通市值(亿)", r.get("流通市值(亿)", "")),
            ("换手%", r.get("换手%", "")),
            ("新闻情绪", r.get("新闻情绪", "")),
            ("新闻热度", r.get("新闻热度", "")),
            ("题材", r.get("题材", "")),
            ("板块", r.get("板块", "")),
        ]
        cell_html = []
        for cell in cells:
            k, v = cell[0], cell[1]
            cls = cell[2] if len(cell) > 2 else ""
            if k == "近10日%":
                v = v + "%"
            cell_html.append(
                '<div class="cell"><span class="k">%s</span>'
                '<span class="v %s">%s</span></div>' % (html_mod.escape(k), cls, html_mod.escape(v))
            )
        signal = r.get("核心信号", "")
        cards.append(
            '<article class="card">'
            '<div class="chead">'
            '<span class="rank%s">%s</span>'
            '<span class="code">%s</span>'
            '<span class="name">%s</span>'
            '<span class="score">%s</span>'
            '</div>'
            '<div class="grid">%s</div>'
            '<div class="signals">%s</div>'
            '</article>'
            % (top_cls, html_mod.escape(rank), html_mod.escape(r.get("代码", "")),
               html_mod.escape(r.get("名称", "")), html_mod.escape(r.get("评分", "")),
               "".join(cell_html), html_mod.escape(signal))
        )

    weights_html = "".join(
        "<li>%s：%.2f</li>" % (html_mod.escape(k), float(v)) for k, v in weights
    )

    doc = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">
<title>%s</title>
<style>
:root{--bg:#f2f4f7;--card:#fff;--ink:#1a1d24;--sub:#6b7280;--line:#e8ebf0;
--accent:#d92b2b;--up:#d92b2b;--down:#0a9d52;--gold:#e8a317;--soft:#f7f8fa;}
@media (prefers-color-scheme:dark){:root{--bg:#12141a;--card:#1c1f27;--ink:#eef0f4;
--sub:#9aa2b1;--line:#2c303a;--soft:#23262f;}}
*{box-sizing:border-box;-webkit-text-size-adjust:100%%;}
body{margin:0;background:var(--bg);color:var(--ink);
font-family:-apple-system,BlinkMacSystemFont,"PingFang SC","Microsoft YaHei",sans-serif;
line-height:1.6;padding:16px 14px 48px;}
.wrap{max-width:1080px;margin:0 auto;}
h1{font-size:1.35rem;margin:0 0 4px;}
.date{color:var(--sub);font-size:.9rem;margin-bottom:14px;}
.meta{background:var(--card);border:1px solid var(--line);border-radius:14px;
padding:12px 14px;margin-bottom:16px;font-size:.86rem;color:var(--sub);}
.meta p{margin:4px 0;}
.meta strong{color:var(--ink);}
.cards{display:grid;grid-template-columns:1fr;gap:12px;}
@media(min-width:720px){.cards{grid-template-columns:repeat(2,1fr);}}
@media(min-width:1000px){.cards{grid-template-columns:repeat(3,1fr);}}
.card{background:var(--card);border:1px solid var(--line);border-radius:14px;
padding:14px;box-shadow:0 1px 3px rgba(0,0,0,.04);}
.chead{display:flex;align-items:baseline;flex-wrap:wrap;gap:8px;
padding-bottom:10px;border-bottom:1px solid var(--line);margin-bottom:10px;}
.rank{background:var(--soft);color:var(--sub);font-weight:700;font-size:.9rem;
min-width:26px;height:26px;border-radius:8px;display:inline-flex;
align-items:center;justify-content:center;}
.rank.top3{background:var(--accent);color:#fff;}
.code{font-variant-numeric:tabular-nums;font-weight:600;font-size:1rem;}
.name{font-weight:700;font-size:1.05rem;flex:1;}
.score{color:var(--accent);font-weight:800;font-size:1.2rem;
font-variant-numeric:tabular-nums;}
.score::before{content:"评分 ";font-size:.7rem;font-weight:500;color:var(--sub);}
.grid{display:grid;grid-template-columns:repeat(3,1fr);gap:8px 6px;}
@media(min-width:400px){.grid{grid-template-columns:repeat(4,1fr);}}
.cell{display:flex;flex-direction:column;min-width:0;}
.cell .k{color:var(--sub);font-size:.7rem;white-space:nowrap;}
.cell .v{font-size:.92rem;font-weight:600;font-variant-numeric:tabular-nums;
overflow-wrap:anywhere;}
.cell .v.up{color:var(--up);}
.cell .v.down{color:var(--down);}
.signals{margin-top:10px;padding-top:9px;border-top:1px dashed var(--line);
font-size:.8rem;color:var(--sub);}
.weights{background:var(--card);border:1px solid var(--line);border-radius:14px;
padding:12px 14px;margin-top:18px;font-size:.84rem;}
.weights h2{font-size:1rem;margin:0 0 8px;}
.weights ul{margin:0;padding-left:18px;columns:2;column-gap:24px;}
.weights li{margin:2px 0;break-inside:avoid;}
.foot{text-align:center;color:var(--sub);font-size:.75rem;margin-top:22px;}
</style>
</head>
<body>
<div class="wrap">
  <h1>📈 %s</h1>
  <div class="date">交易日参考 · %s</div>
  <section class="meta">%s</section>
  <section class="cards">%s</section>
  <section class="weights"><h2>因子权重</h2><ul>%s</ul></section>
  <div class="foot">量化辅助筛选，非投资建议，涨停不保证。</div>
</div>
</body>
</html>""" % (
        html_mod.escape(title), html_mod.escape(title), html_mod.escape(date_str),
        meta_html, "".join(cards), weights_html,
    )

    with open(out_path, "w", encoding="utf-8") as f:
        f.write(doc)
    print("HTML 报告: %s (%d 张卡片, %d 字节)" % (out_path, len(rows), len(doc.encode("utf-8"))))
    return out_path


if __name__ == "__main__":
    d = sys.argv[1] if len(sys.argv) > 1 else sys.argv[0]
    wd = sys.argv[2] if len(sys.argv) > 2 else "."
    render(d, wd)
