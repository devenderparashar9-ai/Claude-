# renders every 3D scene; finished frames are skipped, so it can be restarted
PY=${PY:-python3}; cd "$(dirname "$0")"
for j in "shred.py" "drop.py" "globe.py 2" "globe.py 1" "ward.py" "blanket.py" "woman.py" "mount.py"; do nice -n 8 $PY $j 2>&1 | grep -a "Error\|Saved" | grep -v CUEW; echo "DONE $j"; done
