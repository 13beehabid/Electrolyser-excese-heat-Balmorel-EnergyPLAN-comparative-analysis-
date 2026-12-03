* Add-on DKSCEN: no hydrogen from steam reforming (natural gas, with or without CCS).
$ifi %DKSCEN_NOSMR%==yes VHYDROGEN_GH2_T.FX(IY411,IA,G,IS3,T)$(IHYDROGEN_GCH4TOH2(G) AND IAGK_HASORPOT(IY411,IA,G)) = 0;
