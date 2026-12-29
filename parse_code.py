#!/usr/bin/env python3

# Prints the label index: python3 parse_code.py > label_index.tsv

from pathlib import Path
from re import search, split

ROOT_DIR = Path(__file__).parent

SOURCE_FILE = ROOT_DIR / "src" / "m6502.asm"


def print_label(label, num):
    print(f"{label:<8}\t{num:>11}")


print_label("label", "start line")

# Not splitlines(): it also breaks at the two form feeds in the source,
# which puts every later line number out.
state = 0
for num, line in enumerate(SOURCE_FILE.read_text().split("\n"), 1):
    line = line.lstrip("\f").upper()
    column_1 = split(r"(\s)", line.split(";")[0])[0] if line else ""
    if state == 0:
        if column_1 == "TITLE":
            state = 1
            # print(line, num, sep="\t")
        else:
            raise Exception(f"In state {state}, got unexpected directive: {column_1}")
    elif state == 1:
        if line == "":  # blank line
            pass
        elif column_1 == "":  # indented line
            pass
        elif column_1 == "TITLE":
            raise Exception(f"In state {state}, got unexpected directive: {column_1}")
        elif column_1 in ["SEARCH", "SALL"]:
            pass
        elif column_1.startswith(("RADIX")):
            pass
        elif column_1.endswith(("::")):
            print_label(column_1, num)
        elif column_1 == "SUBTTL":
            # print(line, num, sep="\t")
            state = 3
        else:
            raise Exception(f"In state {state}, got unexpected directive: {column_1}")
    elif state == 2:
        if column_1 == "SUBTTL":
            # print(line, num, sep="\t")
            state = 3
        else:
            raise Exception(f"In state {state}, got unexpected directive: {column_1}")
    elif state == 3:
        if line == "":
            pass
        elif column_1 == "":  # indented line
            pass
        elif "==" in column_1:
            pass
        elif "=" in column_1:
            pass
        elif "::" in column_1:  # code can follow directly, as in TSTACK::BLOCK
            print_label(column_1.split("::")[0] + "::", num)
        elif column_1.endswith((":")):
            print_label(column_1, num)
        elif column_1.endswith((":!")):
            print_label(column_1, num)
        elif column_1 in ["IFE", "IFN", "DEFINE", "IRPC", "REPEAT", "IFNDEF"]:
            # a label can open a conditional block, as in IFN ADDPRC,<ARGMOH: 0>
            if m := search(r",<([A-Z0-9]+:)", line.split(";")[0]):
                print_label(m.group(1), num)
        elif column_1 in ["ORG"]:
            pass
        elif column_1 in [".XCREF", ".CREF"]:
            pass
        elif column_1.startswith(("RADIX")):
            pass
        elif column_1.startswith(("IF1")):  # @@@
            pass
        elif column_1.startswith(("IF2")):  # @@@
            pass
        elif column_1 == "PAGE":
            state = 2
        elif column_1 == "SUBTTL":
            pass  # print(line, num, sep="\t")
        elif column_1.endswith((":>")) and not column_1.startswith("%"):
            print_label(column_1[:-1], num)  # the last line of a conditional block
        elif column_1.endswith((">")):  # @@@
            pass
        elif line == "COMMENT *":
            state = 4
        elif line == "COMMENT %":
            state = 5
        else:
            raise Exception(f"In state {state}, got unexpected directive: {column_1}")
    elif state == 4:
        if line == "*":
            state = 3
        else:
            pass
    elif state == 5:
        if line == "%":
            state = 3
        else:
            pass
    else:
        raise Exception(f"Unexpected state: {state}")
