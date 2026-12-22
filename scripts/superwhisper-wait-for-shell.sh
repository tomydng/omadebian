#!/usr/bin/env bash
# Avoid binding the fallback Shift+Escape before the GNOME extension loads.
# A bounded wait leaves dictation usable if the extension is unavailable.
set -euo pipefail

[[ "${XDG_CURRENT_DESKTOP:-}" == *GNOME* ]] || exit 0
for ((attempt = 0; attempt < 30; attempt++)); do
  if /usr/bin/gdbus call --session --timeout 1 \
      --dest com.superwhisper.ShellOverlay \
      --object-path /com/superwhisper/Hold \
      --method org.freedesktop.DBus.Properties.Get \
      com.superwhisper.Hold Version 2>/dev/null \
      | grep -qE 'uint32 ([2-9]|[1-9][0-9]+)>'; then
    exit 0
  fi
  sleep 1
done
echo "Superwhisper: Shell extension unavailable after 30s; using portal fallback." >&2
