import sys,importlib; from nat import *
n=sys.argv[1]; px=int(sys.argv[2]); sm=int(sys.argv[3]); reset(); g=nm_(); m=importlib.import_module('s_'+n); m.go(g); passes('./'+f'p-{n}.exr',m.KEY,px,sm)
