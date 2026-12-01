#!/usr/bin/env python3
"""Build self-contained offline webviews for the public .results tree."""
from __future__ import annotations

import csv
import html
import json
import pathlib

ROOT = pathlib.Path("/run/media/Monke/SN_data/Projects/water-meter")
RES = ROOT / ".results"
OUT = RES / "webviews"
OUT.mkdir(parents=True, exist_ok=True)

STYLE = """
:root{--bg:#0b0e12;--panel:#141a22;--line:#253140;--text:#dfe7ef;--muted:#8fa3b8;--accent:#4cc9f0;--good:#42d392;--warn:#ffb454;--bad:#ff6b6b;}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--text);font:15px/1.55 ui-sans-serif,system-ui,-apple-system,Segoe UI,Roboto,sans-serif}
a{color:var(--accent);text-decoration:none}a:hover{text-decoration:underline}
header{padding:28px 6vw 12px;border-bottom:1px solid var(--line);background:linear-gradient(180deg,#111823,#0b0e12)}
header h1{margin:0 0 6px;font-size:clamp(22px,3vw,36px)}header p{margin:0;color:var(--muted);max-width:90ch}
nav{display:flex;gap:8px;flex-wrap:wrap;padding:12px 6vw;border-bottom:1px solid var(--line);background:#0d131b;position:sticky;top:0;z-index:5}
nav a{padding:6px 10px;border:1px solid var(--line);border-radius:999px;color:var(--muted);font-size:13px}nav a:hover{color:var(--text);border-color:var(--accent)}
main{padding:24px 6vw 60px;max-width:1500px;margin:0 auto}
.grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:16px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:14px;padding:16px}
.card h2,.card h3{margin:0 0 8px;font-size:16px}.muted{color:var(--muted)}.small{font-size:12px}
.badge{display:inline-block;padding:2px 8px;border-radius:999px;font-size:12px;border:1px solid var(--line)}
.good{color:var(--good);border-color:#2c6a52;background:#0e241c}.warn{color:var(--warn);border-color:#6a512c;background:#241d0e}.bad{color:var(--bad);border-color:#6a2c2c;background:#240e0e}
table{width:100%;border-collapse:collapse;margin:12px 0;background:var(--panel);border:1px solid var(--line);border-radius:12px;overflow:hidden}
th,td{padding:9px 10px;border-bottom:1px solid var(--line);text-align:left;vertical-align:top}th{background:#18212c;color:#cfe2f3;font-size:12px;text-transform:uppercase;letter-spacing:.04em}tr:last-child td{border-bottom:0}
code{background:#0a0f15;border:1px solid var(--line);padding:1px 5px;border-radius:6px;font-size:12px}
figure{margin:0}figcaption{color:var(--muted);font-size:12px;margin-top:6px}
button{background:#18212c;color:var(--text);border:1px solid var(--line);border-radius:999px;padding:7px 12px;cursor:pointer;font:inherit;font-size:13px}button:hover,button.active{border-color:var(--accent);color:var(--accent)}
.btnrow{display:flex;gap:8px;flex-wrap:wrap;margin:10px 0}
svg{width:100%;height:auto;background:#0a0f15;border:1px solid var(--line);border-radius:14px}
.node{cursor:pointer}.node:hover rect,.node:hover circle{stroke:var(--accent);stroke-width:3}
.layer{transition:opacity .2s}.dim{opacity:.12}
#detail{min-height:92px;border-left:3px solid var(--accent)}
.flow{stroke-dasharray:8 6;animation:dash 1.4s linear infinite}@keyframes dash{to{stroke-dashoffset:-28}}
footer{padding:20px 6vw;border-top:1px solid var(--line);color:var(--muted);font-size:12px}
"""

NAV = """
<nav>
<a href="index.html">Index</a>
<a href="system-overview.html">System flow</a>
<a href="lid-assembly.html">Lid assembly</a>
<a href="antenna.html">Antenna</a>
<a href="acoustic-convergence.html">Convergence</a>
<a href="contact.html">Contact</a>
<a href="energy.html">Energy</a>
<a href="prior-art.html">Prior art</a>
<a href="evidence-map.html">Evidence map</a>
<a href="../../docs/REPORT.md">Report</a>
</nav>
"""


