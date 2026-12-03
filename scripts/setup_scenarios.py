"""Create the two scenario folders for this analysis in a Balmorel installation.

Usage:
    python setup_scenarios.py <balmorel_root> [--prefix case] [--year 2050] [--no-dkscen] [--no-flh-cap]

Creates <prefix>_s0_noheat (no heat recovery) and <prefix>_s1_elysheat (heat recovery available)
next to Balmorel's base folder. Both use the same data and settings; only the ELYSHEAT switch differs.

Before running Balmorel:
  1. copy balmorel/addons/elysheat and balmorel/addons/dkscen into <balmorel_root>/base/addons/
  2. apply balmorel/hooks.patch in <balmorel_root> (git apply hooks.patch)

Main case:        python setup_scenarios.py <root>
No hour cap:      python setup_scenarios.py <root> --prefix nocap --no-flh-cap
2030 reference:   python setup_scenarios.py <root> --prefix y2030 --year 2030 --no-dkscen
"""
import argparse
import os
import shutil

C_INC = """* Denmark and its directly connected neighbours in the dataset
SET C(CCC)  'Countries in the simulation'
/
DENMARK
GERMANY
NORWAY
SWEDEN
/;
"""
S_INC = """* One week in each quarter (January, April, July, October)
SET S(SSS)  'Seasons in the simulation'
/
S02, S15, S28, S41
/;
"""
T_INC = """* One day per week (day 4), every second hour
SET T(TTT)  'Time periods within a season in the simulation'
/
T073, T075, T077, T079, T081, T083, T085, T087, T089, T091, T093, T095
/;
"""
HIGHS = """# HiGHS options: interior point method without crossover (much faster than dual simplex on this model)
solver = ipm
run_crossover = off
parallel = on
"""


def make(root, name, year, elysheat, dkscen, flh_cap):
    base = os.path.join(root, "base")
    sc = os.path.join(root, name)
    for d in ["model", "data", "output/economic", "output/inputout", "output/printout", "output/temp",
              "logerror/logerinc", "simex"]:
        os.makedirs(os.path.join(sc, d), exist_ok=True)
    for f in ["Balmorel.gms", "cplex.op4"]:
        shutil.copy(os.path.join(base, "model", f), os.path.join(sc, "model", f))
    with open(os.path.join(base, "model", "balopt.opt")) as fh:
        opt = fh.read()
    opt += "\n* Electrolyser excess heat settings\n"
    opt += f"$setglobal ELYSHEAT {'yes' if elysheat else 'no'}\n"
    if dkscen:
        opt += "$setglobal DKSCEN yes\n$setglobal DKSCEN_OFFWIND yes\n$setglobal DKSCEN_NOSMR yes\n"
        if flh_cap:
            opt += "$setglobal DKSCEN_ELYSFLH yes\n"
    with open(os.path.join(sc, "model", "balopt.opt"), "w") as fh:
        fh.write(opt)
    with open(os.path.join(sc, "model", "highs.op4"), "w") as fh:
        fh.write(HIGHS)
    data = os.path.join(sc, "data")
    with open(os.path.join(data, "C.inc"), "w") as fh:
        fh.write(C_INC)
    with open(os.path.join(data, "Y.inc"), "w") as fh:
        fh.write(f"SET  Y(YYY) \"Years in the simulation\"\n/\n{year}\n/;\n")
    with open(os.path.join(data, "S.inc"), "w") as fh:
        fh.write(S_INC)
    with open(os.path.join(data, "T.inc"), "w") as fh:
        fh.write(T_INC)
    # Remove the dataset's own heat-coupled electrolyser from the investment options,
    # so electrolyser heat is only handled by the ELYSHEAT add-on.
    with open(os.path.join(base, "data", "HYDROGEN_AGKN.inc"), errors="replace") as fh:
        lines = fh.readlines()
    with open(os.path.join(data, "HYDROGEN_AGKN.inc"), "w") as fh:
        for line in lines:
            if line.lstrip().startswith("GNR_ELYS_ELEC_AEC_DH_"):
                fh.write("* removed here, heat handled by ELYSHEAT add-on: " + line.lstrip())
            else:
                fh.write(line)
    print("created", sc)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("root")
    ap.add_argument("--prefix", default="case")
    ap.add_argument("--year", default="2050")
    ap.add_argument("--no-dkscen", action="store_true")
    ap.add_argument("--no-flh-cap", action="store_true")
    a = ap.parse_args()
    for suffix, heat in [("s0_noheat", False), ("s1_elysheat", True)]:
        make(a.root, f"{a.prefix}_{suffix}", a.year, heat, not a.no_dkscen, not a.no_flh_cap)
