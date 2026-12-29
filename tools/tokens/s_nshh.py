from npot import *
KEY=(-4,-5,6)
def go(g): pot(g,M.Translation((0,0,-1.42))@M.Rotation(math.radians(-10),4,'Y')@M.Rotation(math.radians(12),4,'X')@M.Scale(.50,4)); camera((0,-9,0),(0,0,0),(0,0,1),4.4)
