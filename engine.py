import re
import sqlite3
import unicodedata
from functools import lru_cache
from pathlib import Path

# Match markup before words so Anki's media references and attributes survive.
tokens = re.compile(
    r"""<!--.*?-->|<(script|style)\b.*?</\1\s*>|<(?=[a-z/!])(?:[^>"']|"[^"]*"|'[^']*')*>"""
    r"|\[sound:[^\]]*\]|\[latex\].*?\[/latex\]|&(?:#\w+|\w+);|(?:https?://|www\.)[^\s<>]+"
    r"|(?P<word>[^\W\d_][\w\u0300-\u036f]*)", re.I | re.S)
plain = str.maketrans("āēīōūȳvj", "aeiouyui")
short = str.maketrans("āēīōūȳĀĒĪŌŪȲ", "aeiouyAEIOUY")
long = str.maketrans("aeiouyAEIOUY", "āēīōūȳĀĒĪŌŪȲ")


@lru_cache(maxsize=4096)
def masks(db, key):
    row = db.execute("SELECT masks FROM forms WHERE word=?", (key,)).fetchone()
    return tuple(map(int, row[0].split(","))) if row else ()


def readings(db, word):
    word = unicodedata.normalize("NFC", word)
    key = word.lower().translate(plain)
    variants = masks(db, key)
    if not variants and word.lower().endswith(("que", "ve", "ne")):
        variants = masks(db, key[:-3 if key.endswith("que") else -2])
    return sorted({"".join(c.translate(long) if mask & (1 << i) else c
                           for i, c in enumerate(word.translate(short))) for mask in variants})


def remove_macrons(html):
    def strip(match):
        if not match["word"]:
            return match[0]
        return re.sub(r"[^\W\d_][\u0300-\u036f]*", clean, match[0])

    def clean(match):
        original = match[0]
        decomposed = unicodedata.normalize("NFD", original)
        if decomposed[0] not in "aeiouyAEIOUY" or "\u0304" not in decomposed:
            return original
        return unicodedata.normalize("NFC", decomposed.replace("\u0304", ""))

    return tokens.sub(strip, html)


class Preview:
    def __init__(self, html, remove=False):
        self.parts = []
        self.choices = []
        self.ambiguous = {}
        if remove:
            self.parts.append(remove_macrons(html))
            return
        end = 0
        db = sqlite3.connect(Path(__file__).with_name("latin.db").as_uri()+"?mode=ro", uri=True)
        try:
            for match in tokens.finditer(html):
                word = match["word"]
                if not word:
                    continue
                options = readings(db, word)
                self.parts.append(html[end:match.start()])
                if len(options) > 1:
                    self.choices.append((len(self.parts), word, options))
                if options:
                    letters = list(unicodedata.normalize("NFC", word))
                    for offset, column in enumerate(zip(*options)):
                        if len(set(column)) > 1:
                            self.ambiguous[len(self.parts), offset] = " / ".join(options)
                        elif column[0] in "āēīōūȳĀĒĪŌŪȲ":
                            letters[offset] = column[0]
                    word = "".join(letters)
                self.parts.append(word)
                end = match.end()
            self.parts.append(html[end:])
        finally:
            masks.cache_clear()
            db.close()

    def result(self):
        return "".join(self.parts)


def toggle_vowel(letter):
    value = unicodedata.normalize("NFD", letter)
    if not value or value[0] not in "aeiouyAEIOUY":
        return letter
    if "\u0304" in value:
        value = value.replace("\u0304", "")
    else:
        value += "\u0304"
    return unicodedata.normalize("NFC", value)


