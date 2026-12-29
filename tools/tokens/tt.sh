# tt.sh <px> <true-render px> <samples> scenes...
cd .; SHOW=${SHOW:-${*:4}}; px=$1; bp=$2; sm=$3; shift 3; export px bp sm OMP_NUM_THREADS=2
one(){ n=$1; [ -z "$INK" ] && { timeout 100 python shot13.py $n $px 6 >log-$n 2>&1; grep -A3 Error log-$n; [ ${n:0:2} = xz ] && { timeout 200 python real.py $n $bp $sm >logb-$n 2>&1; grep -A3 Error logb-$n; }; }
 for b in 0 1; do BG=$b python styles.py manga $n 2>&1 | grep -A3 -B6 Error; done; python cut.py $n | grep -i error; python backs.py $n 2>&1 | grep -B4 Error; }
export -f one; export INK; echo $* | tr ' ' '\n' | xargs -P3 -I{} bash -c 'one {}'
python3 - <<P
import comp3,os; from PIL import Image
L='$SHOW'.split(); s=Image.new('RGB',(700*len(L),760),(122,150,92))
for i,n in enumerate(L):
    if not os.path.exists(f'full-new-{n}.png'): continue
    t=comp3.full(f'full-new-{n}.png',f'tok-new-{n}.png'); q=t.resize((700,700),Image.LANCZOS); s.paste(q,(i*700,0),q); q=t.resize((84,84),Image.LANCZOS); s.paste(q,(i*700+4,670),q)
s.save('zt.png')
P
