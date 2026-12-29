cd .; n=$1; px=$2; export OMP_NUM_THREADS=2
[ -z "$INK" ] && { timeout 90 python shot13.py $n $px 6 >log-$n 2>&1; grep -A3 Error log-$n; }
for b in 0 1; do BG=$b python styles.py manga $n 2>&1 | grep -A3 -B8 Error & done; wait
python cut.py $n | grep -i error; python backs.py $n 2>&1 | grep -B4 Error
python - <<P
import comp3; from PIL import Image
s=Image.new('RGB',(2000,1000),(122,150,92)); im=Image.open('full-new-$n.png').convert('RGB'); W=im.width; h=round(70/176*W); s.paste(im.crop((W//2-h,W//2-h,W//2+h,W//2+h)).resize((1000,1000),Image.LANCZOS),(0,0))
t=comp3.full('full-new-$n.png','tok-new-$n.png'); q=t.resize((760,760),Image.LANCZOS); s.paste(q,(1120,0),q); x=1010
for m in ('$n','xz6','x8','mside','xdeath','xr'): q=Image.open(f'tok-new-{m}.png').resize((160,160),Image.LANCZOS); s.paste(q,(x,820),q); x+=163
s.save('zo.png')
P
