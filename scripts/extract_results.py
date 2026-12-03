"""Extract the numbers used in this analysis from Balmorel result files (GDX) into CSV tables.

Usage:
    python extract_results.py <runs_folder> <output_folder>

<runs_folder> holds one subfolder per case (see CASES), each with
    s0_noheat/MainResults.gdx
    s1_elysheat/MainResults.gdx
    s1_elysheat/ELYSHEAT_results.gdx
copied from the scenario model folders after the Balmorel runs.

Requires: pip install "gamsapi[transfer]" gamspy_base pandas
"""
import os
import sys

import gams.transfer as gt
import gamspy_base
import pandas as pd

SYS = gamspy_base.directory
AREAS = ["DK1_Large", "DK2_Large"]
AREA_NAME = {"DK1_Large": "DK1 large networks", "DK2_Large": "DK2 large networks (Copenhagen)"}
QUARTER = {"S02": "Jan", "S15": "Apr", "S28": "Jul", "S41": "Oct"}

# case label -> subfolder of <runs_folder>
CASES = {
    "2050 main (35 GW DK1, 4750 h cap)": "2050_main",
    "2050 no hour cap (35 GW DK1)": "2050_no_hour_cap",
    "2050 national 35 GW, no hour cap": "2050_national_offshore",
    "2030 dataset default": "2030_reference",
}
MAIN = "2050 main (35 GW DK1, 4750 h cap)"
REF2030 = "2030 dataset default"

# Electrolyser efficiency (GDFE) of the alkaline electrolyser vintages in the Balmorel dataset.
# Balmorel reports electrolyser capacity on hydrogen output basis; dividing by GDFE gives electric input.
GDFE = {"GNR_ELYS_ELEC_AEC_Y-2020": 0.655713275, "GNR_ELYS_ELEC_AEC_Y-2030": 0.6721392,
        "GNR_ELYS_ELEC_AEC_Y-2040": 0.7068204, "GNR_ELYS_ELEC_AEC_Y-2050": 0.7415625}


def load(path):
    return gt.Container(path, system_directory=SYS)


def flh(energy_twh, cap_gw):
    return round(energy_twh / cap_gw * 1000) if cap_gw and cap_gw > 0.01 else None


def electrolysers(m):
    """Danish electrolyser electric capacity (GW), electricity use (TWh) by area, and hydrogen output (TWh)."""
    c = m["G_CAP_YCRAF"].records
    c = c[(c.C == "DENMARK") & (c.TECH_TYPE == "ELECTROLYZER") & (c.FFF == "ELECTRIC")].copy()
    c["el"] = c.value / c.G.astype(str).map(GDFE)
    p = m["PRO_YCRAGF"].records
    p = p[(p.C == "DENMARK") & (p.TECH_TYPE == "ELECTROLYZER") & (p.FFF == "ELECTRIC")].copy()
    p["el"] = p.value / p.G.astype(str).map(GDFE)
    return (c.groupby("AAA", observed=True)["el"].sum(),
            p.groupby("AAA", observed=True)["el"].sum(), p.value.sum())