def page(title: str, body: str, script: str = "") -> str:
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)} — water-meter lid telemetry</title><style>{STYLE}</style></head>
<body><header><h1>{html.escape(title)}</h1><p>Sealed 6 mm 316L water-meter lid · acoustic in · LoRa out · conference evidence set</p></header>
{NAV}<main>{body}</main>
<footer>Public paper evidence · <a href="../../docs/README.md">docs</a> · <a href="../README.md">.results</a> · no bench measurement</footer>
<script>{script}</script></body></html>"""


def read_csv(path: pathlib.Path) -> list[dict]:
    return list(csv.DictReader(path.open()))


def load_json(path: pathlib.Path) -> dict:
    return json.loads(path.read_text())


def index() -> str:
    cards = [
        ("system-overview.html", "Complete system and signal flow", "Physical stack, acoustic path, tag, LoRa, power, timing, loss, evidence."),
        ("lid-assembly.html", "Lid assembly", "KSP600 tray, frame, pavers, tag, boss, piezo, dry contact."),
        ("antenna.html", "Antenna", "133 mm dipole, feed, mismatch, simulated pattern, height sweep."),
        ("acoustic-convergence.html", "Acoustic convergence", "240 mm coupon vs 600 mm lid, 5% gate, negative result."),
        ("contact.html", "Dry-contact sensitivity", "Stiff vs compliant contact; air-model warning."),
        ("energy.html", "Energy", "Tag and pit budgets, battery options."),
        ("prior-art.html", "Prior art", "Schaechtle 2026 and key patents."),
        ("evidence-map.html", "Evidence map", "Claim IDs, status, and source files."),
    ]
    body = "<div class='grid'>"
    for href, title, desc in cards:
        body += f"<div class='card'><h2><a href='{href}'>{html.escape(title)}</a></h2><p class='muted'>{html.escape(desc)}</p></div>"
    body += "</div>"
    body += """
<div class='card' style='margin-top:16px'><h2>Status in one line</h2>
<p><span class='badge good'>240 mm narrow: converged 36.5 dB</span>
<span class='badge bad'>600 mm lid: not converged</span>
<span class='badge warn'>dry clamp: simulated, not measured</span>
<span class='badge'>no bench S21</span></p></div>
<div class='card' style='margin-top:16px'><h2>Read the paper evidence</h2>
<p><a href='../../docs/REPORT.md'>Master report</a> · <a href='../../docs/CLAIMS.md'>Claims</a> · <a href='../../docs/NUMBERS.md'>Numbers</a> · <a href='../../docs/LIMITATIONS.md'>Limitations</a></p></div>
"""
    return page("Evidence index", body)


def system_overview() -> str:
    details = {
        "meter": ("Meter / pit unit", "The meter produces a pulse or digital reading. The pit unit is mains-powered.", "../reports/findings/s2-answer-r1.md"),
        "driver": ("Piezo driver", "Drives the TX b35 at about 10 kHz, 30 Vpp. The real drive is about 1.05 mW; the system upper bound is 0.3 Wh over 10 years.", "../numbers/energy/pit-budget.json"),
        "tx": ("TX piezo", "b35: 35 mm brass, 25 mm ceramic, 0.42 mm brass, 0.801 mm PZT equivalent thickness.", "../reports/method/piezo-datasheet-35mm.md"),
        "steel": ("6 mm 316L tray floor", "RF: about 407 skin depths, 3539 dB. Acoustic: steel absorption <0.2 dB.", "../numbers/physics/rf-skin-depth.json"),
        "contact": ("Dry clamp / boss", "Ø25 boss on Ø35 piezo. Perfect bond is the baseline. A compliant 30 µm contact at 1 GPa costs about 1.4–1.6 dB.", "../numbers/acoustic/contact-600.csv"),
        "rx": ("RX piezo", "Receives the acoustic signal. The tag is not powered by the piezo.", "../numbers/acoustic/240_n80_narrow_9_11.json"),
        "wake": ("Wake detector", "Low-power detector. Cold wake fails: 168 s to handshake.", "../docs/sections/11-energy-protocol-and-cold-wake.md"),
        "mcu": ("Tag MCU", "Frames the reading. The tag has its own battery.", "../numbers/energy/tag-budget.json"),
        "lora": ("LoRa transceiver", "865 MHz, 14 dBm, SF12, 280 ms airtime in the baseline budget.", "../numbers/energy/tag-budget.json"),
        "antenna": ("133 mm printed dipole", "Flush with paving. Simulated 100 + 7j Ω, 0.52 dB mismatch, 11.90 dBi peak, 5.94 dBi horizon.", "../numbers/antenna/antenna_plate600_quick_L133_h80.json"),
        "battery": ("Tag battery", "CR2477 1000 mAh covers 268 mAh/10 yr. CR2032 fails at about 8 years.", "../numbers/energy/tag-budget.json"),
        "gateway": ("LoRa gateway", "Outward link. Range estimate 300–600 m; 1.4 km is an upper bound, not a result.", "../docs/sections/07-antenna-design-and-simulation.md"),
    }
    djson = json.dumps(details)
    svg = """
