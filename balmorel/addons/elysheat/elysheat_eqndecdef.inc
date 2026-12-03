* Add-on ELYSHEAT, equations.
EQUATIONS
   QELYSH_MAX(Y,AAA,S,T) 'Recovered heat is at most ELYSHEAT_FRAC times electrolyser electricity use in the area'
   QELYSH_CAP(Y,AAA,S,T) 'Recovered heat is at most the heat recovery capacity'
;
* Only plain electrolysers (GDTYPE HYDROGEN_GETOH2) that use electricity are counted (this excludes the hydrogen import pseudo-technology GNR_IMPORT_H2). The dataset's heat-coupled type (HYDROGEN_GETOHH2)
* is removed from the investment options in the scenarios that use this add-on, so heat is not counted twice.
QELYSH_MAX(IY411,IA,IS3,T)$ELYSHEAT_A(IA)..
   VELYSH_T(IY411,IA,IS3,T) =L= ELYSHEAT_FRAC * SUM(G$(IAGK_HASORPOT(IY411,IA,G) AND IHYDROGEN_GETOH2(G) AND (GDATA(G,'GDFUEL') EQ ELECTRIC)), VGE_T(IY411,IA,G,IS3,T));

QELYSH_CAP(IY411,IA,IS3,T)$ELYSHEAT_A(IA)..
   VELYSH_T(IY411,IA,IS3,T) =L= VELYSHK(IY411,IA);
