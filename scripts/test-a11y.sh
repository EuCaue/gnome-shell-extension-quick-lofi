#!/usr/bin/env bash
# Runs the AT-SPI pytest suite on each GNOME version, one container at a time.
# Usage: test-a11y.sh [major...]
set -uo pipefail
dir="$(dirname "${BASH_SOURCE[0]}")"
source "$dir/shell-lib.sh"
source "$dir/shell-session.sh"

trap session_stop EXIT
(cd "$QL_ROOT" && npm run --silent build:dev >/dev/null) || { echo "build failed" >&2; exit 1; }

# Screenshots are written by the Shell, not by this script; a missing one only warns.
a11y_screenshot() {
  local name="$1"
  session_exec gdbus call --session --timeout 20 \
    --dest org.gnome.Shell.Screenshot --object-path /org/gnome/Shell/Screenshot \
    --method org.gnome.Shell.Screenshot.Screenshot false false "$WORK/$name" \
    >>"$WORK/screenshot.log" 2>&1
  [[ -s "$WORK/$name" ]] || echo "  ! $name is empty, see screenshot.log"
}

declare -A summary
for v in $(versions_from_args "$@"); do
  echo "GNOME $v (AT-SPI)"
  bash "$dir/shell-image.sh" "$v" >/dev/null || { summary[$v]='image build failed'; continue; }
  rm -rf "${QL_OUT:?}/a11y-$v"
  if ! session_prepare "$v" "$QL_OUT/a11y-$v" -v "$QL_ROOT/tests-a11y:/srv/tests-a11y:ro"; then
    summary[$v]='session did not start'
    session_stop
    continue
  fi
  # Only the a11y suite seeds a default radio; shell-test.sh must still prove the click.
  session_exec gsettings --schemadir "$WORK/data/gnome-shell/extensions/$QL_UUID/schemas" \
    set org.gnome.shell.extensions.quick-lofi default-radio "'ta'" || { summary[$v]='seed failed'; session_stop; continue; }
  A11Y=$(session_a11y_address) || { summary[$v]='a11y bus failed'; session_stop; continue; }
  if ! session_launch --wayland --headless --unsafe-mode --virtual-monitor 1280x800; then
    summary[$v]="shell did not start (see $QL_OUT/a11y-$v/shell.log)"
    session_stop
    continue
  fi
  session_exec gnome-extensions prefs "$QL_UUID" >/dev/null 2>&1 || true
  a11y_screenshot a11y-prefs.png
  if session_exec --env=QL_UUID="$QL_UUID" \
      --env=QL_SCHEMA_DIR="$WORK/data/gnome-shell/extensions/$QL_UUID/schemas" \
      --env=AT_SPI_BUS_ADDRESS="$A11Y" \
      python3 -m pytest -q -p no:cacheprovider -W ignore::DeprecationWarning /srv/tests-a11y; then
    summary[$v]='pass'
  else
    summary[$v]='FAIL'
  fi
  a11y_screenshot a11y-after.png
  session_stop
  [[ -z "$("$QL_ENGINE" ps -q --filter ancestor="$(image_for "$v")")" ]] || { echo "container leaked" >&2; exit 2; }
done

echo
rc=0
for v in $(versions_from_args "$@"); do
  printf '%-4s %s\n' "$v" "${summary[$v]}"
  [[ "${summary[$v]}" == pass ]] || rc=1
done
exit $rc
