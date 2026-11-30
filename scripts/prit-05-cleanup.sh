#!/usr/bin/env bash
# Step 5 of /prit: delete the merged branch (remote and local), update the default branch, list other stale branches.
#
# Run me when: step 4 of /prit merged the PR, or the user asks to remove obsolete branches.
#
# Usage: prit-05-cleanup.sh [--remove-worktree] [--also <branch>]...
#   Two modes. The mode depends on the branch you are on.
#   On a merged branch (after step 4): delete the merged branch on the remote. In the main work tree,
#     switch to the default branch, pull it, and delete the local branch. In a linked work tree, stop
#     before removing the work tree and say how to finish.
#   On the default branch (prune mode): pull the default branch, delete the branches named by --also,
#     and list the other finished branches. With no --also, it only lists.
#   --remove-worktree   in a linked work tree, remove it (never forced), then delete the local branch.
#                       Use this only after the user agrees.
#   --also <branch>     also delete this finished branch, local and remote. Use this only for branches
#                       that the user confirmed from the list this script prints.
# A branch is deleted only if it is finished: no PR is open, and each copy is the head commit of a merged
# PR, or is already inside the default branch. A copy with newer commits is kept. A squash merge leaves the
# branch "unmerged" for Git, so the script checks the PR on the host and then uses git branch -D.
# A local branch that is checked out in another work tree is never deleted (its remote copy can be).
set -euo pipefail
here=$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)
# shellcheck source=prit-lib.sh
. "$here/prit-lib.sh"

remove_wt=0
also=()
while [ "$#" -gt 0 ]; do
  case "$1" in
    --remove-worktree) remove_wt=1 ;;
    --also)
      [ "$#" -ge 2 ] || die "--also needs a branch name"
      also+=("$2")
      shift
      ;;
    *) die "unknown option: $1" ;;
  esac
  shift
done

in_repo
need_gh
git fetch --quiet --prune origin || die "git fetch failed"
def=$(default_branch)

# Delete a finished branch (remote and local). See branch_is_done in prit-lib.sh.
delete_merged_branch() {
  local b=$1 rootdir=$2 p
  [ "$b" != "$def" ] || die "refusing to delete the default branch '$def'"
  branch_is_done "$b" "$def" || die "branch '$b' is not finished (open PR, no merged PR at its tip, or newer commits). Not deleting."
  if git show-ref --verify --quiet "refs/remotes/origin/$b"; then
    git push origin --delete "$b"
  fi
  if git show-ref --verify --quiet "refs/heads/$b"; then
    p=$(branch_checkout_path "$b")
    if [ -n "$p" ]; then
      echo "NOTE: local branch '$b' is checked out in $p. Not deleted."
    else
      git -C "$rootdir" branch -D "$b"
    fi
  fi
}

branch=$(current_branch)
prune_only=0
if [ "$branch" = "$def" ]; then
  prune_only=1
  [ "$remove_wt" -eq 0 ] || die "--remove-worktree only applies on a merged branch"
  if [ -z "$(git status --porcelain)" ]; then
    git pull --ff-only --quiet origin "$def" || die "cannot fast-forward '$def'"
  else
    echo "NOTE: the tree is dirty. '$def' is not updated."
  fi
  echo "prune mode: on the default branch '$def'."
else
  [ -n "$(merged_pr_number "$branch")" ] || die "branch '$branch' has no merged PR. Run prit-04-merge.sh first."
  [ -z "$(git status --porcelain)" ] || die "the tree is dirty. Resolve the files first."
fi

if [ "$prune_only" -eq 1 ]; then
  :
elif is_linked_worktree; then
  wt=$(git rev-parse --show-toplevel)
  primary=$(primary_worktree)
  branch_is_done "$branch" "$def" || die "branch '$branch' is not finished (open PR, no merged PR at its tip, or newer commits). Not deleting."
  if git show-ref --verify --quiet "refs/remotes/origin/$branch"; then
    git push origin --delete "$branch"
  fi
  if [ "$(git -C "$primary" symbolic-ref --quiet --short HEAD || true)" = "$def" ]; then
    git -C "$primary" pull --ff-only --quiet origin "$def"
  else
    echo "NOTE: the main work tree ($primary) is not on '$def'. Not updated."
  fi
  if [ "$remove_wt" -eq 1 ]; then
    cd "$primary"
    git worktree remove "$wt"
    git branch -D "$branch"
    echo "cleanup: removed work tree $wt and branch $branch. Your shell may still be in the removed folder: cd $primary"
  else
    echo "LINKED WORK TREE: $wt"
    echo "The remote branch is deleted. To finish, ask the user, then run: prit-05-cleanup.sh --remove-worktree"
    echo "(or by hand: git -C $primary worktree remove $wt && git -C $primary branch -D $branch)"
  fi
else
  root=$(git rev-parse --show-toplevel)
  git checkout "$def"
  git pull --ff-only --quiet origin "$def"
  delete_merged_branch "$branch" "$root"
  echo "cleanup: deleted $branch (remote and local). Now on $def."
fi

# Extra branches the user confirmed.
for b in ${also[@]+"${also[@]}"}; do
  delete_merged_branch "$b" "$(primary_worktree)"
  echo "cleanup: deleted $b"
done

# List other finished branches for the user to decide on. Nothing is deleted here.
echo "-- finished branch candidates (ask the user; delete only with --also <branch>):"
found=0
names=$({
  git for-each-ref --format='%(refname:short)' refs/heads
  git for-each-ref --format='%(refname:short)' refs/remotes/origin | sed 's#^origin/##'
} | sort -u)
while read -r b; do
  [ -n "$b" ] || continue
  case "$b" in HEAD | origin) continue ;; esac
  [ "$b" != "$def" ] || continue
  [ "$b" != "$(git symbolic-ref --quiet --short HEAD || true)" ] || continue
  branch_is_done "$b" "$def" || continue
  where=""
  git show-ref --verify --quiet "refs/remotes/origin/$b" && where="remote"
  if git show-ref --verify --quiet "refs/heads/$b"; then where="${where:+$where, }local"; fi
  p=$(branch_checkout_path "$b")
  echo "   $b ($where)${p:+ - local copy is checked out in $p}"
  found=1
done <<<"$names"
[ "$found" -eq 1 ] || echo "   none"
