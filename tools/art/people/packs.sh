cd "$(dirname "$0")"; echo ${*} | tr ' ' '\n' | xargs -P 4 -I{} bash -c '${PY:-python3} pack.py lod {} 2>&1 | tail -1'
