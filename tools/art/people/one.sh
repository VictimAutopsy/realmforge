cd "$(dirname "$0")"; T=$(date +%s); ${PY:-python3} -c "
import sys; sys.path.insert(0,'$PWD'); import cast; cast.C['$1']()" 2>&1 | grep -v "^Warn\|^Info\|Fra:" | tail -8; [ -n "$2" ] && ${PY:-python3} rend.py $1 $2 2>&1 | grep -v "Fra:\|Saved\|Time\|^$\|Warn" | tail -5; echo $1 $(( $(date +%s) - T )) s
