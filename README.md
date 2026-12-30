# Anki Latin Macronizer

Add or remove Latin macrons in the active field of an Anki Desktop note. The dictionary runs offline. Your text stays on your computer.

## Install

[Install from AnkiWeb](https://ankiweb.net/shared/info/599303434)

In Anki Desktop, go to **Tools > Add-ons > Get Add-ons**, paste `599303434`, and click **OK**. Restart Anki.

### Manual installation

1. Download [LatinMacronizer.ankiaddon](https://github.com/WinstonWolfie/anki-latin-macronizer/releases/latest/download/LatinMacronizer.ankiaddon).
2. In Anki Desktop, choose **Tools → Add-ons → Install from file** and select the download.
3. Restart Anki. Click in a Latin field in the note editor.

## Review a field

| Action | Toolbar | Default shortcut |
| --- | --- | --- |
| Add or adjust macrons | Ā+ Add | Ctrl+Shift+M |
| Remove macrons | Ā− Remove | Ctrl+Shift+Alt+M |

**Amber highlights** mark only vowels whose length differs between readings. Hover over an amber vowel to see the alternatives. Click any underlined vowel to add or remove a macron, even in an unknown word. Each occurrence is independent.

Enter **Mala amo.** The preview shows **Mala amō.** with both **a** vowels highlighted. Click the first **a** in **Mala** to get **Māla amō.** (“I love apples.”). Click it again to remove the macron. Select **Apply** to replace the field or **Cancel** to leave it unchanged. Highlights stay in the preview.

**Remove** immediately strips macrons from Latin vowels throughout the active field without asking for confirmation. Both commands preserve the field's underlying HTML markup. The preview shows plain text. Formatting inside a word may split it into separate dictionary lookups. Check mixed-language text and formulas carefully.

Change the shortcuts in **Tools → Add-ons → Anki Latin Macronizer → Config**. Use a single Qt key combination such as F8, or an empty string to disable a shortcut. Restart Anki after changing settings.

## Dictionary and limitations

Based on [Johan Winge’s Latin Macronizer](https://github.com/Alatius/latin-macronizer/tree/81f95a10a46f394e43e0e45ab445c1e0fa2c06b5), copyright 2015–2023. The interactive review takes inspiration from [the web macronizer](https://alatius.com/macronizer/).

The bundled SQLite dictionary stores vowel-length patterns from macrons.txt. It merges i/j and u/v for lookup while retaining your spelling. For unknown words it also tries removing -que, -ve or -ne. Vowels with uncertain length keep your input. The add-on does not run Morpheus, RFTagger, contextual disambiguation or verse scansion.

For example, **divina** becomes **dīvīna**. Both readings agree on the two long i’s. Only the final **a** is amber. Click it to choose **dīvīnā**.

## Development

Python 3 and the standard library suffice for tests and packaging. The editor requires Anki Desktop with Qt 6.

    python -m unittest
    python package.py

To rebuild latin.db from the upstream data, clone the upstream repository into ../latin-macronizer, check out commit 81f95a10a46f394e43e0e45ab445c1e0fa2c06b5 and run python build.py before packaging.

Distributed under the [GNU GPL v3](LICENSE).

## Acknowledgments

This project was vibed with GPT-6.3 Astra.
