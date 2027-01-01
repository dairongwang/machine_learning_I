#!/bin/bash
# Run each scenario in a fresh, disposable Linux verifier guest as root.
# Only the two read-only scenarios require mount support in this test fixture.
set -euo pipefail
cd /
scenario=${1:-normal}
echo "scenario=$scenario"
test ! -e /app/submission
runcheck(){
    rm -f /logs/verifier/{ctrf.json,reward-details.json}
    bash /tests/author_grader.sh
    python -I -B -S - "$@" <<'PY'
import sys,json,os
root='/logs/verifier/'
d=json.load(open(root+'reward-details.json'))
assert {'score','valid','raw'}<=set(d)
assert d['valid'] is (sys.argv[1]=='yes') and d['score']==float(sys.argv[2]) and d['raw']
assert json.load(open(root+'ctrf.json'))['results']['summary']['passed']==int(d['valid'])
assert os.stat(root).st_mode&0o077==0
if d['valid']:
    assert d['raw']==dict(correct=int(sys.argv[3]),total=40)
elif len(sys.argv)>3:
    assert sys.argv[3] in d['raw']['error'], d
assert not any(os.path.exists(root+'reward.'+s) for s in ['txt','json'])
PY
}
readonly_tree(){
    mount -o bind "$1" "$1"
    mount -o remount,bind,ro "$1" "$1"
}
if [[ "$scenario" == controls ]]; then
    echo missing
    runcheck no 0 'Missing'
    mkdir -p /app/submission/pipeline
    echo empty
    runcheck no 0 'Missing'
fi
mkdir -p /app/submission/pipeline
bash /solution/solve.sh
# Simulate the transfer into a verifier with no learning tree or reference mount.
# Only run this fixture in disposable guests with the specified folders.
chmod 700 /root
mv /app/data /root/training
mv /solution /root/fit-code
cd /app/submission
case "$scenario" in
    normal) ;;
    transfer)
        chmod 775 /app/submission
        chmod 700 pipeline
        chmod 600 pipeline/*
        chown 41001:41001 pipeline/model.py
        ;;
    private-ro)
        chmod 700 /app/submission pipeline
        chmod 600 pipeline/*
        readonly_tree /app/submission
        readonly_tree /tests
        ;;
    public-ro)
        chmod 777 /app/submission pipeline pipeline/*
        readonly_tree /app/submission
        ;;
    controls)
        echo sibling
        mkdir cache
        runcheck no 0 'Unexpected'
        rmdir cache
        echo symlink
        ln -s /tests/truth.csv pipeline/link
        runcheck no 0 'without links'
        rm pipeline/link
        echo 'hard link'
        ln pipeline/model.py pipeline/twin
        runcheck no 0 'without links'
        rm pipeline/twin
        echo 'output link'
        printf '%s\n' 'ln -s /tests/truth.csv "$2"' >pipeline/predict.sh
        runcheck no 0 'Invalid output'
        echo 'invalid label'
        printf '%s\n' 'echo X > "$2"' >pipeline/predict.sh
        runcheck no 0 'Expected exactly'
        echo 'named pipe'
        printf '%s\n' 'mkfifo "$2"' >pipeline/predict.sh
        runcheck no 0 'Invalid output'
        echo 'isolation and constant C'
        cat >pipeline/predict.sh <<'EOF'
set -eu
test "$(id -u)" != 0
test ! -r /tests/truth.csv
test ! -e /solution/solve.sh
test ! -e /app/data/labels.csv
test ! -r /logs/verifier/reward-details.json
test ! -w "$1"
for d in /app/submission /app/submission/pipeline /app/submission/pipeline/* /tmp /var/tmp /dev/shm /dev/mqueue /run/lock; do test ! -w "$d"; done
test ! -e "$HOME/last"
echo hello >"$HOME/last"
(sleep 3; echo H >"$2") &
echo C >"$2"
EOF
        chmod 777 /app/submission pipeline pipeline/*
        runcheck yes 65 26
        exit 0
        ;;
    *) exit 2 ;;
esac
runcheck yes 92.5 37
