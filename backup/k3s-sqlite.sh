#!/usr/bin/env bash
set -euo pipefail
umask 077
: "${BACKUP_DIR:?Set an existing protected backup directory}"
: "${AGE_RECIPIENT:?Set the age public recipient}"
[[ -d "$BACKUP_DIR" ]] || { echo "Backup directory missing" >&2; exit 1; }
command -v sqlite3 >/dev/null
command -v age >/dev/null
base=/var/lib/rancher/k3s/server
[[ -f "$base/db/state.db" && -f "$base/token" ]] || { echo "SQLite datastore or token missing" >&2; exit 1; }
tmp=$(mktemp -d)
out=$(mktemp "$BACKUP_DIR/.k3s-XXXXXX")
trap 'rm -rf "$tmp"; rm -f "$out"' EXIT
sqlite3 "$base/db/state.db" ".backup '$tmp/state.db'"
mkdir "$tmp/db"
mv "$tmp/state.db" "$tmp/db/state.db"
cp "$base/token" "$tmp/token"
if [[ -f /etc/rancher/k3s/config.yaml ]]; then cp /etc/rancher/k3s/config.yaml "$tmp/config.yaml"; fi
tar -C "$tmp" -cf - . | age -r "$AGE_RECIPIENT" > "$out"
final="$BACKUP_DIR/k3s-$(date -u +%Y%m%dT%H%M%SZ)-$$.tar.age"
mv "$out" "$final"
echo "Encrypted backup created: $final"