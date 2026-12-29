import sys; from model import *
n=sys.argv[1]; px=int(sys.argv[2]) if len(sys.argv)>2 else 520; sm=int(sys.argv[3]) if len(sys.argv)>3 else 32
reset(); g=mats()
import importlib; mod=importlib.import_module('s_'+n); mod.go(g); passes(f'./p-{n}.exr',mod.KEY,px,sm)
