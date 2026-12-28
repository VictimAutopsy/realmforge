cd "$(dirname "$0")"; L=${*:-"guard maid farmer smith elder traveller minstrel youth matron lady granny dyer boy girl"}
echo $L | tr ' ' '\n' | xargs -P 4 -I{} bash -c 'timeout 700 bash one.sh {} 5,12/2,6 > work/{}.log 2>&1; grep -h "pieces\|Error\|rror:\|line\| s$" work/{}.log | cut -c1-300 | tail -5'
