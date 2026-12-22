# dotfiles

Personal dotfiles for four kinds of machine - a headless server, a
workstation, a workstation running a bspwm-based X11 desktop, and one
running the Umbriel/Noctalia Wayland desktop - installed
via [Dotbot](https://github.com/anishathalye/dotbot) one module at a time.
A machine picks a **role**; a role is a list of **modules**; a module is
one tool's config plus the provisioning that makes it work.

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
| `desktop` | a workstation running this repo's bspwm/X11 stack | workstation + x11 |
| `wayland-desktop` | a workstation running Umbriel + Noctalia | workstation + wayland |

Roles nest (`roles/workstation` starts with `@server`). Modules outside any
role are picked per host: `./install --roles desktop,wacom`. A module can
declare what it needs (`modules/x11/requires` names `kitty` and
`cli-tools`), and a selection that leaves a requirement out is refused up
front instead of failing at a hotkey.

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
docs/              the desktop PRD and AirPods-on-Linux notes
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
- `x11` - bspwm, sxhkd, polybar (with rofi themes), picom, dunst,
  redshift, `Xresources`, the `swapescape` user unit, `lockscreen`,
  `desktop-session-log`. These stay together because sxhkd's hotkeys and
  polybar's toggle scripts reference bspwm's installed paths directly.
- `wayland` - Umbriel and Noctalia configs, tab navigation, screen
  recording and a searchable shortcut viewer on **Super+/**. Provisioning
  installs the viewer's GTK dependencies. Install the compositor and shell
  by hand. Individual links keep backups and runtime state outside the repo.
- `wacom` - one tablet's `xsetwacom` mapping; per-host.
- `herdr` - optional Herdr app config: keys, settings, two layouts, and a
  `paste-image` mod with its `herdr-paste-next` / `herdr-paste-reset`
  helpers in `~/.local/bin`. No role lists it; select it alongside one:
  `./install --roles workstation,herdr`. The helpers put text on the X11
  clipboard with `xclip`, which the `x11` module installs; on any other
  setup install `xclip` yourself.
- `obsidian` - a starter pack for new Obsidian vaults (settings, vimrc,
  folder layout, `AGENTS.md`, `Home.md`). A hand-run module: no role lists
  it; run `modules/obsidian/seed-vault <vault-path>`. Seeded vaults own
  their copy afterwards. See [the module README](modules/obsidian/README.md).

Applications:

- [`apps/umbriel-shortcuts/`](apps/umbriel-shortcuts/) - the GTK 4 shortcut
  viewer. Reads groups and descriptions from the config each time it opens.

- `apps/monitor-manager/` - the EDID-based monitor-profile system bspwmrc
  runs at login (Python, with its own tests, lockfile, and `CLAUDE.md`).
  `modules/x11/provision.sh` installs it as a `uv tool` so `monitor-manager`
  is on `PATH`; the profiles it applies stay config, in
  `modules/x11/bspwm/profiles/`.

## Per-machine values

Everything is a symlink except a handful of values that genuinely differ
per machine - a panel's DPI, redshift's location, polybar's backlight and
battery names, the wifi interface to fall back to. Those are merged by
`./install` from three layers into `~/.config/dotfiles/host.env`, later
layers winning:

1. `hosts/defaults.env` - tracked, complete
2. `hosts/<hostname>.env` - tracked, for machines it's fine to describe here
3. `~/.config/dotfiles/local.env` - untracked; the private overlay's seam

Templates (`*.tmpl`, applied with the `render:` directive in a module's
`install.conf.yaml`) substitute `${NAME}` from that file and are copied,
not linked; `bspwmrc` exports it into the desktop session for polybar's
`${env:NAME:fallback}` lookups.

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
| `~/.config/bspwm/profiles.d/*.yaml` | monitor-manager | private monitor profiles, shadowing tracked ones by name |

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

Where a distro package is new enough it is used instead of a source build:
polybar needs >= 3.7.0 (`internal/tray`) and picom >= 13, which Ubuntu
22.04 lacks and later releases may have.

## CI

`.github/workflows/ci.yml` installs the `server` role from scratch in
Ubuntu 22.04 and 24.04 containers (non-root user, `./provision.sh` +
`./install`), checks the shell and tools work, and re-runs both to prove a
converged machine is a no-op; tests `provision-lib.sh`'s sha256 refusal
and role resolution; runs the monitor-manager suite; and shellchecks every
tracked script.
