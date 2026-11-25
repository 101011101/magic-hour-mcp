#!/bin/zsh
# build.sh: rebuild the stacked branches pr/NN-slug from the branch head, one commit each.
#   STACK_WORK=<scratch folder> [STACK_SOURCE=<commit of the final tree>] [STACK_BASE=<upstream commit>] mcp-upgrade/stack/build.sh
# Needs the remote "upstream" (magichourhq/magic-hour-mcp). The last branch must equal the head (checked at the end).
set -e
D=${0:A:h}; R=$(git -C $D rev-parse --show-toplevel); W=${STACK_WORK:?set STACK_WORK to a scratch folder}
SRC=${STACK_SOURCE:-HEAD}; BASE=${STACK_BASE:-upstream/main}
mkdir -p $W; cd $R
rm -rf $W/final $W/up && mkdir -p $W/final $W/up
git archive $SRC | tar -x -C $W/final; git archive $BASE | tar -x -C $W/up
N=$(python3 -c "import sys; sys.path.insert(0,'$D'); import stack2; print(len(stack2.load('$D/spec.py')['PRS']))")
[ -d $W/wt ] && git worktree remove --force $W/wt
for b in $(git branch --list 'pr/[0-9]*' --format='%(refname:short)'); do git branch -q -D $b; done
git worktree add -q --detach $W/wt $BASE
cd $W/wt
for k in $(seq 1 $N); do
  slug=$(python3 -c "import sys; sys.path.insert(0,'$D'); import stack2; print(stack2.load('$D/spec.py')['PRS'][$k-1][0])")
  title=$(python3 -c "import sys; sys.path.insert(0,'$D'); import stack2; print(stack2.load('$D/spec.py')['PRS'][$k-1][1])")
  nn=$(printf '%02d' $k)
  git checkout -q -b pr/$nn-$slug
  python3 $D/stack2.py $D/spec.py $W/final $W/up $W/wt $k
  git add -A mcp_magichour tests pyproject.toml README.md .env.example
  trailers="Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
  # William Lin (GitHub williamlin123) is co-author of Parts 13-16 (user, 2026-11-25): git blame 70%, 79%, 3%; Part 16 is built on his question sheets
  case $slug in tool-notes|media-edit-tools|head-swap|conversation-front) trailers+=$'\n'"Co-authored-by: William Lin <225627900+williamlin123@users.noreply.github.com>";; esac
  trailers+=$'\n'"Claude-Session: https://claude.ai/code/session_01VQvpuQcDLfCt5kCFrdCjM2"
  git commit -q -m "feat: $title" -m "Part $k of $N of the video production stack." -m "$trailers"
  echo "$nn $slug $(git diff --shortstat HEAD~1 HEAD)"
done
echo "last branch vs head (empty = same):"; git -C $R diff --stat $SRC pr/$nn-$slug -- mcp_magichour tests pyproject.toml README.md .env.example ':!tests/test_checklist_grade.py' | tail -2
