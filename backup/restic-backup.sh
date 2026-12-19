#!/usr/bin/env bash
set -euo pipefail
umask 077
# Start with a clean environment: never inherit ambient repository credentials.
if [[ ${1:-} != --clean ]]; then
  exec env -i PATH=/usr/sbin:/usr/bin:/sbin:/bin HOME=/root /usr/bin/bash "$0" --clean
fi
cfg=/etc/nodoitc/restic
fail() { echo "Restic backup configuration invalid: $1" >&2; exit 1; }
protected() {
  [[ -f "$1" && ! -L "$1" ]] || fail "missing or symlinked file"
  [[ $(stat -c %u "$1") == 0 ]] || fail "file must be root owned"
  local mode
  mode=$(stat -c %a "$1")
  (( (8#$mode & 077) == 0 )) || fail "file must not be group/world accessible"
}
[[ $(id -u) == 0 ]] || fail "root required"
[[ -d "$cfg" && ! -L "$cfg" && $(stat -c %u "$cfg") == 0 ]] || fail "invalid configuration directory"
mode=$(stat -c %a "$cfg")
(( (8#$mode & 077) == 0 )) || fail "directory must be private"
for f in repository password paths; do protected "$cfg/$f"; done
export RESTIC_REPOSITORY_FILE="$cfg/repository" RESTIC_PASSWORD_FILE="$cfg/password"
[[ -s "$cfg/repository" && -s "$cfg/password" ]] || fail "empty repository or password"
IFS= read -r repo < "$cfg/repository" || [[ -n ${repo:-} ]]
case "$repo" in
  rclone:*)
    protected "$cfg/rclone.conf"
    protected "$cfg/rclone-password"
    export RCLONE_CONFIG="$cfg/rclone.conf"
    RCLONE_CONFIG_PASS=$(cat "$cfg/rclone-password")
    [[ -n "$RCLONE_CONFIG_PASS" ]] || fail "empty rclone password"
    export RCLONE_CONFIG_PASS
    rclone config encryption check --config "$cfg/rclone.conf" >/dev/null
    ;;
  /*) ;;
  *) fail "only absolute local or rclone repositories are supported" ;;
esac
paths=()
while IFS= read -r path || [[ -n "$path" ]]; do
  [[ "$path" == /* && "$path" != / && -e "$path" ]] || fail "invalid source path"
  resolved=$(realpath -e -- "$path")
  [[ "$resolved" != / ]] || fail "root source prohibited"
  [[ "$cfg" != "$resolved" && "$cfg" != "$resolved/"* && "$resolved" != "$cfg/"* ]] || fail "credential directory overlaps source"
  if [[ "$repo" == /* ]]; then
    repo_real=$(realpath -e -- "$repo") || fail "repository missing"
    [[ "$repo_real" != "$resolved" && "$repo_real" != "$resolved/"* ]] || fail "repository inside source"
  fi
  paths+=("$resolved")
done < "$cfg/paths"
(( ${#paths[@]} > 0 )) || fail "no sources"
command -v restic >/dev/null || fail "restic missing"
restic snapshots >/dev/null
restic backup -- "${paths[@]}"