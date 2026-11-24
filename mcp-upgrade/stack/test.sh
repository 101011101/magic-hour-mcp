#!/bin/zsh
# test.sh JOB K1 K2 ...: upstream's CI test steps on each stacked branch, in worktree $STACK_WORK/t<JOB>.
#   STACK_WORK=<scratch folder> STACK_WEB=<built static/project-result folder> mcp-upgrade/stack/test.sh 1 1 2 3
# Python: $STACK_WORK/venv (uv venv -p 3.12; uv pip install -r pyproject.toml pyflakes). Logs: $STACK_WORK/logs/NN.*.txt
D=${0:A:h}; R=$(git -C $D rev-parse --show-toplevel); W=${STACK_WORK:?}; WEB=${STACK_WEB:?}
job=$1; shift
T=$W/t$job; cd $R
[ -d $T ] || git worktree add -q --detach $T upstream/main
mkdir -p $W/logs
for k in "$@"; do
  nn=$(printf '%02d' $k); b=$(git branch --list "pr/$nn-*" --format='%(refname:short)')
  cd $T && git checkout -q --detach $b && git clean -qfdx
  rm -rf mcp_magichour/static/project-result; mkdir -p mcp_magichour/static; cp -R $WEB mcp_magichour/static/project-result
  $W/venv/bin/python -m unittest discover -s tests > $W/logs/$nn.full.txt 2>&1
  $W/venv/bin/python -m unittest discover -s scripts -p 'test_*.py' > $W/logs/$nn.scripts.txt 2>&1
  echo "$nn tests: $(grep -E '^(OK|FAILED)' $W/logs/$nn.full.txt | tail -1) $(grep '^Ran' $W/logs/$nn.full.txt)  scripts: $(tail -1 $W/logs/$nn.scripts.txt)"
  rm -rf $W/nc && mkdir -p $W/nc && git -C $R archive $b | tar -x -C $W/nc
  echo "$nn names: $($W/venv/bin/python $D/names_check.py $W/nc | sed "s|$W/nc/||" | head -5)"
done
