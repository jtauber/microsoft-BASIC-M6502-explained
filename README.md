# Microsoft-BASIC-M6502-explained
exploring the source code of Microsoft BASIC for 6502 Microprocessor - Version 1.1 

`src/m6502.asm` is from https://github.com/microsoft/BASIC-M6502/

- `NOTES.md` various notes (currently mostly on Macro Assembler syntax)
- `toc.tsv` table of contents of titled sections
- `label_index.tsv` index of labels
- `split/` the source code split into sections

The scripts need only Python 3.9 or later:

- `parse_code.py` makes `label_index.tsv`
- `split.py` makes `split/`, using `toc.tsv`
- `format.py` is a start on the improved rendering. It makes web pages of the first seven sections in `out/`, though it can't yet read every line of the seventh

Line numbers count the lines of `src/m6502.asm` as a text editor or GitHub shows them. Until December 2026, those from line 3164 on were one or two too high.

## Roadmap

- produce an improved rendering of the source code
- add detailed commentary
- implement an interactive walkthrough
