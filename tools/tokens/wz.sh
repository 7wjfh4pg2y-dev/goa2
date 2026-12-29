cd .; px=$1; bp=$2; sm=$3; shift 3; L=${*:-xz1 xz2 xz3}
one(){ n=$1; timeout 80 ../blv/bin/python shot13.py $n $px 6 >log-$n 2>&1; grep -A3 Error log-$n; if [ $bp != 0 ]; then timeout 300 ../blv/bin/python real.py $n $bp $sm >logb-$n 2>&1 || echo beauty $n failed; grep -A3 Error logb-$n; fi; ../blv/bin/python styles.py manga $n 2>&1|tail -3; }
export -f one; export px bp sm; echo $L | tr ' ' '\n' | xargs -P2 -I{} bash -c 'one {}'
