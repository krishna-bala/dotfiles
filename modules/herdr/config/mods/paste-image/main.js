// Paste the newest screenshot into the focused terminal as a numbered image
// reference, e.g. "[Image #3] /tmp/herdr-paste-3.png". The text goes through the
// clipboard as plain text and is pasted without pressing Enter.
//
// Runs on the "paste-image.paste" command. keys.json binds no key to it: Ctrl+V
// there is Herdr's native terminal.paste_image. The numbering comes from
// herdr-paste-next (linked into ~/.local/bin by the Herdr dotfiles module).

import { View, div } from "gpui-kit";
import { exec, focused, nextCommand, run, notify } from "herdr";

export default class PasteImage extends View {
  init(_props, cx) {
    cx.spawn(async (cx) => {
      for (;;) {
        const c = await nextCommand();
        if (c === "paste") {
          await this.paste();
        }
        cx.notify();
      }
    });
  }

  fail(step, detail) {
    notify({ title: "paste-image failed", body: `${step}: ${detail}`, level: "error" });
  }

  async paste() {
    const f = focused();
    if (!f?.terminal) {
      this.fail("focus", `no focused terminal (focused=${JSON.stringify(f)})`);
      return;
    }
    const next = await exec("herdr-paste-next", [], { timeout: 10000 });
    if (next.code !== 0) {
      this.fail("herdr-paste-next", `code ${next.code}: ${next.stderr.trim()}`);
      return;
    }
    const text = next.stdout.trim();
    const copy = await exec("sh", ["-c", "printf '%s' \"$1\" | xclip -selection clipboard -i", "sh", text], { timeout: 5000 });
    if (copy.code !== 0) {
      this.fail("clipboard", `code ${copy.code}: ${copy.stderr.trim()}`);
      return;
    }
    try {
      await run("terminal.paste");
    } catch (e) {
      this.fail("terminal.paste", String(e));
      return;
    }
    notify({ title: "pasted", body: text, level: "success" });
  }

  render(_cx) {
    return div().size_full();
  }
}
