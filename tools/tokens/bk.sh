cd .; export HALF; L=${*:-mside twhole msign xdeath xsmoke xr x8 xz6}
echo $L | tr ' ' '\n' | OMP_NUM_THREADS=1 xargs -P4 -I{} python backs.py {} 2>&1 | grep -v Warn | tail -20
python3 - <<'P'
import comp3; from PIL import Image
O='mside twhole marm mfizz msign xdeath xsmoke xr x8 xz6'.split(); s=Image.new('RGB',(2500,1000),(122,150,92))
import os
for i,n in enumerate(O):
    f=f'full-new-{n}.png'; f=f if os.path.exists(f) else f'full-manga-{n}.png'; t=comp3.full(f,f'tok-new-{n}.png').resize((500,500),Image.LANCZOS); s.paste(t,(i%5*500,i//5*500),t); q=t.resize((64,64),Image.LANCZOS); s.paste(q,(i%5*500,i//5*500+432),q)
s.save('znew.png')
P
