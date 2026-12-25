import json,os
from shots import SHOTS
ORDER=['A1','A2','B1','C1','C2','D1','D2','E1','E2','F1','F2','F3','G1','G2','G3','H1','H2','H3','H4','I1','J1']
AT={};t=0
for o in ORDER: AT[o]=round(t,3);t+=round(SHOTS[o]['dur']*24)/24
TOTAL=t
