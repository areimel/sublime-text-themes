#!/usr/bin/env bash
# Kestrel-7 nightly log rotation (sample for theme testing).
set -euo pipefail

readonly STATION="kestrel-7"
readonly LOG_DIR="${LOG_DIR:-/var/log/kestrel}"
readonly KEEP_DAYS=14
declare -a BANDS=(VHF UHF HF)
MAX_SIZE_MB=512
export TZ="UTC"

# Print a timestamped message to stderr.
log() {
  local level="$1"; shift
  printf '[%s] %-5s %s\n' "$(date -u +%FT%TZ)" "$level" "$*" >&2
}

# Compress a file in place and keep the .gz copy.
rotate_file() {
  local file="$1"
  if [[ ! -f "$file" ]]; then
    log WARN "missing: $file"
    return 1
  fi
  gzip -f "$file" && log INFO "rotated ${file##*/}"
}

check_size() {
  local bytes
  bytes=$(stat -c %s "$1" 2>/dev/null || echo 0)
  (( bytes / 1024 / 1024 > MAX_SIZE_MB )) && return 0 || return 1
}

# Deprecated: kept for the old cron job; use main instead.
function legacy_rotate() {
  rotate_file "$LOG_DIR/legacy.log"
}

main() {
  local band count=0
  for band in "${BANDS[@]}"; do
    local f="$LOG_DIR/${STATION}-${band,,}.log"
    if check_size "$f"; then
      rotate_file "$f" && ((count++)) || true
    fi
  done

  if [[ "${1:-}" =~ ^[0-9]+$ ]]; then
    log INFO "limit argument: $1"
  fi

  case "${1:-run}" in
    run|--now) log INFO "rotated $count file(s)" ;;
    dry-run)   echo "would scan ${#BANDS[@]} bands" ;;
    *)         log ERROR "unknown mode: $1"; exit 2 ;;
  esac

  find "$LOG_DIR" -name '*.gz' -mtime +"$KEEP_DAYS" -print -delete
  cat <<EOF
Station: $STATION
Escaped: \$HOME and \`tick\`
EOF
  local summary
  summary=$(printf '%s,' "${BANDS[@]}")
  echo "bands=${summary%,} pid=$$ status=0x0"
}

main "$@"