<svg viewBox="0 0 1240 700" role="img" aria-label="System and signal flow">
<defs>
<marker id="arrow" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="#8fa3b8"/></marker>
<marker id="arrowA" markerWidth="10" markerHeight="8" refX="9" refY="4" orient="auto"><path d="M0,0 L10,4 L0,8 z" fill="#4cc9f0"/></marker>
</defs>
<text x="30" y="30" fill="#8fa3b8" font-size="14">PIT SIDE</text>
<text x="390" y="30" fill="#8fa3b8" font-size="14">6 mm 316L TRAY FLOOR</text>
<text x="850" y="30" fill="#8fa3b8" font-size="14">SURFACE TAG</text>
<rect x="20" y="55" width="300" height="590" rx="16" fill="#101923" stroke="#253140"/>
<rect x="340" y="55" width="470" height="590" rx="16" fill="#0d131b" stroke="#253140"/>
<rect x="830" y="55" width="390" height="590" rx="16" fill="#101923" stroke="#253140"/>

<g class="node" data-key="meter"><rect x="50" y="90" width="220" height="58" rx="10" fill="#18212c" stroke="#4cc9f0"/><text x="65" y="115" fill="#dfe7ef" font-size="14">Meter / pulse</text><text x="65" y="133" fill="#8fa3b8" font-size="11">mains-powered pit unit</text></g>
<g class="node" data-key="driver"><rect x="50" y="180" width="220" height="58" rx="10" fill="#18212c" stroke="#4cc9f0"/><text x="65" y="205" fill="#dfe7ef" font-size="14">Piezo driver</text><text x="65" y="223" fill="#8fa3b8" font-size="11">10 kHz, 30 Vpp</text></g>
<g class="node" data-key="tx"><rect x="50" y="270" width="220" height="58" rx="10" fill="#18212c" stroke="#4cc9f0"/><text x="65" y="295" fill="#dfe7ef" font-size="14">TX b35 piezo</text><text x="65" y="313" fill="#8fa3b8" font-size="11">signal only</text></g>

<g class="node" data-key="steel"><rect x="380" y="140" width="390" height="70" rx="10" fill="#18212c" stroke="#ffb454"/><text x="395" y="168" fill="#dfe7ef" font-size="14">6 mm 316L tray floor</text><text x="395" y="188" fill="#8fa3b8" font-size="11">RF opaque: 407 skin depths · acoustic absorption &lt;0.2 dB</text></g>
<g class="node" data-key="contact"><rect x="380" y="235" width="390" height="70" rx="10" fill="#18212c" stroke="#ff6b6b"/><text x="395" y="263" fill="#dfe7ef" font-size="14">Ø25 boss / dry contact</text><text x="395" y="283" fill="#8fa3b8" font-size="11">perfect-bond baseline; compliant contact +1.4–1.6 dB</text></g>
<g class="node" data-key="rx"><rect x="380" y="330" width="390" height="70" rx="10" fill="#18212c" stroke="#4cc9f0"/><text x="395" y="358" fill="#dfe7ef" font-size="14">RX b35 piezo</text><text x="395" y="378" fill="#8fa3b8" font-size="11">acoustic to electrical</text></g>

<g class="node" data-key="wake"><rect x="870" y="90" width="300" height="58" rx="10" fill="#18212c" stroke="#4cc9f0"/><text x="885" y="115" fill="#dfe7ef" font-size="14">Wake detector</text><text x="885" y="133" fill="#8fa3b8" font-size="11">low-power listen</text></g>
<g class="node" data-key="mcu"><rect x="870" y="180" width="300" height="58" rx="10" fill="#18212c" stroke="#4cc9f0"/><text x="885" y="205" fill="#dfe7ef" font-size="14">Tag MCU</text><text x="885" y="223" fill="#8fa3b8" font-size="11">demodulate and frame</text></g>
<g class="node" data-key="lora"><rect x="870" y="270" width="300" height="58" rx="10" fill="#18212c" stroke="#4cc9f0"/><text x="885" y="295" fill="#dfe7ef" font-size="14">LoRa transceiver</text><text x="885" y="313" fill="#8fa3b8" font-size="11">865 MHz, 14 dBm</text></g>
<g class="node" data-key="antenna"><rect x="870" y="360" width="300" height="58" rx="10" fill="#18212c" stroke="#4cc9f0"/><text x="885" y="385" fill="#dfe7ef" font-size="14">133 mm dipole</text><text x="885" y="403" fill="#8fa3b8" font-size="11">flush with paving</text></g>
<g class="node" data-key="battery"><rect x="870" y="450" width="300" height="58" rx="10" fill="#18212c" stroke="#42d392"/><text x="885" y="475" fill="#dfe7ef" font-size="14">Battery</text><text x="885" y="493" fill="#8fa3b8" font-size="11">CR2477 · 268 mAh / 10 yr</text></g>
<g class="node" data-key="gateway"><rect x="870" y="560" width="300" height="58" rx="10" fill="#18212c" stroke="#4cc9f0"/><text x="885" y="585" fill="#dfe7ef" font-size="14">LoRa gateway</text><text x="885" y="603" fill="#8fa3b8" font-size="11">range estimate, not measured</text></g>

