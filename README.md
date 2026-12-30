# dotfiles

Personal dotfiles for servers, workstations and the Umbriel/Noctalia
Wayland desktop. Choose a role to select modules. Each module supplies
configuration, provisioning or both. [Dotbot](https://github.com/anishathalye/dotbot)
links the selected configurations into your home directory.

```sh
git clone --recurse-submodules https://github.com/krishna-bala/dotfiles ~/.dotfiles
cd ~/.dotfiles
./provision.sh --roles server   # installs pinned tooling for that role
./install --roles server        # links that role's configs into $HOME
```

The selection is saved to `~/.config/dotfiles/roles`, so afterwards a bare
`./provision.sh` / `./install` re-applies it. Both are safe to re-run.
`./doctor` checks a machine against that selection without changing
anything: every link points into the checkout, rendered files exist, each
pinned tool is at or above its pin, and which overlay seams are present.

## Roles

| Role | What it is | Modules |
|---|---|---|
| `server` | a headless box reached over ssh | cli-tools bash git tmux starship nvim agents |
| `workstation` | a machine someone sits at, any desktop | server + kitty bazel node go codex |
| `wayland-desktop` | a workstation running Umbriel + Noctalia | workstation + wayland |
| `desktop` | compatibility alias for `wayland-desktop` | same as `wayland-desktop` |

Roles nest. For example, `roles/workstation` starts with `@server`.
The Wayland module requires `kitty` and `cli-tools`. Selection fails
before installation if a dependency is missing or a target is unknown.

### Moving from bspwm

With a saved `desktop` selection, the next `./install` links the Wayland
configs. Install Umbriel and Noctalia separately before switching sessions.
Back up any live configs you want to keep and compare them with `modules/wayland/`.
Use `workstation` if you manage your desktop separately.

If a saved selection explicitly names `x11`, `wacom` or `herdr`, pass
a supported role to `./provision.sh` and `./install`. The installer leaves
packages, services and links from retired modules in place. Review these
before updating the checkout. Old links and the editable monitor-manager
installation can break when their source directories disappear.

## Layout

```
install            links the selected modules' configs (dotbot, one pass per module)
provision.sh       runs the selected modules' provision.sh in role order
doctor             read-only check of links, renders, pins, and seams
roles/             server, workstation, desktop, wayland-desktop - one module
                   name per line
modules/<name>/    install.conf.yaml (dotbot links, sources relative to the module)
                   provision.sh     (pinned + sha256-verified tooling; standalone-runnable)
                   requires         (optional: modules this one cannot work without)
                   a hand-run module (obsidian) instead ships a script and
                   README, and no role lists it
hosts/             per-machine values (see below)
apps/              applications that live here but are not dotfiles
lib/               provision-lib.sh (pins, sha256, apt), roles.sh, common.sh,
                   dotbot-plugins/render.py
docs/              historical desktop PRD and AirPods-on-Linux notes
dotbot/            the Dotbot submodule
```

Modules:

- `bash`, `git`, `tmux`, `starship` - the shell. `tmux/config/` is the
  whole `~/.tmux` (tpm and the nord theme are submodules under it).
- `cli-tools` - fzf, ripgrep, fd, lsd, lazygit, jq, uv, glab; and
  `bin/clipimg`, the remote-side half of kitty's clipboard kitten.
- `nvim` - neovim plus the rust toolchain and tree-sitter CLI its config
  (a separate repo) builds with.
- `node`, `go`, `bazel` - language toolchains and completions.
- `codex` - standalone Codex CLI in `~/.local/bin`, independent of npm.
  Run `./modules/codex/provision.sh` to provision just the CLI. Shared
  instructions remain in `agents`; provider configuration stays local.
- `kitty` - the terminal emulator and its font. Client-side: not on servers.
- `agents` - shared instructions and skills exposed through `~/.agents/`,
  with `~/.codex/AGENTS.md`, `~/.claude/CLAUDE.md`, and individual
  `~/.claude/skills/` compatibility links, plus the Claude Code status-line
  script. See [agent setup](modules/agents/README.md).
- `wayland` - Umbriel and Noctalia configs, tab navigation, screen
  recording and a searchable shortcut viewer on **Super+/**. Provisioning
  installs the GTK bindings, recording and notification tools. Individual
  links keep backups and runtime state outside the repo.
- `obsidian` - a starter pack for new Obsidian vaults (settings, vimrc,
  folder layout, `AGENTS.md`, `Home.md`). A hand-run module: no role lists
  it; run `modules/obsidian/seed-vault <vault-path>`. Seeded vaults own
  their copy afterwards. See [the module README](modules/obsidian/README.md).

Applications:

- [`apps/umbriel-shortcuts/`](apps/umbriel-shortcuts/) - the GTK 4 shortcut
  viewer. Reads groups and descriptions from the config each time it opens.

## Wayland locking and laptop lids

Press **Super+Ctrl+L** to lock immediately. Noctalia locks after 10 minutes
of idle time and turns displays off after 11 minutes. Caffeine pauses
these timers.

To also ignore lid closes while Caffeine is on, enable the optional user
service after installing the Wayland role. The installer links the helper
and unit without enabling them.

```sh
systemctl --user daemon-reload
systemctl --user enable --now noctalia-lid.service
systemctl --user status noctalia-lid.service
```

With Caffeine off, systemd-logind handles the lid. To suspend on battery
and ignore lid closes on AC or while docked, check the host's logind
settings for `HandleLidSwitch=suspend`, `HandleLidSwitchExternalPower=ignore`
and `HandleLidSwitchDocked=ignore`. Dotfiles leave these settings alone.

## Noctalia plugins

Install and enable Umbriel Companion (`noctalia/umbriel-companion`) and
Umbriel Shaders (`barrulus/umbriel-shaders`) in Noctalia to use their bar
widgets. Plugin activation, shader downloads and selections stay local.
Umbriel loads `~/.config/umbriel/noctalia-shaders.toml` when present.

## Per-machine values

For manual Night Light location settings, copy
`modules/wayland/noctalia/location.toml.example` to
`~/.config/noctalia/location.toml` and edit the local copy only.

The installer still generates `~/.config/dotfiles/host.env` for overlays
and the optional `render:` directive. It reads `hosts/defaults.env`,
`hosts/<hostname>.env` and `~/.config/dotfiles/local.env` in order.
Later values override earlier ones. The desktop needs no host defaults.

## Machine-local overlay

A private overlay (a company meta-repo, say) layers on top of this repo
without forking it through untracked files each config sources last, so the
overlay wins:

| Seam | Read by | For |
|---|---|---|
| `~/.config/dotfiles/env.sh` | every bash shell, before the interactive gate | PATH, proxies, `EDITOR` - things `ssh host cmd` and cron must also see |
| `~/.bashrc.local` | interactive bash, last | prompt and shell tweaks |
| `~/.bash_aliases.local` | interactive bash, after all tool blocks | aliases and functions |
| `~/.gitconfig.local` | git, included last | identity, credential helpers, any override |
| `~/.tmux.conf.local` | tmux, before tpm loads | bindings, extra `@plugin`s |
| `~/.config/kitty.local.conf` | kitty, last | font size, theme |
| `~/.config/dotfiles/local.env` | `./install` | per-machine values (above) |
| `~/.config/noctalia/location.toml` | Noctalia | optional Night Light location |

None of these are shipped here; where absent, every reference is a no-op.
`./install` runs no `clean:` pass, so a parent meta-repo that consumes this
repo as a submodule can own that single pass without conflicts.

## Provisioning

Assumes a Debian-family distro on x86_64 (tested on Ubuntu 22.04 and
24.04): package names are apt's, and the pinned release archives are
`x86_64`/`amd64` Linux builds. Every upstream download names an exact
version and is verified against a recorded sha256; the pin is a floor, so a
newer copy installed by hand is kept and reported rather than rolled back
(`FORCE_PINS=1` restores exact pins for a run). See `CLAUDE.md` for the
policy in full.

## CI

GitHub Actions installs the `server` role in Ubuntu 22.04 and 24.04
containers and checks that a second run does no work. It also tests
checksum verification, role resolution, the saved desktop alias and
shortcut search, and runs ShellCheck on tracked shell scripts.
