# CLAUDE.md

Guidance for working on this repository.

## What this repo is

Personal dotfiles installed via Dotbot, organised as modules (one tool's
config plus its provisioning) selected by roles (`server`, `workstation`,
`desktop`, `wayland-desktop`). `./install --roles <role>` and `./provision.sh --roles <role>`
are the entry points; the selection is saved so later runs need no flags,
and `./doctor` checks a machine against it read-only.

Do not confuse `modules/agents/AGENTS.md` (the file this repo symlinks to
`~/.claude/CLAUDE.md` and `~/.codex/AGENTS.md` on install - user-level agent
guidance) with this file (guidance for editing this repo).

## Layout

- `roles/<name>` - one module per line; `@other` pulls in another role.
- `modules/<name>/` - `install.conf.yaml` (dotbot, sources relative to the
  module), `provision.sh` (standalone-runnable, sources
  `lib/provision-lib.sh`), optional `requires`. A module whose whole
  directory is linked (`tmux`, `kitty`) keeps its config under `config/` so
  the manifest and provisioning don't land in `$HOME`. A hand-run module
  (`obsidian`) has neither file: it ships a script the owner runs directly,
  plus a README, and no role lists it.
- `modules/wayland/` - the Umbriel compositor and Noctalia shell configs
  plus tab navigation and recording helpers. The `wayland-desktop` role
  links individual files so backups and Noctalia runtime state stay out
  of the repo. Umbriel and Noctalia are installed by hand.
- `apps/umbriel-shortcuts/` - a GTK 4 viewer for the annotated Umbriel
  keybindings. The Wayland module links its executable and provisions
  its distro dependencies.
  Keep applications with their own tests in `apps/`.
- `roles/desktop` aliases `wayland-desktop` for saved selections.
- `hosts/` - per-machine values; `lib/` - shared shell helpers and the
  dotbot `render` plugin; `docs/` - the desktop PRD and notes.
- See `README.md` for the module-by-module breakdown.

## Architecture

- `lib/roles.sh` resolves roles to an ordered, de-duplicated module list
  and refuses a selection that violates a module's `requires`. `install`
  runs dotbot once per module (`-d modules/<m>`) with `lib/dotbot-plugins`
  loaded; `provision.sh` runs each module's `provision.sh` in role order.
  When adding a config file, add it to the module it belongs to; when
  adding a tool, add a module (or extend the one whose config assumes it)
  and list it in the roles that need it. Order within a role matters only
  for provisioning; `cli-tools` goes first because it installs curl.
- Configs are symlinked. The optional `render:` directive substitutes
  `${NAME}` in templates using `~/.config/dotfiles/host.env`, generated
  from `hosts/defaults.env`, `hosts/<hostname>.env` and the untracked
  `~/.config/dotfiles/local.env`. Unknown names are errors.
- `pkg_ensure` in `lib/provision-lib.sh` installs missing distro packages
  and refreshes the index only on first need. A converged machine touches
  neither apt nor sudo. Supported platforms are Debian family, x86_64.
- The tmux plugins (tpm, nord-tmux) and dotbot are git submodules, all anonymous-HTTPS so this repo clones without credentials.
- CI installs the `server` role from scratch in Ubuntu 22.04 and 24.04
  containers and asserts a second run is a no-op (only `[skip]`/`[note]`
  lines in `provision.log`). A module step that prints anything else when
  already satisfied breaks that check - use `skip`/`note`, and put a
  presence check in front of every install. `./doctor` finds a module's
  pins by grepping its provision.sh for `pin_satisfied <cmd> "$VAR"`, so
  keep that spelling for pinned tools.

## Supply-chain / version-pinning policy

Every tool fetched from an upstream release - nvm, uv, glab, lazygit,
starship, fzf, lsd, kitty, neovim, go, codex and the JetBrainsMono Nerd
Font - names an exact version and is verified against a recorded sha256
before installation. Pins live in the module that installs the tool,
except for uv and the font, which live in `lib/provision-lib.sh`.

A pin is a floor, not an equality. It is the version a fresh machine gets
and the minimum these configs are known to work with; an installed copy at
or above it is left alone, and one that is newer - updated by hand between
runs - is reported and kept rather than rolled back. Re-provisioning is not
supposed to undo a deliberate update, and that note is the cue to raise the
floor once the newer version has proven itself. Older, missing, or
unparseable installs the pin. `FORCE_PINS=1 ./provision.sh` restores
exact-pin behaviour for a run, which is how a pin gets walked backwards
after a bad release. The trade is that machines no longer converge on
identical binaries; the guarantee kept is that nothing is ever fetched
unpinned or unverified.

Raising a pin is a deliberate, reviewed change: update the version variable
and its sha256 (from the upstream release's published checksums where they
exist; kitty publishes only detached .sig signatures and neovim publishes
none, so their hashes are computed from the reviewed download), review the
upstream diff, then re-run the module's `provision.sh`. The rust
toolchain is pinned the same way (verified rustup-init, pinned toolchain
version), and the tree-sitter CLI is built from source at a pinned version
with it - upstream prebuilts target glibc 2.39 and won't run on 22.04;
cargo verifies every crate against the crates.io registry checksums. The
exceptions are tools from distro apt repositories and Node, which tracks
the current LTS. protonvpn-app remains deliberately unprovisioned.

## Commits

Use scoped commits (`<scope>: <description>`, e.g. `kitty: ...`, `wayland:
...`), not conventional-commit prefixes. No `Co-Authored-By` trailers.

Agents commit here only when the owner asks, and never from a machine whose
git identity is not on the `identity-guard.sh` allowlist (a work machine, for
example). The pre-commit hook refuses those commits by design. On such a
machine, leave the changes uncommitted, name the worktree and branch in your
report, and let the owner commit under their own identity. Do not get around
the hook with `--no-verify`, `git -c core.hooksPath=`, or by changing
`user.email` to pass it.

## Machine-local overlay seams

Each config sources an untracked sidecar **last**, behind an existence
guard, so a private overlay repo can override anything without modifying a
tracked file: `~/.config/dotfiles/env.sh` (every bash shell, before the
interactive gate - the one place for env that non-interactive shells must
see), `~/.bashrc.local`, `~/.bash_aliases.local`, `~/.gitconfig.local`
(included at the bottom of gitconfig, so it can override any key),
`~/.tmux.conf.local`, `~/.config/kitty.local.conf` (outside the symlinked
kitty dir), `~/.config/dotfiles/local.env` (per-machine values), and
`~/.config/noctalia/location.toml` (optional Night Light coordinates).
Never add a `*.local` file, private override or personal location to this
public repo.

`modules/git/hooks/` guards this repo's own history: `./install` points
this clone's `core.hooksPath` at it (repo-local - no other repo on the
machine is affected), and the hooks then refuse any commit or push whose
committer is outside the allowlist (personal, Claude Code and Codex Cloud).
The allowlist in `identity-guard.sh` is deliberately hard-coded and closed;
never add a work or otherwise private address to it - this repo is public,
so anything written there is published.