<g class="layer" data-layer="signal">
<path d="M270 119 H330 V209 H380" fill="none" stroke="#4cc9f0" stroke-width="2" marker-end="url(#arrowA)" class="flow"/>
<path d="M270 209 H330" fill="none" stroke="#4cc9f0" stroke-width="2" marker-end="url(#arrowA)"/>
<path d="M270 299 H330 V365 H380" fill="none" stroke="#4cc9f0" stroke-width="2" marker-end="url(#arrowA)" class="flow"/>
<path d="M770 365 H830 V119 H870" fill="none" stroke="#4cc9f0" stroke-width="2" marker-end="url(#arrowA)" class="flow"/>
<path d="M870 119 H830 V209 H770" fill="none" stroke="#8fa3b8" stroke-width="1.5" stroke-dasharray="5 5" marker-end="url(#arrow)"/>
</g>
<g class="layer" data-layer="power">
<path d="M180 149 V180" fill="none" stroke="#42d392" stroke-width="2" marker-end="url(#arrow)"/>
<path d="M1010 450 V420" fill="none" stroke="#42d392" stroke-width="2" marker-end="url(#arrow)"/>
<text x="1030" y="440" fill="#42d392" font-size="11">battery → tag</text>
</g>
</svg>
"""
    body = f"""
<div class='btnrow'>
<button class='active' data-layer-btn='all'>All</button>
<button data-layer-btn='signal'>Signal</button>
<button data-layer-btn='power'>Power</button>
<button data-layer-btn='timing'>Timing</button>
<button data-layer-btn='loss'>Loss</button>
<button data-layer-btn='evidence'>Evidence</button>
</div>
{svg}
<div class='card' id='layerinfo'><h2>All layers</h2><p class='muted'>Select a layer above. Click a node for the evidence file.</p></div>
<div class='card' id='detail'><h2>Click a node</h2><p class='muted'>The detail panel shows the claim, the number, and the evidence file.</p></div>
<div class='grid' style='margin-top:16px'>
<div class='card'><h2>Physical</h2><p>Pit unit → TX piezo → 6 mm 316L → boss/contact → RX piezo → tag → antenna → gateway.</p></div>
<div class='card'><h2>Signal</h2><p>Acoustic data enters the tag. The tag originates a LoRa packet. It does not relay the acoustic waveform.</p></div>
<div class='card'><h2>Power</h2><p>The pit unit is mains-powered. The tag has its own battery. The piezo carries signal only.</p></div>
</div>
"""
    script = f"""
const D={djson};
document.querySelectorAll('.node').forEach(n=>n.addEventListener('click',()=>{{
 const k=n.dataset.key,d=D[k]; if(!d)return;
 document.getElementById('detail').innerHTML=`<h2>${{d[0]}}</h2><p>${{d[1]}}</p><p><a href="${{d[2]}}">Evidence file</a></p>`;
}}));
const L={{
 all:["All layers","Physical stack, signal path, power, timing, loss, and evidence. Click a node for its source file."],
 signal:["Signal","Pit data → piezo driver → acoustic path → RX piezo → wake detector → MCU → LoRa → gateway. The tag originates the packet; it does not relay the waveform."],
 power:["Power","The pit unit is mains-powered. The tag has a CR2477 battery. The piezo carries signal only, not power."],
 timing:["Timing","10 kHz carrier. About 222 Hz bandwidth at Q=30. 50 ms ACK. 0.5 s wake header. Cold wake fails at 168 s."],
 loss:["Loss budget","RF −3539 dB bulk. Acoustic 36.5 dB coupon / ~37 dB bounded 600. Contact +1.4–1.6 dB if compliant. Antenna 99.9% method, 0.52 dB mismatch. Dielectric fill 1.31 dB."],
 evidence:["Evidence","All values are simulated or calculated. There is no bench S21. The 600 mm acoustic result is not converged. The dry clamp is not measured."]
}};
function setLayer(v){{
 document.querySelectorAll('[data-layer]').forEach(g=>g.classList.toggle('dim',v!=='all'&&g.dataset.layer!==v));
 document.querySelectorAll('[data-layer-btn]').forEach(b=>b.classList.toggle('active',b.dataset.layerBtn===v));
 const d=L[v]||L.all;document.getElementById('layerinfo').innerHTML=`<h2>${{d[0]}}</h2><p class='muted'>${{d[1]}}</p>`;
}}
document.querySelectorAll('[data-layer-btn]').forEach(b=>b.addEventListener('click',()=>setLayer(b.dataset.layerBtn)));
"""
    return page("Complete system and signal flow", body, script)


def lid_assembly() -> str:
    body = """
