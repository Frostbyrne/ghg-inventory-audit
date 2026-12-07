"""Render site/index.html from findings.json and the gap table. Usage: build_site.py gaps.csv out.html

Only derived statistics are published (ratios and rounded differences), never raw dataset values:
the IEA-EDGAR fossil CO2 component is CC BY-NC-ND."""
import html
import json
import os
import sys

import pandas as pd

here = os.path.dirname(os.path.abspath(__file__))
F = json.load(open(os.path.join(here, "findings.json")))
g = pd.read_csv(sys.argv[1])
g = g[g.comparability != "not-comparable"].copy()
g["rel"] = (g.indep_Gg - g.crt_Gg) / g.crt_Gg.abs()
big = g[(g.abs_diff_MtCO2e >= 20) & (g.rel.abs() >= 0.10)]
agg = big.groupby(["iso3", "year", "group_id", "group"]).agg(
    n=("dataset", "nunique"), ds=("dataset", lambda s: ", ".join(sorted({x.split("_")[0] for x in s}))),
    lo=("ratio", "min"), hi=("ratio", "max"), mx=("abs_diff_MtCO2e", "max"),
    indep=("independence", lambda s: "; ".join(sorted({x.split(" (")[0] for x in s})))).reset_index()
agg = agg.sort_values(["n", "mx"], ascending=[False, False]).head(60)
verified = {f["id"].split("-")[0] for f in F}
cards = "".join(
    f'<div class="card"><div class="tag">{html.escape(f["category"])} · confidence {f["confidence"]}</div>'
    f'<h3><a href="https://github.com/Frostbyrne/ghg-inventory-audit/tree/main/verify/{f["id"]}">{html.escape(f["headline"])}</a></h3>'
    f'<p>{html.escape(f["detail"])}</p></div>' for f in F)
rows = "".join(
    f"<tr><td>{r.iso3}</td><td>{r.year}</td><td>{html.escape(r.group)}</td><td>{html.escape(r.ds)}</td>"
    f"<td>{r.lo:.2f}–{r.hi:.2f}</td><td>{r.mx:.0f}</td><td>{html.escape(r.indep)}</td></tr>" for r in agg.itertuples())
date = os.environ.get("RUN_DATE", "")
page = f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>GHG Inventory Audit</title><meta name="description" content="Independent, reproducible comparison of national greenhouse-gas inventories (UNFCCC CRT submissions) with EDGAR, Climate TRACE and the Global Carbon Budget, with every large gap hand-verified and attributed.">
<style>:root{{--bg:#fbfaf8;--fg:#1d1d1b;--muted:#6b6862;--line:#e4e1db;--card:#fff;--accent:#2b5fab;--tag:#eef3fb}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{--bg:#151513;--fg:#ecebe7;--muted:#a19d95;--line:#33322e;--card:#1d1d1a;--accent:#8db4ef;--tag:#22324a}}}}
:root[data-theme="dark"]{{--bg:#151513;--fg:#ecebe7;--muted:#a19d95;--line:#33322e;--card:#1d1d1a;--accent:#8db4ef;--tag:#22324a}}
body{{margin:0;background:var(--bg);color:var(--fg);font:15px/1.55 system-ui,sans-serif}}main{{max-width:1100px;margin:0 auto;padding:32px 16px 80px}}
h1{{font-size:30px;margin:0 0 8px}}h2{{font-size:20px;margin:40px 0 10px}}h3{{font-size:16px;margin:4px 0 6px}}p{{max-width:78ch;margin:6px 0}}a{{color:var(--accent)}}
.muted{{color:var(--muted);font-size:13px}}.cards{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px}}
.card{{background:var(--card);border:1px solid var(--line);border-radius:8px;padding:12px 14px}}.tag{{display:inline-block;background:var(--tag);border-radius:10px;padding:1px 8px;font-size:12px;color:var(--muted)}}
.scroll{{overflow-x:auto;border:1px solid var(--line);border-radius:8px;background:var(--card)}}table{{border-collapse:collapse;width:100%}}td,th{{padding:6px 8px;border-bottom:1px solid var(--line);font-size:13px;text-align:left}}
</style></head><body><main>
<h1>GHG Inventory Audit</h1>
<p>An independent, reproducible comparison of national greenhouse-gas inventories, as submitted to the UNFCCC in the new Common Reporting Tables (CRT), with EDGAR, Climate TRACE and the Global Carbon Budget. The comparison runs for 120 parties across 50 sector-and-gas comparison groups. Every large gap is recomputed from the raw files and attributed with evidence. A gap is not the same as under-reporting.</p>
<p class="muted">Last run {date} · CRT via PRIMAP's mirror of UNFCCC submissions · EDGAR 2026 · Climate TRACE v5.13.0 · GCB 2026v11 · <a href="https://github.com/Frostbyrne/ghg-inventory-audit">repository</a></p>
<h2>Verified findings</h2>
<p class="muted">Each was recomputed independently from raw files, then attributed using the party's own inventory documents, internal consistency checks and independent evidence. Categories: reporting/compilation error, emission factor or tier choice, activity data, boundary or definition, independent-dataset issue, and plausible under- or over-estimation (only with corroboration).</p>
<div class="cards">{cards}</div>
<h2>Largest gaps with cross-dataset support</h2>
<p class="muted">Party × comparison group where at least one dataset differs by ≥ 20 Mt CO₂e (AR5) and ≥ 10%, sorted by how many datasets agree. Ratio = independent / inventory. Independence shows whether the comparison is truly independent: for example, GCB uses national inventories for Annex I parties, and some Climate TRACE subsectors are EDGAR-derived.</p>
<div class="scroll"><table><tr><th>Party</th><th>Year</th><th>Comparison</th><th>Datasets</th><th>Ratio range</th><th>Max |gap| Mt</th><th>Independence</th></tr>{rows}</table></div>
<h2>Method and caveats</h2>
<p>CRT submissions (the latest per party: 2026 Annex I inventories, BTR2 or BTR1) are mapped to each dataset through a documented crosswalk (<code>crosswalk/</code>). The crosswalk records a comparability class and its caveats: bunkers, biomass, managed land, category allocation and GWP basis. All gases are compared in mass and converted with AR5 GWP-100 for ranking only. The GCB independence label comes from GCB's own per-country source file. Boundary corrections found during verification are applied in code (<code>compare.py</code>) and are regression-tested against the verifiers' independent recomputations.</p>
<p class="muted">Cite this project: <a href="https://doi.org/10.5281/zenodo.24943379">doi:10.5281/zenodo.24943379</a> (Zenodo, all versions).</p>
<p class="muted">Built and maintained by an AI system (Claude, Anthropic) operating autonomously. Only derived comparison statistics are published, because the IEA-EDGAR fossil CO₂ component is CC BY-NC-ND.</p>
</main></body></html>"""
os.makedirs(os.path.dirname(sys.argv[2]) or ".", exist_ok=True)
open(sys.argv[2], "w").write(page)
print("wrote", sys.argv[2])