def main(runs, out):
    os.makedirs(out, exist_ok=True)
    summary, mix, quarters, h2 = [], [], [], []
    for case, sub in CASES.items():
        f0 = os.path.join(runs, sub, "s0_noheat", "MainResults.gdx")
        f1 = os.path.join(runs, sub, "s1_elysheat", "MainResults.gdx")
        fh = os.path.join(runs, sub, "s1_elysheat", "ELYSHEAT_results.gdx")
        for scen, f in [("Without heat recovery", f0), ("With heat recovery", f1)]:
            m = load(f)
            cap, elec, h2_dk = electrolysers(m)
            x = m["XH2_FLOW_YCR"].records
            xc = x.columns
            h2_de = x[(x[xc[1]] == "DENMARK") & x[xc[3]].astype(str).str.startswith("DE")].value.sum()
            off = m["G_CAP_YCRAF"].records
            off = off[(off.C == "DENMARK") & (off.TECH_TYPE == "WIND-OFF")].groupby("RRR", observed=True)["value"].sum()
            hp = m["H_PRICE_YCRA"].records.set_index("AAA")["value"]
            row = dict(case=case, scenario=scen,
                       offshore_wind_DK1_GW=round(off.get("DK1", 0), 2),
                       offshore_wind_DK2_GW=round(off.get("DK2", 0), 2),
                       electrolyser_DK_GW_el=round(cap.sum(), 2),
                       electrolyser_DK1_GW_el=round(cap.get("DK1_Large", 0), 2),
                       electrolyser_DK2_GW_el=round(cap.get("DK2_Large", 0), 2),
                       electrolyser_electricity_DK_TWh=round(elec.sum(), 1),
                       full_load_hours_DK1=flh(elec.get("DK1_Large", 0), cap.get("DK1_Large", 0)),
                       full_load_hours_DK2=flh(elec.get("DK2_Large", 0), cap.get("DK2_Large", 0)),
                       hydrogen_from_electrolysis_DK_TWh=round(h2_dk, 1),
                       hydrogen_export_DE_TWh=round(h2_de, 1),
                       system_cost_MEUR=round(m["OBJ_YCR"].records.value.sum(), 1),
                       heat_price_DK1_large_EUR_MWh=round(hp.get("DK1_Large", float("nan")), 1),
                       heat_price_DK2_large_EUR_MWh=round(hp.get("DK2_Large", float("nan")), 1))
            if scen == "With heat recovery":
                e = load(fh)
                av = e["ELYSH_AVAIL_YA"].records.set_index("AAA")["value"] / 1e6
                us = e["ELYSH_USED_YA"].records.set_index("AAA")["value"] / 1e6
                kc = e["ELYSH_CAP_YA"].records.set_index("AAA")["value"] / 1e3
                row.update(heat_available_TWh=round(av.sum(), 2), heat_used_TWh=round(us.sum(), 2),
                           heat_used_share=round(us.sum() / av.sum(), 3),
                           heat_used_share_DK1=round(us.get("DK1_Large", 0) / av.get("DK1_Large", float("nan")), 3),
                           heat_used_share_DK2=round(us.get("DK2_Large", 0) / av.get("DK2_Large", float("nan")), 3),
                           heat_recovery_GW=round(kc.sum(), 2))
                if case == MAIN:
                    a = e["ELYSH_AVAIL_YAST"].records; a.columns = ["Y", "A", "S", "T", "avail"]
                    u = e["ELYSH_USED_YAST"].records; u.columns = ["Y", "A", "S", "T", "used"]
                    w = e["IHOURSINST"].records; w.columns = ["S", "T", "h"]
                    d = a.merge(u, how="left", on=["Y", "A", "S", "T"]).fillna({"used": 0}).merge(w, on=["S", "T"])
                    for (ar, s), g in d.groupby(["A", "S"], observed=True):
                        quarters.append(dict(area=AREA_NAME[str(ar)], quarter=QUARTER[str(s)],
                                             available_TWh=round((g.avail * g.h).sum() / 1e6, 2),
                                             used_TWh=round((g.used * g.h).sum() / 1e6, 2),
                                             used_share=round((g.used * g.h).sum() / (g.avail * g.h).sum(), 3)))
            summary.append(row)
            if case == MAIN:
                p = m["PRO_YCRAGF"].records
                h = p[p.AAA.isin(AREAS) & (p.COMMODITY == "HEAT")]
                for (ar, t), v in h.groupby(["AAA", "TECH_TYPE"], observed=True)["value"].sum().items():
                    if abs(v) > 0.005:
                        mix.append(dict(scenario=scen, area=AREA_NAME[str(ar)], source=str(t), TWh=round(v, 2)))
                if scen == "With heat recovery":
                    for ar in AREAS:
                        mix.append(dict(scenario=scen, area=AREA_NAME[ar], source="ELECTROLYSER-HEAT",
                                        TWh=round(us.get(ar, 0), 2)))
            if case == REF2030:
                p = m["PRO_YCRAGF"].records
                p = p[(p.C == "DENMARK") & (p.COMMODITY == "HYDROGEN") & (p.TECH_TYPE.isin(["ELECTROLYZER", "STEAMREFORMING"]))]
                for (g, fff), v in p.groupby(["G", "FFF"], observed=True)["value"].sum().items():
                    if abs(v) > 0.005:
                        src = "Electrolysis" if str(fff) == "ELECTRIC" else (
                            "Steam reforming with CCS" if "CCS" in str(g) else "Steam reforming without CCS")
                        h2.append(dict(scenario=scen, source=src, TWh=round(v, 2)))
    s = pd.DataFrame(summary)
    s.to_csv(os.path.join(out, "scenario_summary.csv"), index=False)
    pd.DataFrame(mix).to_csv(os.path.join(out, "heat_supply_2050.csv"), index=False)
    pd.DataFrame(quarters).to_csv(os.path.join(out, "electrolyser_heat_by_quarter_2050.csv"), index=False)
    pd.DataFrame(h2).groupby(["scenario", "source"], sort=False, as_index=False)["TWh"].sum().to_csv(
        os.path.join(out, "hydrogen_supply_2030.csv"), index=False)
    print(s.T.to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