<div class='grid'>
<div class='card'><h2>KSP600 section</h2>
<svg viewBox='0 0 900 480'>
<rect x='40' y='40' width='820' height='40' fill='#5b4a3a' stroke='#8fa3b8'/><text x='55' y='65' fill='#dfe7ef' font-size='13'>pavers 50–60 mm (3 × 3 grid)</text>
<rect x='40' y='80' width='820' height='28' fill='#3b4b5a' stroke='#8fa3b8'/><text x='55' y='99' fill='#dfe7ef' font-size='13'>bedding 20 mm (assumed)</text>
<rect x='40' y='108' width='820' height='26' fill='#7c8b99' stroke='#dfe7ef'/><text x='55' y='126' fill='#0b0e12' font-size='13'>6 mm 316L tray floor (assumed)</text>
<rect x='40' y='134' width='820' height='120' fill='#0d131b' stroke='#253140'/><text x='55' y='200' fill='#8fa3b8' font-size='13'>pit cavity / air</text>
<rect x='375' y='134' width='150' height='38' fill='#18212c' stroke='#4cc9f0'/><text x='385' y='158' fill='#dfe7ef' font-size='12'>Ø25 boss</text>
<rect x='350' y='172' width='200' height='18' fill='#4cc9f0'/><text x='360' y='185' fill='#0b0e12' font-size='12'>b35 piezo: 35 mm brass / 25 mm ceramic</text>
<rect x='350' y='190' width='200' height='10' fill='#ff6b6b'/><text x='560' y='199' fill='#ff6b6b' font-size='12'>dry contact layer</text>
<text x='55' y='235' fill='#ffb454' font-size='12'>Tag replaces one 200 mm paver; antenna plane z=80 mm = paving surface.</text>
</svg>
<p class='small muted'>The tray-bottom thickness is not stated by the datasheet. 6 mm is an assumption. The KSP600 clear opening is 600 mm; the R2 pit is 550 mm wide.</p>
</div>
<div class='card'><h2>Dimensions</h2>
<table><tr><th>item</th><th>value</th></tr>
<tr><td>clear opening</td><td>600 × 600 mm</td></tr>
<tr><td>visible frame</td><td>700 × 700 mm</td></tr>
<tr><td>overall flange</td><td>800 × 800 mm</td></tr>
<tr><td>tray depth</td><td>80 mm</td></tr>
<tr><td>frame depth</td><td>98 mm</td></tr>
<tr><td>tray floor</td><td>6 mm assumption</td></tr>
<tr><td>paver / bedding</td><td>50–60 / 20 mm</td></tr>
<tr><td>boss / piezo</td><td>Ø25 / Ø35</td></tr>
</table></div></div>
<div class='card' style='margin-top:16px'><h2>What the assembly does not show</h2>
<p>No full KSP600 acoustic model exists. The box/lid model is a bare plate. The contact is a perfect bond in the baseline. The clamp, frame seating, tag body, battery, and pavers are not in the acoustic mesh.</p></div>
"""
    return page("Lid assembly", body)


def antenna() -> str:
    h80 = load_json(RES / "numbers/antenna/antenna_plate600_quick_L133_h80.json")
    elev = h80["elevation_deg"]
    gain = h80["gain_elevation_dBi"]
    # simple SVG elevation chart
    pts = []
    for e, g in zip(elev, gain):
        x = 60 + (e + 90) / 180 * 680
        y = 300 - (g + 30) / 50 * 220
        pts.append(f"{x:.1f},{y:.1f}")
    heights = [60, 80, 86, 110]
    hdata = {h: load_json(RES / f"numbers/antenna/antenna_plate600_quick_L133_h{h}.json") for h in heights}
    hpts = []
    for h in heights:
        x = 60 + (h - 50) / 70 * 680
        y = 300 - (hdata[h]["Dmax_dBi"] + 10) / 30 * 180
        hpts.append(f"{x:.1f},{y:.1f}")
    body = f"""
