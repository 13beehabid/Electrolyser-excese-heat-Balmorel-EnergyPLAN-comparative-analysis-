* Add-on DKSCEN: scenario constraints for the electrolyser excess heat case (H. Abid, 2026). BB4 only.
*   $setglobal DKSCEN_OFFWIND yes : offshore wind in DK1 (North Sea) fixed at 35 GW as in the author's PhD 2050 energy island scenario; no new offshore wind in DK2
*   $setglobal DKSCEN_ELYSFLH yes : Danish electrolysers limited to DKSCEN_ELYSFLH_H full load hours per year, so they run in the cheapest hours
*   $setglobal DKSCEN_NOSMR yes   : no hydrogen from steam reforming of natural gas (with or without CCS) in the modelled countries
SCALAR DKSCEN_OFFWIND_MW 'Total offshore wind capacity in region DK1, North Sea (MW)' / 35000 /;
SCALAR DKSCEN_ELYSFLH_H 'Maximum full load hours per year for Danish electrolysers (h)' / 4750 /;
$if exist '../data/DKSCEN_SETTINGS.inc' $include '../data/DKSCEN_SETTINGS.inc';
