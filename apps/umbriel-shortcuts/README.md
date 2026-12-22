# Umbriel shortcuts

Press **Super+/** to toggle the GTK 4 viewer. Type immediately to search
by key, command, description or group. Try `super+n`, `redshift` or
`move down`. Use Ctrl+F to select the query, the arrow or page keys to
scroll and Esc to close. Super+Shift+/ still opens Umbriel's built-in list.

The Wayland module links the executable and provisions GTK 4 and PyGObject
for the system Python. To preview from the repository root without installing
or changing the active compositor config, run

```sh
apps/umbriel-shortcuts/umbriel-shortcuts --config modules/wayland/umbriel/config.toml
```

The viewer reads `$XDG_CONFIG_HOME/umbriel/config.toml` (default
`~/.config/umbriel/config.toml`) on each launch. It never executes a binding.
The config file's local `[keybinds]` table is the source. Included files and
runtime overrides are outside its scope. Use double-hash headings and a
trailing description on each quoted, single-line binding.

```toml
[keybinds]
## Apps & help
"Mod+Return" = { action = "spawn kitty", repeat = false }  # Open Kitty
```

Adjacent aliases with the same description and action share a row. Complete
workspace sequences from 1 through 9 collapse into a range. Filtering runs
before this step so individual keys remain searchable.

Run the parser and search tests with
`python3 -m unittest discover -s apps/umbriel-shortcuts` from the repository root.
