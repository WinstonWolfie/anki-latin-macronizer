from pathlib import Path
import sqlite3


root = Path(__file__).resolve().parent
source = root.parent / "latin-macronizer" / "latin_macronizer" / "macrons.txt"
forms = {}
with source.open(encoding="utf8") as lines:
    for line in lines:
        if line.startswith("#"):
            continue
        key, _, _, raw = line.lower().split()
        raw = raw.replace("_^", "").replace("^", "")
        if raw.replace("_", "").replace("v","u").replace("j","i") != key.replace("v","u").replace("j","i"):
            continue
        mask = 0
        pos = 0
        for c in raw:
            if c == "_":
                mask |= 1 << (pos-1)
            else:
                pos += 1
        forms.setdefault(key.replace("v","u").replace("j","i"), set()).add(mask)

db = sqlite3.connect(root / "latin.db")
db.execute("DROP TABLE IF EXISTS forms")
db.execute("CREATE TABLE forms(word TEXT PRIMARY KEY, masks TEXT) WITHOUT ROWID")
db.executemany("INSERT INTO forms VALUES (?,?)", ((k, ",".join(map(str,sorted(v)))) for k,v in sorted(forms.items())))
db.commit()
db.close()
print(len(forms))
