"""Read Umbriel's local [keybinds] table. Nothing here runs an action."""

import re
from dataclasses import dataclass
from itertools import groupby

try:
    import tomllib
except ModuleNotFoundError:  # Ubuntu 22.04
    import tomli as tomllib


KEYS = {
    "Mod": "Super", "Return": "Enter", "Escape": "Esc", "Period": ".",
    "Comma": ",", "slash": "/", "backslash": "\\", "Minus": "−", "Equal": "=",
    "bracketleft": "[", "bracketright": "]", "Left": "←", "Right": "→",
    "Down": "↓", "Up": "↑", "WheelUp": "Wheel ↑", "WheelDown": "Wheel ↓",
    "XF86MonBrightnessDown": "Brightness −", "XF86MonBrightnessUp": "Brightness +",
    "XF86AudioLowerVolume": "Volume −", "XF86AudioRaiseVolume": "Volume +",
    "XF86AudioMute": "Mute", "XF86AudioPlay": "Play", "XF86AudioNext": "Next",
    "XF86AudioPrev": "Prev",
}


def pretty(chord):
    return tuple(KEYS.get(key, key) for key in chord.split("+"))


# Quoted TOML strings can themselves contain a comment marker.
STRING_OR_COMMENT = re.compile(r'''"(?:\\.|[^"\\])*"|'[^']*'|#(.*)''')


def annotations(source):
    """Read comments on single-line bindings, leaving TOML decoding to tomllib."""
    group = "Other"
    active = False
    result = {}
    for line in source.splitlines():
        line = line.strip()
        if line.startswith("["):
            active = line.split("#", 1)[0].strip() == "[keybinds]"
        elif active and line.startswith("## "):
            group = line[3:].strip()
        elif active and (match := re.match(r"""["']([^"']+)["']\s*=""", line)):
            comment = next((m[1].strip() for m in STRING_OR_COMMENT.finditer(line)
                            if m[1]), "")
            result[match[1]] = group, comment
    return result


@dataclass(frozen=True)
class Binding:
    group: str
    label: str
    chord: str
    action: str

    def matches(self, query):
        # Keep fuzzy matches within one word so unrelated action names don't
        # match across a long command. Also accept e.g. "super+n" and "mod n".
        fields = (self.label, self.group, self.chord, "+".join(pretty(self.chord)),
                  self.action)
        text = " ".join(fields).casefold()
        words = re.split(r"[\s+_-]+", text)
        for term in query.casefold().split():
            if term in {"redshift", "nightmode"} and "nightlight" in text:
                continue
            if len(term) == 1 and term.isalnum() and len(query.strip()) > 1:
                if term not in words:
                    return False
                continue
            if term in text:
                continue
            if len(term) < 3 or not any(subsequence(term, w) for w in words):
                return False
        return True


def subsequence(term, word):
    remaining = iter(word)
    return all(c in remaining for c in term)


def read_bindings(source):
    notes = annotations(source)
    bindings = []
    table = tomllib.loads(source).get("keybinds", {})
    if not isinstance(table, dict):
        raise ValueError("Expected a [keybinds] table")
    for key, value in table.items():
        if isinstance(value, dict):
            value = value.get("action") or value.get("release")
        if not isinstance(value, str) or not value:
            continue
        group, label = notes.get(key, ("Other", ""))
        bindings.append(Binding(group, label or value, key, value))
    return bindings


def rows(bindings):
    """Compact aliases and complete workspace ranges after filtering."""
    for _, items in groupby(bindings, key=lambda b: b.label):
        batch = list(items)
        first = batch[0]
        if len(batch) == 9 and all(
            b.chord == first.chord[:-1] + str(i)
            and b.action == first.action[:-1] + str(i)
            for i, b in enumerate(batch, 1)
        ):
            yield first.label, pretty(first.chord[:-1] + "1–9")
            continue
        for _, same_action in groupby(batch, key=lambda b: b.action):
            keys = [pretty(b.chord) for b in same_action]
            if len(keys) == 2 and keys[0][:-1] == keys[1][:-1]:
                yield first.label, (*keys[0], "or", keys[1][-1])
            else:
                for chord in keys:
                    yield first.label, chord
