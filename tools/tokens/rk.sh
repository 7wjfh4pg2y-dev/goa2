cd .; px=$1; shift; L=${*:-x1 x2 x3 x4 x5 x6}
one(){ timeout 80 ../blv/bin/python shot13.py $1 $px 6 >log-$1 2>&1 || echo "render $1 failed"; grep -A3 Error log-$1; ../blv/bin/python styles.py manga $1 2>&1|tail -3; }
export -f one; export px; echo $L | tr ' ' '\n' | xargs -P2 -I{} bash -c 'one {}'
python3 -c "
import comp3,os; from PIL import Image
s=Image.new('RGB',(1860,1240),(206,182,124))
for i,n in enumerate('x1 x2 x3 x4 x5 x6'.split()):
  if not os.path.exists(f'full-manga-{n}.png'): continue
  m=comp3.full(f'full-manga-{n}.png',f'tok-{n}.png'); q=m.resize((620,620),Image.LANCZOS); s.paste(q,(i%3*620,i//3*620),q); q=m.resize((90,90),Image.LANCZOS); s.paste(q,(i%3*620,i//3*620+525),q)
s.save('z.png')"
