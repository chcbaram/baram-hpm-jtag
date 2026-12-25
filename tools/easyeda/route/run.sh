#!/bin/bash
# 고정 동박 -> 배선기(시드 8개 동시) -> 검사(동시). 인자: 시드당 초
cd "$(dirname "$0")/.." || exit 1
[ -x build/pf2 ] && [ build/pf2 -nt route/pf.cpp ] || clang++ -O3 -march=native -std=c++17 route/pf.cpp -o build/pf2
python3 route/keep.py >/dev/null && python3 route/manual.py && python3 route/pf.py in build/pf_in.txt || exit 1
fix(){ # 떨어진 GND 조각을 본체에 잇고 다시 검사
 PRE=build/r$1.json python3 route/pf.py in build/fx_$1.txt >/dev/null && ./build/pf2 build/fx_$1.txt build/fx_$1.json $1 60 6 12 > build/fx_$1.log 2>&1 && PRE=build/r$1.json python3 route/pf.py out build/fx_$1.json build/r$1.json; echo "GND 보강: $(tail -1 build/fx_$1.log)"; python3 route/check.py build/r$1.json | tail -3 | cut -c1-260; }
one(){ ./build/pf2 build/pf_in.txt build/pf_$1.json $1 400 $2 12 > build/pf_$1.log 2>&1; 
 { python3 route/pf.py out build/pf_$1.json build/r$1.json | cut -c1-400; tail -1 build/pf_$1.log; grep -o "막힘 unit.*" build/pf_$1.log | sort | uniq -c | sort -rn | head -3; python3 route/check.py build/r$1.json | tail -${3:-3} | cut -c1-260; grep -q '남음 0 ' build/pf_$1.log && fix $1; } > build/sum_$1.txt; }
for s in 1 2 3 4 5 6 7 8; do one $s "${1:-25}" "$2" & done; wait; cat build/sum_?.txt
