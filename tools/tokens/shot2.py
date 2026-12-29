import sys,importlib; from tur import *; from model import flame
n=sys.argv[1]; px=int(sys.argv[2]); sm=int(sys.argv[3]); reset(); g=tmats(); m=importlib.import_module('s_'+n); m.flame=flame; m.go(g); passes('./'+f'p-{n}.exr',m.KEY,px,sm)
