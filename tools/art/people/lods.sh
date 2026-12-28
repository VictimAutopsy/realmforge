cd "$(dirname "$0")"; L=${*:-"minstrel youth matron lady granny dyer boy girl elder traveller guard maid farmer smith"}
echo $L | tr ' ' '\n' | xargs -P 4 -I{} bash -c 'T=$(date +%s); timeout 600 bash one.sh {} > work/{}.log 2>&1; ${PY:-python3} pack.py lod {} >> work/{}.log 2>&1; grep -h "Error\|rror:\|line\|without" work/{}.log | cut -c1-300 | tail -4; echo {} done $(( $(date +%s) - T ))'
