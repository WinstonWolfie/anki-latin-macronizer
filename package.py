from zipfile import ZipFile, ZIP_DEFLATED

with ZipFile("LatinMacronizer.ankiaddon", "w", ZIP_DEFLATED) as archive:
    for name in ("__init__.py", "engine.py", "latin.db", "manifest.json", "config.json", "LICENSE",
                 "README.md", "build.py", "test_engine.py", "package.py"):
        archive.write(name)
with ZipFile("LatinMacronizer.ankiaddon") as archive:
    assert archive.testzip() is None