<div class='grid'>
<div class='card'><h2>Elevation, h=80 mm</h2>
<svg viewBox='0 0 800 340'>
<line x1='60' y1='300' x2='740' y2='300' stroke='#253140'/><line x1='60' y1='40' x2='60' y2='300' stroke='#253140'/>
<polyline points='{' '.join(pts)}' fill='none' stroke='#4cc9f0' stroke-width='3'/>
<text x='60' y='330' fill='#8fa3b8' font-size='12'>-90°</text><text x='380' y='330' fill='#8fa3b8' font-size='12'>0°</text><text x='720' y='330' fill='#8fa3b8' font-size='12'>+90°</text>
<text x='10' y='45' fill='#8fa3b8' font-size='12'>dBi</text>
<text x='380' y='55' fill='#dfe7ef' font-size='13'>peak 11.90 dBi · horizon 5.94 dBi</text>
</svg><p class='small muted'>FDTD simulation, 91 points. Not measured. A capped image-theory analysis gives 7.21 dBi; do not mix the two.</p></div>
<div class='card'><h2>Height sweep, raw FDTD</h2>
<svg viewBox='0 0 800 340'>
<line x1='60' y1='300' x2='740' y2='300' stroke='#253140'/><line x1='60' y1='40' x2='60' y2='300' stroke='#253140'/>
<polyline points='{' '.join(hpts)}' fill='none' stroke='#42d392' stroke-width='3'/>
<text x='60' y='330' fill='#8fa3b8' font-size='12'>60</text><text x='300' y='330' fill='#8fa3b8' font-size='12'>86</text><text x='720' y='330' fill='#8fa3b8' font-size='12'>110 mm</text>
<text x='380' y='55' fill='#dfe7ef' font-size='13'>Dmax 12.88 → 10.95 dBi</text>
</svg><p class='small muted'>Raw FDTD. The old 04 figure used the capped credible.json; it is regenerated.</p></div></div>
<div class='card' style='margin-top:16px'><h2>Feed and efficiency</h2>
<table><tr><th>quantity</th><th>value</th><th>status</th></tr>
<tr><td>feed</td><td>100 + 7j Ω</td><td>simulated</td></tr>
<tr><td>mismatch</td><td>0.52 dB</td><td>simulated</td></tr>
<tr><td>efficiency</td><td>~99.9%</td><td>method; pair incomplete</td></tr>
<tr><td>dielectric fill</td><td>1.31 dB</td><td>one pair</td></tr>
<tr><td>metal-lid cross-check</td><td>−0.04 dB, n=8</td><td>independent</td></tr>
</table></div>
"""
    return page("Antenna", body)


def convergence() -> str:
    rows = read_csv(RES / "numbers/acoustic/convergence.csv")
    bars = ""
    x = 100
    for r in rows:
        v = float(r["delta_v2_pct"])
        h = min(220, abs(v) * 1.2)
        y = 320 - h
        color = "#42d392" if r["gate_5pct"].lower() == "true" else "#ff6b6b"
        bars += f"<rect x='{x}' y='{y}' width='42' height='{h}' fill='{color}' opacity='.85'/><text x='{x+4}' y='{y-6}' fill='#dfe7ef' font-size='11'>{v:+.1f}%</text><text x='{x-8}' y='345' fill='#8fa3b8' font-size='10'>{r['dataset']}</text><text x='{x-8}' y='360' fill='#8fa3b8' font-size='10'>{r['band'].split('_')[0]}</text>"
        x += 190
    body = f"""
<div class='card'><h2>5% gate: ΔV2, n=64 → n=80</h2>
<svg viewBox='0 0 900 390'><line x1='50' y1='320' x2='860' y2='320' stroke='#253140'/>
<line x1='50' y1='100' x2='860' y2='100' stroke='#ff6b6b' stroke-dasharray='6 5'/><text x='800' y='94' fill='#ff6b6b' font-size='11'>5%</text>
{bars}</svg>
<p class='small muted'>Bars are absolute ΔV2. Green = pass; red = fail. The 600 mm plate also fails on ΔP_load (+159% narrow, +290% wide).</p></div>
<div class='card' style='margin-top:16px'><h2>Table</h2><table>
<tr><th>dataset</th><th>band</th><th>ΔIL dB</th><th>ΔV2</th><th>ΔP_load</th><th>gate</th></tr>"""
    for r in rows:
        cls = "good" if r["gate_5pct"].lower() == "true" else "bad"
        body += f"<tr><td>{r['dataset']}</td><td>{r['band']}</td><td>{float(r['delta_il_db']):+.3f}</td><td>{float(r['delta_v2_pct']):+.2f}%</td><td>{float(r['delta_p_load_pct']):+.2f}%</td><td><span class='badge {cls}'>{'PASS' if r['gate_5pct'].lower()=='true' else 'FAIL'}</span></td></tr>"
    body += "</table></div><div class='card' style='margin-top:16px'><h2>Verdict</h2><p><b>240 mm narrow: converged at 36.5 dB.</b> <b>600 mm: not converged.</b> The 600 mm result is a bounded estimate around 37 dB. The n=96 reference still changes V2 by 18% and P_load by 47% against n=80.</p></div>"
    return page("Acoustic convergence", body)


def contact() -> str:
    rows240 = read_csv(RES / "numbers/acoustic/contact-240.csv")
    rows600 = read_csv(RES / "numbers/acoustic/contact-600.csv")
    # chart of metal contact cases only
    series = {"240": rows240, "600": rows600}
    svg = "<svg viewBox='0 0 900 390'><line x1='60' y1='320' x2='860' y2='320' stroke='#253140'/><line x1='60' y1='80' x2='60' y2='320' stroke='#253140'/>"
    x0 = 120
    for ds, rows in series.items():
        base = next(r for r in rows if r["case"] == "perfect_bond")
        use = [r for r in rows if r["case"].startswith("contact_")]
        pts = []
        for i, r in enumerate(use):
            x = x0 + i * 150
            y = 300 - (float(r["delta_il_vs_perfect_db"]) + 0.5) / 2.5 * 200
            pts.append(f"{x},{y}")
        color = "#4cc9f0" if ds == "240" else "#ffb454"
        svg += f"<polyline points='{' '.join(pts)}' fill='none' stroke='{color}' stroke-width='3'/>"
        for i, r in enumerate(use):
            x = x0 + i * 150
            y = 300 - (float(r["delta_il_vs_perfect_db"]) + 0.5) / 2.5 * 200
            svg += f"<circle cx='{x}' cy='{y}' r='5' fill='{color}'/><text x='{x-18}' y='340' fill='#8fa3b8' font-size='9'>{r['case'].replace('contact_','')}</text>"
    svg += "<text x='70' y='75' fill='#8fa3b8' font-size='11'>ΔIL vs perfect (dB)</text><text x='120' y='365' fill='#4cc9f0' font-size='11'>240 mm</text><text x='220' y='365' fill='#ffb454' font-size='11'>600 mm</text></svg>"
    body = f"""
