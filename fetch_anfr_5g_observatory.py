#!/usr/bin/env python3
"""France 5G NR (3.5 GHz / 2100 MHz / 700 MHz) & 2G Sunset Open-Data Observatory.

Queries official French Spectrum Agency (ANFR) Open Data (Licence Ouverte v2.0 Etalab)
via data.anfr.fr D4C API, saves normalized JSON metrics, and renders a Warm-Paper
engineering chart. Contains 100% public regulatory data only.
"""

from __future__ import annotations

import json
import urllib.request
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

WEEKLY_DELTA_RES = "fd30022b-4ff9-40e6-9477-349f18136ed7"
STATIONS_OD_RES = "88ef0887-6b0f-4d3f-8545-6d64c8f597da"
OPERATORS = ["ORANGE", "FREE MOBILE", "BOUYGUES TELECOM", "SFR"]


def fetch_json(url: str) -> dict:
    req = urllib.request.Request(url, headers={"User-Agent": "France5GANFRObservatory/1.0 (+https://takwasebai.com)"})
    with urllib.request.urlopen(req, timeout=25) as resp:
        return json.loads(resp.read().decode("utf-8"))


def collect_snapshot() -> dict:
    d_week = fetch_json(f"https://data.anfr.fr/d4c/api/records/2.0/search?resource_id={WEEKLY_DELTA_RES}&rows=250")
    recs = d_week.get("result", {}).get("records", [])

    d_st = fetch_json(f"https://data.anfr.fr/d4c/api/records/2.0/search?resource_id={STATIONS_OD_RES}&rows=1")
    st_total = int(d_st.get("result", {}).get("total", 0))
    st_rows = d_st.get("result", {}).get("records", [])
    latest_station_maj = str(st_rows[0].get("date_maj", ""))[:10] if st_rows else ""

    summary_date = ""
    by_op: dict[str, dict] = {
        op: {
            "5G_total_in_service": 0,
            "5G_total_authorized": 0,
            "5G_3500_in_service": 0,
            "5G_2100_in_service": 0,
            "5G_700_in_service": 0,
            "2G_total_in_service": 0,
            "2G_monthly_delta": 0,
        }
        for op in OPERATORS
    }

    for r in recs:
        if r.get("metro_om") != "F":
            continue
        op = str(r.get("adm_lb_nom") or "").strip().upper()
        if op not in by_op:
            continue
        gen = str(r.get("generation") or "").strip()
        sys_name = str(r.get("emr_lb_systeme") or "").strip().upper()
        svc = int(r.get("sta_en_service") or 0)
        aut = int(r.get("sta_autorise") or 0)
        diff_svc = int(r.get("sta_en_service_diff") or 0)
        if not summary_date and r.get("date_generation"):
            summary_date = str(r.get("date_generation"))

        if gen == "5G":
            if sys_name == "5G":
                by_op[op]["5G_total_in_service"] = svc
                by_op[op]["5G_total_authorized"] = aut
            elif "3500" in sys_name:
                by_op[op]["5G_3500_in_service"] = svc
            elif "2100" in sys_name:
                by_op[op]["5G_2100_in_service"] = svc
            elif "700" in sys_name:
                by_op[op]["5G_700_in_service"] = svc
        elif gen == "2G" and sys_name == "2G":
            by_op[op]["2G_total_in_service"] = svc
            by_op[op]["2G_monthly_delta"] = diff_svc

    return {
        "source": "ANFR Open Data (data.anfr.fr, Licence Ouverte v2.0 Etalab)",
        "observatory_summary_date": summary_date,
        "station_database_update": latest_station_maj,
        "total_radio_transmitters_france": st_total,
        "operators_metropolitan_france": by_op,
    }


def load_font(size: int, bold: bool = False, serif: bool = False):
    candidates = []
    if serif:
        candidates = ["georgia.ttf", "Georgia.ttf", "DejaVuSerif-Bold.ttf" if bold else "DejaVuSerif.ttf"]
        if bold:
            candidates = ["georgiab.ttf", "Georgia Bold.ttf", "DejaVuSerif-Bold.ttf"] + candidates
    else:
        candidates = ["segoeuib.ttf" if bold else "segoeui.ttf", "arialbd.ttf" if bold else "arial.ttf",
                      "DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"]
    for name in candidates:
        for folder in [Path("C:/Windows/Fonts"), Path("/usr/share/fonts/truetype/dejavu")]:
            fp = folder / name
            if fp.exists():
                return ImageFont.truetype(str(fp), size)
    return ImageFont.load_default()


