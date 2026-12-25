#!/bin/bash
# 모양을 따지는 배선: 조건 8개를 동시에 돌리고, 다듬고(align), 검사한다. 결과 build/s1..8.json   인자: 시드당 초
cd "$(dirname "$0")/.." || exit 1
clang++ -O3 -march=native -std=c++17 route/pf.cpp -o build/pf2 || exit 1
python3 route/keep.py >/dev/null && python3 route/manual.py >/dev/null && python3 route/pf.py in build/pf_in.txt || exit 1
one(){ DC=$3 ./build/pf2 build/pf_in.txt build/sf_$1.json $1 400 $T $2 > build/sf_$1.log 2>&1; { echo "== $1 비아값 $2 대각 $3 | $(tail -1 build/sf_$1.log)"; python3 route/pf.py out build/sf_$1.json build/q$1.json | cut -c1-200; grep -q '남음 0 ' build/sf_$1.log && timeout 40 python3 route/align.py build/q$1.json build/s$1.json | grep -E "요약|마지막|끝:" | cut -c1-200 && python3 route/check.py build/s$1.json | grep -v 동박 | cut -c1-200; } > build/ss_$1.txt 2>&1; }
T=${1:-20}; i=0
P=("30 2.02" "30 2.3" "40 2.02" "40 2.3" "30 2.15" "25 2.3" "35 2.02" "50 2.15"); for c in "${P[@]}"; do i=$((i+1)); one $i $c & done; wait; cat build/ss_?.txt
