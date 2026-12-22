from pathlib import Path
import unittest

from shortcuts import Binding, read_bindings, rows, tomllib


CONFIG = Path(__file__).resolve().parents[2] / "modules/wayland/umbriel/config.toml"


class ShortcutsTest(unittest.TestCase):
    def test_tracked_config(self):
        source = CONFIG.read_text()
        bindings = read_bindings(source)
        self.assertEqual([b.chord for b in bindings], list(tomllib.loads(source)["keybinds"]))
        for b in bindings:
            self.assertNotEqual(b.group, "Other", b.chord)
            self.assertNotEqual(b.label, b.action, b.chord)
        lookup = {b.chord: b.action for b in bindings}
        self.assertEqual(lookup["Mod+slash"], "spawn umbriel-shortcuts")
        self.assertEqual(lookup["Mod+Shift+slash"], "cheatsheet-toggle")

    def test_comments_and_actions(self):
        source = """
        [keybinds]
        ## Help
        # "Disabled" = "unused"
        "Mod+A" = { action = "spawn echo '#1' #2" } # Show number
        'Mod+B' = { release = "release-action" }
        [layout]
        mode = "scrolling"
        """
        self.assertEqual(read_bindings(source), [
            Binding("Help", "Show number", "Mod+A", "spawn echo '#1' #2"),
            Binding("Help", "release-action", "Mod+B", "release-action"),
        ])

    def test_search(self):
        b = Binding("Display", "Night Light", "Mod+N", "spawn noctalia msg nightlight-toggle")
        for query in ["Super+n", "mod n", "dsply", "NGHT light", "noctalia", "redshift"]:
            self.assertTrue(b.matches(query), query)
        for query in ["super+h", "mod k", "move", "super shift n"]:
            self.assertFalse(b.matches(query), query)

    def test_aliases(self):
        items = [Binding("Focus", "Focus left", "Mod+" + key, "window-focus-left")
                 for key in ("H", "Left")]
        self.assertEqual(list(rows(items)), [("Focus left", ("Super", "H", "or", "←"))])
        self.assertEqual(list(rows(items[:1])), [("Focus left", ("Super", "H"))])

    def test_ranges(self):
        items = [Binding("Workspaces", "Switch", f"Mod+{i}", f"workspace-switch --index {i}")
                 for i in range(1, 10)]
        self.assertEqual(list(rows(items)), [("Switch", ("Super", "1–9"))])
        self.assertEqual(len(list(rows(items[1:]))), 8)
        self.assertEqual(list(rows(b for b in items if b.matches("super+3"))),
                         [("Switch", ("Super", "3"))])

    def test_invalid_config(self):
        for source in ["[keybinds", "keybinds = 42"]:
            with self.assertRaises(ValueError):
                read_bindings(source)
