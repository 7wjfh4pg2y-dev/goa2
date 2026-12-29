"""Zombie: the horns, thrown from the grave (the front row)"""
from zhand import *
KEY=(-3.5,-6.6,3.5)
def go(g):
    zm(g); g['inkz']=mat('inkz','#0a0812'); g['polish']=mat('polish','#1a1424'); ground_(g,z=-1.55,rx=1.22)
    grave(g,M.Translation(V((.72,1.10,-.36)))@Rm(8,'Y')@Rm(-14,'Z')@M.Scale(1.0,4),wide=.86)
    T=M.Translation(V((0.02,-.12,.10)))@Rm(-3,'Y')@M.Scale(1.07,4); K=hand(g,T,nail='polish')
    sleeve(g,T)
    bladez(g,[(-.98,-1.0,-1.50,1.1),(1.02,-1.0,-1.50,1.1),(.62,-1.15,-1.71,.9)],6)
    camera((-.02,-8,1.1),(.02,0,.33),(0,0,1),5.75)
