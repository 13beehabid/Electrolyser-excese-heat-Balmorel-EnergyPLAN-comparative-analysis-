# DKSCEN add-on: scenario constraints for the electrolyser excess heat case

Written for a portfolio case (Hamza Abid, 2026). BB4 only. Switched on with `$setglobal DKSCEN yes` plus the two sub-switches in a scenario's `model/balopt.opt`. When `DKSCEN` is not set, Balmorel runs exactly as before.

- `DKSCEN_OFFWIND yes`: offshore wind in region DK1 (existing plus new, technology group WINDTURBINE_OFFSHORE) equals `DKSCEN_OFFWIND_MW` (default 35,000 MW, the North Sea offshore wind level in the author's PhD 2050 energy island scenario), and no new offshore wind is built in DK2 (existing DK2 parks remain). The model chooses among the DK1 offshore sites in the dataset. The left hand side is the capacity expression Balmorel uses in QKTECHGROUPR. The dataset's offshore potential is 51 GW in DK1 and 11 GW in DK2. The dataset's DK1 sites are generic bottom-fixed offshore sites connected to DK1; no island hub or offshore grid is modelled (Balmorel's offshoregrid add-on is off).
- `DKSCEN_NOSMR yes`: hydrogen production from steam reforming of natural gas (GDTYPE HYDROGEN_GCH4TOH2, with or without CCS) is fixed to zero in all modelled countries, so hydrogen comes from electrolysis or imports.

- `DKSCEN_ELYSFLH yes`: each Danish area's electrolysers (electricity-fuelled, GDTYPE HYDROGEN_GETOH2) can use at most `DKSCEN_ELYSFLH_H` (default 4,750) full load hours of electricity per year. The model chooses which hours, so they run in the cheapest ones. 4,750 h is the far-offshore wind full load hours from the Danish Energy Agency catalogue, as used in part 2 of the portfolio. Without this cap the electrolysers ran close to baseload (about 8,400 h in DK1_Large).

Override the capacity per scenario in `data/DKSCEN_SETTINGS.inc`, e.g. `DKSCEN_OFFWIND_MW = 30000;`.