<div class='card'><h2>Dry-contact sensitivity, 9.5–10.5 kHz</h2>{svg}
<p class='small muted'>Stiff contact is near perfect. Compliant 30 µm/E=1 GPa costs 1.4–1.6 dB. Continuum layer only; not a rough-surface model.</p></div>
<div class='card' style='margin-top:16px'><h2>240 mm coupon</h2><table><tr><th>case</th><th>IL</th><th>Δ vs perfect</th></tr>"""
    for r in rows240:
        body += f"<tr><td>{r['case']}</td><td>{float(r['il_mean']):.3f}</td><td>{float(r['delta_il_vs_perfect_db']):+.3f}</td></tr>"
    body += "</table></div><div class='card' style='margin-top:16px'><h2>600 mm lid, n=64</h2><table><tr><th>case</th><th>IL</th><th>Δ vs perfect</th></tr>"
    for r in rows600:
        body += f"<tr><td>{r['case']}</td><td>{float(r['il_mean']):.3f}</td><td>{float(r['delta_il_vs_perfect_db']):+.3f}</td></tr>"
    body += "</table></div><div class='card' style='margin-top:16px'><h2>Air-gap warning</h2><p>The 1/5/30 µm air cases are non-monotonic (71.9 / 51.9 / 73.3 dB). The continuous air layer is not a reliable physical gap model. Do not quote those numbers as a real gap loss. A bench test is required.</p></div>"
    return page("Contact", body)


def energy() -> str:
    tag = load_json(RES / "numbers/energy/tag-budget.json")
    pit = load_json(RES / "numbers/energy/pit-budget.json")
    body = f"""
<div class='grid'><div class='card'><h2>Tag</h2><p class='badge good'>268 mAh / 10 years</p>
<table><tr><th>cell</th><th>capacity</th><th>verdict</th></tr>"""
    for b in tag["battery_options"]:
        body += f"<tr><td>{b['cell']}</td><td>{b['capacity_mah']} mAh</td><td>{b['verdict']}</td></tr>"
    body += f"""</table><p class='small muted'>{tag['assumptions']}</p></div>
<div class='card'><h2>Pit side</h2><p class='badge good'>0.007 Wh real</p>
<table><tr><th>quantity</th><th>value</th></tr>
<tr><td>real drive</td><td>{pit['real_drive_energy_wh']:.4f} Wh / 10 yr</td></tr>
<tr><td>system upper</td><td>{pit['system_upper_wh']} Wh / 10 yr</td></tr>
<tr><td>legacy wrong</td><td>{pit['wrong_legacy_mah_pit']:.0f} mAh</td></tr>
</table><p class='small muted'>{pit['wrong_legacy_note']}</p></div></div>
<div class='card' style='margin-top:16px'><h2>What this means</h2><p>The tag is feasible with a CR2477. The piezo carries signal only. The legacy 875 Wh / 304,000 mAh number is a division error and must not appear in the paper.</p></div>
"""
    return page("Energy", body)


def prior_art() -> str:
    body = """
