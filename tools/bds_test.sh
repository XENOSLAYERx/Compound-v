#!/bin/bash
# Plays the add-on on a Bedrock Dedicated Server with simulated players, five groups at a time.
# Usage: tools/bds_test.sh <server dir> [group...]   Groups: lab fight street car world powers1 powers2 powers3 serum heroes robbery fire hunt film. First run tools/world.py, which builds the city they use.
set -u; R=$(cd "$(dirname "$0")/.." && pwd); SRV=${1:-${BDS_DIR:?server directory}}; shift || true; G=("$@"); [ ${#G[@]} -eq 0 ] && G=(powers1 powers2 powers3 lab serum heroes robbery fire hunt film fight street car world); i=0
T=$(mktemp -d); export R SRV T
one() { cd "$R" && timeout 130 python3 tools/bds.py "$SRV" --world "hh_t_$1" --from hh_city --test "$1" --port $((19200 + $2 * 4)) --seconds 105 > "$T/$1" 2>&1; }; export -f one
for g in "${G[@]}"; do echo "$g $i"; i=$((i + 1)); done | xargs -P "${JOBS:-5}" -L 1 bash -c 'one "$0" "$1"'
for g in "${G[@]}"; do echo "== $g"; grep -E "HHTEST|ERROR|rror:|FAULT" "$T/$g" | sed -E 's/^\[[^]]*\] ?(\[Scripting\] ?)?//' | cut -c1-900; done; F=$(cat "$T"/* | grep -cE "HHTEST FAIL|ERROR|HH FAULT"); D=$(cat "$T"/* | grep -c "HHTEST DONE"); echo "$F failures, $D of ${#G[@]} groups finished"; rm -r "$T"; [ "$F" = 0 ] && [ "$D" = ${#G[@]} ]
