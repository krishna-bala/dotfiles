#!/usr/bin/env bash
#
# codex/provision.sh - the standalone Codex CLI, pinned (floor) + sha256 on
# its installer. The installer unpacks the release under
# ~/.codex/packages/standalone and links ~/.local/bin/codex to it.

set -euo pipefail

MODULE_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
# shellcheck source=../../lib/provision-lib.sh
. "$MODULE_DIR/../../lib/provision-lib.sh"

require_not_root
require_supported_platform

CODEX_VERSION="0.177.4"
CODEX_INSTALL_SHA256="a1b306ce2341477eb7d1394055936020e2e1e2889ef02381b2265b57b37b991d"

LAUNCHER="$HOME/.local/bin/codex"

# Use the standalone launcher even when npm also provides a codex command.
export PATH="$HOME/.local/bin:$PATH"
log "Codex CLI $CODEX_VERSION (standalone)"
if [[ ! "$LAUNCHER" -ef "${CODEX_HOME:-$HOME/.codex}/packages/standalone/current/bin/codex" ]] ||
  ! pin_satisfied codex "$CODEX_VERSION"; then
  # The installer appends a PATH block to the shell profile - the
  # repo-symlinked ~/.bashrc - when another codex (npm's) is the one PATH
  # resolves, and has no switch for that. A placeholder at the launcher path
  # makes it resolve its own target instead; it then replaces the placeholder
  # with the real link. Removed again if the install dies first.
  if [ ! -x "$LAUNCHER" ]; then
    mkdir -p "$HOME/.local/bin"
    rm -f "$LAUNCHER"
    printf '#!/bin/sh\necho "codex: install did not finish" >&2\nexit 1\n' >"$LAUNCHER"
    chmod +x "$LAUNCHER"
    trap '[ -L "$LAUNCHER" ] || rm -f "$LAUNCHER"' EXIT
  fi
  CODEX_RELEASE="$CODEX_VERSION" CODEX_NON_INTERACTIVE=1 run_verified_installer \
    "https://releases.openai.com/codex/releases/$CODEX_VERSION/install.sh" \
    "$CODEX_INSTALL_SHA256"
  at_pinned_version codex "$CODEX_VERSION" || die "Codex installation did not match the pin"
fi