def render_chart(snap: dict, out_png: Path) -> None:
    if not HAS_PIL:
        return
    W, H = 1600, 1020
    img = Image.new("RGB", (W, H), "#FAF7F0")
    dr = ImageDraw.Draw(img)

    # Top sand editorial header
    dr.rectangle([0, 0, W, 138], fill="#EAE4D7")
    dr.line([0, 138, W, 138], fill="#C7BFA8", width=3)

    f_kicker = load_font(19, bold=True)
    f_title = load_font(38, bold=True, serif=True)
    f_sub = load_font(20, bold=False)
    f_sec = load_font(23, bold=True, serif=True)
    f_op = load_font(21, bold=True)
    f_num = load_font(18, bold=True)
    f_small = load_font(17, bold=False)
    f_foot = load_font(17, bold=True)

    dr.text((52, 22), "FRANCE 5G NR SPECTRUM & 2G SUNSET OBSERVATORY  ·  OFFICIAL ANFR OPEN DATA", fill="#9A3412", font=f_kicker)
    dr.text((52, 52), "Active 5G NR Sites by Band (3.5 GHz n78 vs 2100 MHz n1 vs 700 MHz n28) & 2G Shutdown", fill="#1C1917", font=f_title)
    dr.text((52, 102), f"Metropolitan France  ·  Station DB: {snap['station_database_update']} ({snap['total_radio_transmitters_france']:,} transmitters)  ·  Operator Summary: {snap['observatory_summary_date']}", fill="#57534E", font=f_sub)

    # Legend pills
    leg_y = 160
    legends = [
        ("#15803D", "3500 MHz (n78 TDD C-Band · True 64T64R Capacity)"),
        ("#1D4ED8", "2100 MHz (n1 FDD / DSS Shared Layer)"),
        ("#B45309", "700 MHz (n28 FDD Deep Coverage Layer)"),
    ]
    lx = 52
    for col, txt in legends:
        dr.rounded_rectangle([lx, leg_y, lx + 26, leg_y + 24], radius=4, fill=col)
        dr.text((lx + 36, leg_y + 1), txt, fill="#1C1917", font=f_small)
        lx += 505

    ops_data = snap["operators_metropolitan_france"]
    max_val = 25000.0
    bar_x0 = 310
    bar_max_w = 820

    y = 216
    for op in OPERATORS:
        d = ops_data[op]
        dr.rounded_rectangle([42, y, 1558, y + 150], radius=10, fill="#FFFFFF", outline="#D6CFC0", width=2)
        dr.text((64, y + 20), op, fill="#1C1917", font=f_op)
        dr.text((64, y + 52), f"Total 5G in service: {d['5G_total_in_service']:,}", fill="#44403C", font=f_small)
        delta_2g = d["2G_monthly_delta"]
        d2g_col = "#9A3412" if delta_2g < -100 else "#57534E"
        dr.text((64, y + 84), f"2G active: {d['2G_total_in_service']:,} ({delta_2g:+,})", fill=d2g_col, font=f_num)

        bands = [
            ("3.5 GHz (n78)", d["5G_3500_in_service"], "#15803D"),
            ("2100 MHz (n1)", d["5G_2100_in_service"], "#1D4ED8"),
            ("700 MHz (n28)", d["5G_700_in_service"], "#B45309"),
        ]
        by = y + 18
        for b_label, val, col in bands:
            dr.text((bar_x0, by + 3), b_label, fill="#44403C", font=f_small)
            bx = bar_x0 + 145
            bw = max(4, int((val / max_val) * bar_max_w)) if val > 0 else 4
            dr.rounded_rectangle([bx, by + 2, bx + bar_max_w, by + 28], radius=5, fill="#F3EFE6")
            if val > 0:
                dr.rounded_rectangle([bx, by + 2, bx + bw, by + 28], radius=5, fill=col)
            dr.text((bx + bw + 12, by + 2), f"{val:,} sites", fill="#1C1917", font=f_num)
            by += 40

        # Right callout column: C-Band share
        tot5g = max(1, d["5G_total_in_service"])
        cband_ratio = min(100.0, (d["5G_3500_in_service"] / tot5g) * 100.0)
        dr.rounded_rectangle([1320, y + 24, 1534, y + 126], radius=8, fill="#FAF7F0", outline="#E5DEC9", width=2)
        dr.text((1338, y + 36), "n78 C-Band Ratio", fill="#57534E", font=f_small)
        dr.text((1338, y + 66), f"{cband_ratio:.1f}% of 5G sites", fill="#15803D", font=f_op)

        y += 166

    # Engineering takeaway box
    dr.rounded_rectangle([42, 888, 1558, 958], radius=8, fill="#FEF9C3", outline="#EAB308", width=2)
    tot_3500 = sum(ops_data[o]["5G_3500_in_service"] for o in OPERATORS)
    dr.text(
        (64, 902),
        f"3GPP RAN Engineering Note: {tot_3500:,} active 3.5 GHz (n78) installations deliver true TDD Massive MIMO & wide-BWP capacity, whereas",
        fill="#1C1917",
        font=f_small,
    )
    dr.text(
        (64, 926),
        "2100 MHz DSS shares PRBs with legacy LTE CRS overhead, and rapid 2G GSM 900 turn-down makes VoLTE / VoNR & 112 TAC readiness critical.",
        fill="#1C1917",
        font=f_small,
    )

    # Signature footer
    dr.text((52, 976), "TAKWA SEBAI  ·  TAKWASEBAI.COM (3GPP RAN Toolkits & Simulators)  ·  HICELLTEK.COM (Spectrum, TAC & Rel-19 RRC/NAS Decoder)", fill="#9A3412", font=f_foot)

    out_png.parent.mkdir(parents=True, exist_ok=True)
    img.save(out_png, format="PNG", optimize=True)


def main() -> None:
    root = Path(__file__).resolve().parent
    snap = collect_snapshot()
    json_path = root / "data" / "anfr_france_5g_2g_snapshot.json"
    json_path.parent.mkdir(parents=True, exist_ok=True)
    json_path.write_text(json.dumps(snap, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    render_chart(snap, root / "assets" / "france-5g-anfr-observatory-chart.png")
    print(f"Snapshot updated: {snap['station_database_update']} ({snap['total_radio_transmitters_france']} transmitters)")


if __name__ == "__main__":
    main()
