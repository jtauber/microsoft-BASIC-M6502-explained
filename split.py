#!/usr/bin/env python3

from pathlib import Path

ROOT_DIR = Path(__file__).parent

SOURCE_FILE = ROOT_DIR / "src" / "m6502.asm"
TOC_FILE = ROOT_DIR / "toc.tsv"


# Not splitlines(): it also breaks at the two form feeds in the source,
# which puts every later line number out.
source = SOURCE_FILE.read_text().split("\n")


with TOC_FILE.open() as toc:
    toc.readline()  # skip header
    for section_num, line in enumerate(toc):
        title, start, end = line.split("\t")
        OUTPUT_FILE = ROOT_DIR / "split" / f"{section_num:02d}.asm"
        with open(OUTPUT_FILE, "w") as out:
            for line in source[int(start) - 1 : int(end)]:
                out.write(line + "\n")