<div class='card'><h2>Closest prior art</h2>
<p><b>Schaechtle et al., Sensors 26(23):7376 (2026)</b> — “Beep2Blue”: acoustic through 1.6 mm steel, radio outward, wake-up receiver, half-duplex, battery budget. This is the mandatory citation.</p></div>
<div class='card' style='margin-top:16px'><h2>Feature matrix</h2><table>
<tr><th>feature</th><th>Schaechtle 2026</th><th>US10749241B2</th><th>US5982297A</th><th>this work</th></tr>
<tr><td>acoustic through metal</td><td>yes, 1.6 mm</td><td>no</td><td>yes</td><td>model, 6 mm</td></tr>
<tr><td>radio outward</td><td>yes</td><td>yes</td><td>no</td><td>yes, LoRa</td></tr>
<tr><td>no drilled hole</td><td>yes</td><td>no</td><td>yes</td><td>yes</td></tr>
<tr><td>water-meter lid</td><td>no</td><td>yes</td><td>no</td><td>yes</td></tr>
<tr><td>surface-flush antenna</td><td>no</td><td>no</td><td>no</td><td>yes</td></tr>
<tr><td>dry clamp / load path</td><td>no</td><td>no</td><td>no</td><td>concept</td></tr>
<tr><td>measured link</td><td>yes, 1.6 mm</td><td>yes, RF</td><td>yes</td><td>no</td></tr>
</table></div>
<div class='card' style='margin-top:16px'><h2>What is novel</h2><p>The architecture is not novel. The open gap is the surface-side integration: flush tag, dry clamp, load path, battery, water-meter lid. The paper must cite Schaechtle and must not claim the link as new.</p>
<p><a href='../Survey/prior-art/REVIEW.md'>Prior-art review</a> · <a href='../Survey/prior-art/NOVELTY.md'>Novelty</a></p></div>
"""
    return page("Prior art", body)


def evidence_map() -> str:
    claims = [
        ("C1", "RF opacity", "primary", "3539 dB", "../numbers/physics/rf-skin-depth.json"),
        ("C2", "Steel acoustic absorption", "primary", "<0.2 dB", "../numbers/physics/acoustic-steel.json"),
        ("C3", "Feed impedance", "primary", "100 + 7j Ω", "../numbers/antenna/antenna_plate600_quick_L133_h86.json"),
        ("C4", "Pattern", "primary", "11.90 / 5.94 dBi", "../numbers/antenna/antenna_plate600_quick_L133_h80.json"),
        ("C5", "Efficiency", "secondary", "~99.9%", "../reports/findings/loss.md"),
        ("C9", "240 mm coupon", "primary", "36.5 dB PASS", "../numbers/acoustic/convergence.csv"),
        ("C10", "240 wide", "secondary", "IL stable; P fail", "../numbers/acoustic/convergence.csv"),
        ("C11", "600 lid", "secondary", "bounded 37 dB", "../numbers/acoustic/600_n80_narrow_9_11.json"),
        ("C12", "Dry clamp", "secondary", "+1.4–1.6 dB", "../numbers/acoustic/contact-600.csv"),
        ("C13", "Tag energy", "primary", "268 mAh", "../numbers/energy/tag-budget.json"),
        ("C15", "Cold wake", "negative", "168 s", "../../docs/sections/11-energy-protocol-and-cold-wake.md"),
        ("C16", "Modal density", "negative", "185 modes / 43 Hz", "../reports/limitations/piezo-convergence.md"),
        ("C17", "Mesh audit", "primary", "1.45 M cells", "../numbers/mesh/mesh_audit.json"),
        ("C18", "TRL", "primary", "TRL 2", "../../docs/LIMITATIONS.md"),
    ]
    body = "<div class='btnrow'><button class='active' data-filter='all'>All</button><button data-filter='primary'>Primary</button><button data-filter='secondary'>Secondary</button><button data-filter='negative'>Negative</button></div><table id='claims'><tr><th>ID</th><th>claim</th><th>status</th><th>value</th><th>evidence</th></tr>"
    for cid, name, status, value, link in claims:
        cls = {"primary": "good", "secondary": "warn", "negative": "bad"}[status]
        body += f"<tr data-status='{status}'><td>{cid}</td><td>{name}</td><td><span class='badge {cls}'>{status}</span></td><td>{value}</td><td><a href='{link}'>file</a></td></tr>"
    body += "</table><div class='card' style='margin-top:16px'><h2>Do not use</h2><p>0.004 dB mass law · 35.5 dB as 600 mm lid · 875 Wh / 304,000 mAh · 82.85% · 17.02% · measured_q · air-gap 71.9 dB as physical · stale 04 figure.</p></div>"
    script = """
document.querySelectorAll('[data-filter]').forEach(b=>b.addEventListener('click',()=>{
 document.querySelectorAll('[data-filter]').forEach(x=>x.classList.remove('active'));b.classList.add('active');
 const f=b.dataset.filter;document.querySelectorAll('#claims tr[data-status]').forEach(r=>r.style.display=(f==='all'||r.dataset.status===f)?'':'none');
}));
"""
    return page("Evidence map", body)


def main() -> None:
    pages = {
        "index.html": index(),
        "system-overview.html": system_overview(),
        "lid-assembly.html": lid_assembly(),
        "antenna.html": antenna(),
        "acoustic-convergence.html": convergence(),
        "contact.html": contact(),
        "energy.html": energy(),
        "prior-art.html": prior_art(),
        "evidence-map.html": evidence_map(),
    }
    for name, text in pages.items():
        (OUT / name).write_text(text)
        print("wrote", name)


if __name__ == "__main__":
    main()
