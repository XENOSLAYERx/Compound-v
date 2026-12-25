#!/bin/bash
# Plays the add-on on a Bedrock Dedicated Server with simulated players, five groups at once.
# Usage: tools/bds_test.sh <server dir> [group...]   Groups: lab fight street car world. First run tools/world.py, which builds the city they use.
set -u; R=$(cd "$(dirname "$0")/.." && pwd); SRV=${1:-${BDS_DIR:?server directory}}; shift || true; G=("$@"); [ ${#G[@]} -eq 0 ] && G=(lab fight street car world); i=0; P=()
T=$(mktemp -d); for g in "${G[@]}"; do (cd "$R" && timeout 110 python3 tools/bds.py "$SRV" --world "hh_t_$g" --from hh_city --test "$g" --port $((19200 + i * 4)) --seconds 90 > "$T/$g" 2>&1) & P+=($!); i=$((i + 1)); sleep 2.5; done; wait "${P[@]}"
for g in "${G[@]}"; do echo "== $g"; grep -E "HHTEST|ERROR|rror:" "$T/$g" | sed -E 's/^\[[^]]*\] ?(\[Scripting\] ?)?//' | cut -c1-420; done; F=$(cat "$T"/* | grep -cE "HHTEST FAIL|ERROR"); D=$(cat "$T"/* | grep -c "HHTEST DONE"); echo "$F failures, $D of ${#G[@]} groups finished"; rm -r "$T"; [ "$F" = 0 ] && [ "$D" = ${#G[@]} ]
