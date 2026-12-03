* Add-on ELYSHEAT: recovery of electrolyser excess heat to district heating (BB4 only).
* Written for a portfolio case (H. Abid, 2026). Switch on with  $setglobal ELYSHEAT yes  in balopt.opt.
* Default values below can be overridden per scenario in ../data/ELYSHEAT_SETTINGS.inc

SET ELYSHEAT_A(AAA) 'District heating areas where electrolyser heat can be recovered'
/ DK1_Large, DK2_Large /;

SCALAR ELYSHEAT_FRAC     'Recoverable heat per MWh electricity in electrolysers (MWh/MWh), DEA technology data'  / 0.24 /;
SCALAR ELYSHEAT_INVCOST  'Heat recovery investment cost, heat exchanger and connection pipe (MEUR per MW heat)' / 0.41 /;
SCALAR ELYSHEAT_LIFE     'Lifetime of heat recovery equipment (years)' / 25 /;
SCALAR ELYSHEAT_RATE     'Discount rate for heat recovery annuity' / 0.04 /;
SCALAR ELYSHEAT_FOM      'Fixed O&M of heat recovery, share of investment per year' / 0.015 /;

$if exist '../data/ELYSHEAT_SETTINGS.inc' $include '../data/ELYSHEAT_SETTINGS.inc';

SCALAR ELYSHEAT_ANNUITY  'Annuity factor for heat recovery investment';
ELYSHEAT_ANNUITY = ELYSHEAT_RATE / (1 - (1 + ELYSHEAT_RATE)**(-ELYSHEAT_LIFE));

* Result parameters, filled in elysheat_output.inc after the solve
PARAMETERS
   ELYSH_AVAIL_YA(Y,AAA)  'Electrolyser heat available (MWh per year)'
   ELYSH_USED_YA(Y,AAA)   'Electrolyser heat recovered and used (MWh per year)'
   ELYSH_CAP_YA(Y,AAA)    'Heat recovery capacity (MW heat)'
   ELYSH_EL_YA(Y,AAA)     'Electrolyser electricity use (MWh per year)'
   ELYSH_AVAIL_YAST(Y,AAA,S,T) 'Electrolyser heat available (MW)'
   ELYSH_USED_YAST(Y,AAA,S,T)  'Electrolyser heat used (MW)'
   ELYSH_SETTINGS(*)      'Add-on settings used in the run'
;
