#!/usr/bin/env bash
# Umbriel and Noctalia are installed by hand. The shortcuts viewer uses
# the system interpreter so it can load the distro's GTK bindings.
set -euo pipefail

MODULE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../../lib/provision-lib.sh
. "$MODULE_DIR/../../lib/provision-lib.sh"

require_not_root
# screenrec uses pgrep/pkill, notify-send and the Wayland capture tools.
pkg_ensure procps libnotify-bin wf-recorder slurp
pkg_ensure python3-gi gir1.2-gtk-4.0
if ! /usr/bin/python3 -c 'import tomllib' 2>/dev/null; then
  pkg_ensure python3-tomli
fi
