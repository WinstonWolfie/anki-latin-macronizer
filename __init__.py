import html
import json
import re
from functools import partial

from aqt import gui_hooks, mw
from aqt.qt import (QApplication, QDialog, QDialogButtonBox, QEvent, QKeySequence,
                    QLabel, QObject, QTextBrowser, QTimer, QVBoxLayout)
from aqt.utils import tooltip

from .engine import Preview, toggle_vowel

# Read the same Svelte store that Anki uses for typing and saving.
FIELD = """
const editor = require("anki/NoteEditor").instances[0];
const read = store => {
    let value;
    store.subscribe(v => value = v)();
    return value;
};
"""


def launch(editor, remove=False):
    fallback = getattr(editor, "last_field_index", None)
    if editor.currentField is not None:
        fallback = editor.currentField
    editor.web.evalWithCallback("(() => {" + FIELD + """
        let index = editor.fields.indexOf(read(editor.focusedField));
        if (index < 0) index = %s;
        const store = editor.fields[index]?.editingArea?.content;
        if (!store) return null;
        window.macronizerTarget = store;
        return [index, read(store)];
    })()""" % json.dumps(fallback), partial(review, editor, remove))


def review(editor, remove, data):
    if not data or len(data) != 2 or not isinstance(data[1], str):
        tooltip("Click in the Latin field first.")
        return
    index, original = data
    preview = Preview(original, remove)
    if remove and preview.result() == original:
        tooltip("No Latin macrons found.")
        return
    identity = (getattr(editor, "nid", None), getattr(editor, "note", None))
    dialog = QDialog(editor.widget)
    dialog.setWindowTitle("Remove macrons" if remove else "Anki Latin Macronizer")
    dialog.resize(640, 360)
    layout = QVBoxLayout(dialog)
    layout.addWidget(QLabel("Review the field before removing macrons." if remove else
                           "Click a vowel to toggle its macron. Amber words have multiple readings."))
    output = QTextBrowser()
    output.setOpenLinks(False)
    layout.addWidget(output)
    ambiguous = {i: " / ".join(options) for i, _, options in preview.choices}

    def render():
        scroll = output.verticalScrollBar()
        position = scroll.value()
        pieces = []
        for i, part in enumerate(preview.parts):
            if i % 2 == 0:
                # Only display plain text. Never load field scripts or external media.
                visible = re.sub(r"(?i)<(?:br\b[^>]*|/p|/div)>", "\n", part)
                visible = re.sub(r"<[^>]*>", "", visible)
                pieces.append(html.escape(html.unescape(visible)).replace("\n", "<br>"))
                continue
            for match in re.finditer(r".[\u0300-\u036f]*", part):
                letter = match[0]
                text = html.escape(letter)
                style = "background-color:#ffdc88;color:#392700;" if i in ambiguous else ""
                if not remove and toggle_vowel(letter) != letter:
                    title = html.escape(ambiguous.get(i, "Toggle macron"))
                    text = (f'<a href="v:{i}:{match.start()}" title="{title}" '
                            f'style="{style}text-decoration:underline">{text}</a>')
                elif style:
                    text = f'<span style="{style}">{text}</span>'
                pieces.append(text)
        output.setHtml('<div style="font-size:18pt;white-space:pre-wrap">' + "".join(pieces) + "</div>")
        scroll.setValue(position)

    def toggle(url):
        _, i, offset = url.toString().split(":")
        i, offset = int(i), int(offset)
        word = preview.parts[i]
        letter = re.match(r".[\u0300-\u036f]*", word[offset:])[0]
        preview.parts[i] = word[:offset] + toggle_vowel(letter) + word[offset+len(letter):]
        render()

    if not remove:
        output.anchorClicked.connect(toggle)
    render()
    buttons = QDialogButtonBox(QDialogButtonBox.StandardButton.Ok |
                               QDialogButtonBox.StandardButton.Cancel)
    buttons.button(QDialogButtonBox.StandardButton.Ok).setText("Apply")
    buttons.accepted.connect(dialog.accept)
    buttons.rejected.connect(dialog.reject)
    layout.addWidget(buttons)
    if not dialog.exec() or preview.result() == original:
        return
    if identity != (getattr(editor, "nid", None), getattr(editor, "note", None)):
        tooltip("The note changed. Please try again.")
        return
    editor.web.evalWithCallback("(() => {" + FIELD + """
        const store = editor.fields[%d]?.editingArea?.content;
        if (!store || store !== window.macronizerTarget || read(store) !== %s) return false;
        store.set(%s);
        editor.saveNow();
        editor.fields[%d].editingArea.refocus();
        return true;
    })()""" % (index, json.dumps(original), json.dumps(preview.result()), index),
        lambda ok: None if ok else tooltip("The field changed. Please try again."))


class EditorKeys(QObject):
    def __init__(self, editor, shortcuts):
        super().__init__(editor.widget)
        self.editor = editor
        self.shortcuts = shortcuts
        QApplication.instance().installEventFilter(self)

    def eventFilter(self, target, event):
        if event.type() not in (QEvent.Type.ShortcutOverride, QEvent.Type.KeyPress):
            return False
        web = self.editor.web
        if not web or not (target == web or (target.isWidgetType() and web.isAncestorOf(target))):
            return False
        for key, action in self.shortcuts:
            if key == QKeySequence(event.keyCombination()):
                event.accept()
                if event.type() == QEvent.Type.KeyPress and not event.isAutoRepeat():
                    QTimer.singleShot(0, partial(self.editor.call_after_note_saved,
                                               partial(action, self.editor), keepFocus=True))
                return True
        return False


def add_button(buttons, editor):
    config = mw.addonManager.getConfig(__name__) or {}
    shortcuts = []
    for command, label, title, callback, key in (
        ("latinMacronizer", "Ā+ Add", "Add Latin macrons", launch, config.get("add_shortcut", "Ctrl+Shift+M")),
        ("latinRemoveMacrons", "Ā− Remove", "Remove Latin macrons", partial(launch, remove=True),
         config.get("remove_shortcut", "Ctrl+Shift+Alt+M")),
    ):
        buttons.append(editor.addButton(None, command, callback, label=label, disables=False,
                       tip=f"{title} ({key})" if key else title))
        if key:
            shortcuts.append((QKeySequence(key), callback))
    editor.macronizer_keys = EditorKeys(editor, shortcuts)
    return buttons


gui_hooks.editor_did_init_buttons.append(add_button)


