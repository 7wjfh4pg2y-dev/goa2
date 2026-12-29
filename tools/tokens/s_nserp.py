from npot import *
KEY=(-4,-5,6)
def go(g): pot(g,M.Translation((.22,0,-.93))@M.Rotation(math.radians(12),4,'Y')@M.Rotation(math.radians(14),4,'X')@M.Rotation(math.radians(-14),4,'Z')@M.Scale(.60,4)); camera((0,-9,0),(0,0,0),(0,0,1),4.4)
