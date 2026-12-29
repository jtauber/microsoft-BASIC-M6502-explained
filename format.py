#!/usr/bin/env python3

from pathlib import Path
import re

ROOT_DIR = Path(__file__).parent
TOC_FILE = ROOT_DIR / "toc.tsv"
# SOURCE_FILE = ROOT_DIR / "src" / "m6502.asm"
SECTION_STARTS = {}

with TOC_FILE.open() as toc:
    toc.readline()  # skip header
    for section_num, line in enumerate(toc):
        title, start, end = line.split("\t")
        SECTION_STARTS[section_num] = int(start)


def output(line_num, cls, d, depth=0):
    cls += f" depth-{depth}"
    print(
        f"<div style='display: flex;'><div class='line_num'>{line_num}</div><div class='{cls}'>"
        + "".join(
            f"<span class='{kind}'>{value.replace('<', '&lt;')}</span>"
            for (kind, value) in d.items()
            if value
        )
        + "</div></div>",
        file=out,
    )


COMMENT = r"(?P<comment>\s+;.+)"


SECTIONS = 7

for section_num in range(SECTIONS):
    SPLIT_DIR = ROOT_DIR / "split" / f"{section_num:02}.asm"

    # Not splitlines(): it also breaks at the two form feeds in the source
    lines = SPLIT_DIR.read_text().removesuffix("\n").split("\n")
    lines = [line.lstrip("\f") for line in lines]

    # lines = SOURCE_FILE.read_text().splitlines()

    with (ROOT_DIR / "out" / f"{section_num:02}.html").open("w") as out:
        error = 0
        depth = 0
        comment = None
        in_define = False

        print(
            """<html>
              <head>
                <meta charset='utf-8'>
                <link rel='stylesheet' href='style.css'>
              </head>
              <body>""",
            file=out,
        )
        print("""<nav>""", file=out)
        if section_num > 0:
            print(f"""<a href='{section_num - 1:02}.html'>PREV</a>""", file=out)
        else:
            print(f"""<span>PREV</span>""", file=out)
        print(f""" • """, file=out)
        if section_num < SECTIONS - 1:
            print(f"""<a href='{section_num + 1:02}.html'>NEXT</a>""", file=out)
        else:
            print(f"""<span>NEXT</span>""", file=out)
        print("""</nav>""", file=out)
        print("""<main>""", file=out)

        for idx, line in enumerate(lines):
            line_num = SECTION_STARTS[section_num] + idx
            if line == "":
                m = re.match(r"$", line)
                output(line_num, "empty", m.groupdict() if m else {})

            elif comment:
                m = re.match(r"(?P<comment>.*)$", line)
                output(line_num, "comment", m.groupdict() if m else {})
                if line.startswith(comment):
                    comment = None

            elif m := re.match(
                r"""
                (?P<dir>TITLE)
                (?P<ws1>\s+)
                (?P<dirarg>.+)
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "dir", m.groupdict())

            elif m := re.match(
                r"""
                (?P<dir>SEARCH)
                (?P<ws1>\s+)
                (?P<dirarg>.+)
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "dir", m.groupdict())

            elif m := re.match(
                r"""
                (?P<dir>SALL)
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "dir", m.groupdict())

            elif m := re.match(
                rf"""
                (?P<dir>RADIX)
                (?P<ws1>\s+)
                (?P<dirarg>\d+)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "dir", m.groupdict())

            elif m := re.match(
                rf"""
                (?P<label>[$A-Z]+)
                (?P<delim>::)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "label-def", m.groupdict())

            elif m := re.match(
                rf"""
                (?P<ws0>\s+)
                (?P<dir>ORG)
                (?P<ws1>\s+)
                (?P<dirarg>\d+|[A-Z]+)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "", m.groupdict())

            elif m := re.match(
                rf"""
                (?P<dir>ORG)
                (?P<ws1>\s+)
                (?P<dirarg>\d+)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "", m.groupdict())

            elif m := re.match(
                r"""
                (?P<dir>PAGE)
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "", m.groupdict())

            elif m := re.match(
                r"""
                (?P<dir>SUBTTL)
                (?P<ws1>\s+)
                (?P<dirarg>.+)
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "dir", m.groupdict())

            elif m := re.match(
                rf"""
                (?P<symbol>[A-Z0-9]+)
                (?P<delim>=)
                (?P<ws2>\s*)
                (?P<value>
                    \d+ |
                    \d+\-\d+ |
                    \^[O]\d+ | 
                    [A-Z0-9]+ | 
                    [A-Z]+\+\d
                )
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, f"symbol-def", m.groupdict(), depth)

            elif (
                m := re.match(
                    rf"""
                    (?P<ws0>\s+)
                    (?P<symbol>[A-Z]+)
                    (?P<delim>=)
                    (?P<ws2>\s*)
                    (?P<value>\d+|\^[O]\d+|[A-Z]+\*\d+)
                    {COMMENT}?
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, f"symbol-def", m.groupdict(), depth)

            elif m := re.match(
                rf"""
                {COMMENT}
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "", m.groupdict(), depth)

            elif (
                m := re.match(
                    r"""
                        (?P<ws0>\s+)
                        (?P<symbol>[A-Z]+)
                        (?P<delim1>=)
                        (?P<value>\^[O]\d+)
                    (?P<delim2>>)
                (?P<delim3>>)
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 1:
                output(line_num, "symbol-def", m.groupdict(), depth)
                depth -= 2

            elif (
                m := re.match(
                    r"""
                    (?P<ws0>\s+)
                    (?P<symbol>[A-Z]+)
                    (?P<delim1>=)
                    (?P<value>\d+|\^[O]\d+)
                (?P<delim2>>)
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "symbol-def", m.groupdict(), depth)
                depth -= 1

            elif m := re.match(
                rf"""
                (?P<symbol>[A-Z]+)
                (?P<delim>==)
                (?P<ws2>\s*)
                (?P<value>\d+)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "const-symbol-def", m.groupdict(), depth)

            elif (
                m := re.match(
                    rf"""
                (?P<ws0>\s+)
                (?P<symbol>[A-Za-z]+)
                (?P<delim>==)
                (?P<ws2>\s*)
                (?P<value>\d+|\^[O]\d+|\d+\*[A-Z]+)
                {COMMENT}?
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "const-symbol-def", m.groupdict(), depth)

            elif (
                m := re.match(
                    r"""
                    (?P<ws0>\s+)
                    (?P<symbol>[A-Z]+)
                    (?P<delim>==)
                    (?P<ws2>\s*)
                    (?P<value>\^[O]\d+)
                (?P<delim3>>)
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "const-symbol-def", m.groupdict(), depth)
                depth -= 1

            ## REPEAT

            elif m := re.match(
                r"""
                (?P<dir>REPEAT)
                (?P<ws0>\s+)
                (?P<num>\d+)
                (?P<delim>,)
                (?P<delimO1><)
                    $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "repeat", m.groupdict(), depth)
                depth += 1

            ## CONDITIONALS

            elif m := re.match(
                r"""
                (?P<dir>IF1)
                (?P<delim>,)
                (?P<delimO1><)
                    $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "cond", m.groupdict())
                depth += 1

            elif m := re.match(
                rf"""
                (?P<dir>IFE|IFN)
                (?P<ws1>\s+)
                (?P<cond>[A-Z]+(-\d)?)
                (?P<delim>,)
                (?P<delimO1><)
                    (?P<code>[^>]+)
                (?P<delimC1>>)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "cond", m.groupdict())

            elif (
                m := re.match(
                    r"""
                    (?P<dir>IFE|IFN)
                    (?P<ws1>\s+)
                    (?P<cond>[A-Z]+(-\d)?)
                    (?P<delim>,)
                    (?P<delimO2><)
                        (?P<code>[^>]+)
                    (?P<delimC2>>)
                (?P<delimC1>>)
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "cond", m.groupdict())
                depth -= 1
                if in_define:
                    in_define = False

            elif m := re.match(
                r"""
                (?P<dir>IFN)
                (?P<ws1>\s+)
                (?P<cond>[A-Z]+(-\d)?)
                (?P<delim1>,)
                (?P<delim2><)
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "cond", m.groupdict(), depth)
                depth += 1

            elif m := re.match(
                rf"""
                (?P<dir>IFE)
                (?P<ws1>\s+)
                (?P<cond>[A-Z]+(-\d)?)
                (?P<delim1>,)
                (?P<delim2><)
                (?P<code>[^>]*?)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "cond", m.groupdict(), depth)
                depth += 1

            elif (
                m := re.match(
                    r"""
                    (?P<dir>IRPC)
                    (?P<ws1>\s+)
                    (?P<arg1>[A-Z]+)
                    (?P<delim1>,)
                    (?P<delim2><)
                    (?P<code>
                        IFDIF
                        \s+
                        <([A-Z]+)>
                        <\">
                        ,
                        <
                            EXP
                            \s+
                            \"([A-Z]+)\"
                        >
                    )
                    (?P<delim3>>)
                (?P<delim4>>)
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "irpc", m.groupdict(), depth)
                depth -= 1
                if in_define:
                    in_define = False

            ## DEFINE

            elif m := re.match(
                r"""
                (?P<dir>DEFINE)
                (?P<ws1>\s+)
                (?P<name>[A-Z]+)
                (?P<arg>\s*\(([A-Z]+)\))?
                (?P<delim1>,)
                (?P<delim2><)
                    $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "macro-define", m.groupdict(), depth)
                depth += 1
                in_define = True

            elif m := re.match(
                rf"""
                (?P<dir>DEFINE)
                (?P<ws1>\s+)
                (?P<name>[A-Z0-9]+)
                (?P<arg>\s*\(([A-Z]+)\))?
                (?P<delim1>,)
                (?P<ws2>\s*)
                (?P<delim2><)
                    (?P<code>.+)
                    $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "macro-define", m.groupdict(), depth)
                depth += 1

            elif m := re.match(
                rf"""
                (?P<dir>DEFINE)
                (?P<ws1>\s+)
                (?P<name>[A-Z0-9]+)
                (?P<arg>\s*\(([A-Z]+)\))?
                (?P<delim1>,)
                (?P<ws2>\s*)
                (?P<delim2><)
                    (?P<code>[^>]+)
                (?P<delim3>>)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "macro-define", m.groupdict(), depth)

            ## INSTRUCTIONS

            elif m := re.match(
                rf"""
                (?P<label>[A-Z]+)
                (?P<delim>:)
                (?P<ws0>\s+)
                (?P<op>JMP)
                (?P<ws1>\s+)
                (?P<operand>[A-Z]+|\d+)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "label-instr", m.groupdict(), depth)

            elif (
                m := re.match(
                    rf"""
                    (?P<label>[A-Z]+)
                    (?P<delim>:)
                    (?P<ws0>\s+)
                    (?P<op>JMP)
                    (?P<ws1>\s+)
                    (?P<operand>[A-Z]+)
                (?P<delimC1>>)
                {COMMENT}?
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "label-instr", m.groupdict(), depth)
                depth -= 1

            elif m := re.match(
                rf"""
                (?P<label>[A-Z]+)
                (?P<delim>:)
                (?P<ws0>\s+)
                (?P<op>RTS)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "label-instr", m.groupdict(), depth)

            elif m := re.match(
                rf"""
                (?P<label>[A-Z]+)
                (?P<delim>:)
                (?P<ws0>\s+)
                (?P<op>ADR)
                (?P<arg>\([A-Z]+(-1)?\))
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "label-instr", m.groupdict(), depth)

            elif (
                m := re.match(
                    rf"""
                    (?P<label>[A-Z]+)
                    (?P<delim>:)
                    (?P<ws0>\s+)
                    (?P<op>ADR)
                    (?P<arg>\([A-Z]+\))
                (?P<delimC1>>)
                {COMMENT}?
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "label-instr", m.groupdict(), depth)
                depth -= 1

            elif m := re.match(
                rf"""
                (?P<label>[A-Z0-9]+)
                (?P<delim>:)
                (?P<ws0>\s+)
                (?P<dir>BLOCK|EXP)
                (?P<ws1>\s+)
                (?P<arg>[A-Z]+|\d+|[A-Z]+\*[A-Z]+|\d+\*[A-Z]+\+\d+)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "label-instr", m.groupdict(), depth)

            elif (
                m := re.match(
                    rf"""
                    (?P<label>[A-Z]+)
                    (?P<delim>:)
                    (?P<ws0>\s+)
                    (?P<dir>BLOCK)
                    (?P<ws1>\s+)
                    (?P<arg>[A-Z]+|\d+)
                (?P<delimC1>>)
                {COMMENT}?
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "label-instr", m.groupdict(), depth)
                depth -= 1

            elif m := re.match(
                rf"""
                (?P<label>[A-Z0-9]+)
                (?P<delim>:)
                (?P<ws0>\s+)
                (?P<dir>INC|LDA)
                (?P<ws1>\s+)
                (?P<arg>[A-Z]+|\d+|[A-Z]+\+\d)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "label-instr", m.groupdict(), depth)

            elif m := re.match(
                rf"""
                (?P<label>[A-Z0-9]+)
                (?P<delim>:)
                (?P<ws0>\s+)
                (?P<op>CMPI)
                (?P<ws1>\s+)
                (?P<operand>\"[^"]\")
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "label-instr", m.groupdict(), depth)

            elif m := re.match(
                rf"""
                (?P<ws0>\s+)
                (?P<op>ADR)
                (?P<ws1>\s*)
                (?P<arg>\((\d+|[A-Z]+(-1)?)\))
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "instr", m.groupdict(), depth)

            elif (
                m := re.match(
                    rf"""
                    (?P<ws0>\s+)
                    (?P<op>ADR)
                    (?P<arg>\([A-Z]+(-1)?\))
                (?P<delimC1>>)
                {COMMENT}?
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "label-instr", m.groupdict(), depth)
                depth -= 1

            elif (
                m := re.match(
                    rf"""
                    (?P<ws0>\s+)
                    (?P<op>ADR)
                    (?P<arg>\((\d+|[A-Z]+(-1)?)\))
                (?P<delimC2>>)
                (?P<delimC1>>)
                {COMMENT}?
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 1:
                output(line_num, "label-instr", m.groupdict(), depth)
                depth -= 2

            elif (
                m := re.match(
                    rf"""
                    (?P<ws0>\s+)
                    (?P<op>ADR)
                    (?P<arg>\((\d+|[A-Z]+(-1)?)\))
                (?P<delimC4>>)
                (?P<delimC3>>)
                (?P<delimC2>>)
                (?P<delimC1>>)
                {COMMENT}?
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 3:
                output(line_num, "label-instr", m.groupdict(), depth)
                depth -= 4

            elif m := re.match(
                r"""
                (?P<ws0>\s+)
                (?P<op>EORI|LDAI)
                (?P<ws1>\s+)
                (?P<operand>\d+|\^[O]\d+)
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "instr", m.groupdict(), depth)

            elif (
                m := re.match(
                    r"""
                (?P<ws0>\s+)
                (?P<op>LDAI)
                (?P<ws1>\s+)
                (?P<operand><[A-Z]+>)
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and in_define:
                output(line_num, "instr", m.groupdict(), depth)

            elif (
                m := re.match(
                    r"""
                (?P<ws0>\s+)
                (?P<op>LDAI|LDXI|LDYI)
                (?P<ws1>\s+)
                (?P<operand><<[A-Z]+>[&/]\^[O]\d+>)
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and in_define:
                output(line_num, "instr", m.groupdict(), depth)

            elif (
                (
                    m := re.match(
                        r"""
                    (?P<ws0>\s+)
                    (?P<op>LDAI|LDXI|LDYI)
                    (?P<ws1>\s+)
                    (?P<operand><<[A-Z]+>[&/]\^[O]\d+>)
                (?P<delim1>>)
                $
            """,
                        line,
                        re.VERBOSE,
                    )
                )
                and in_define
                and depth > 0
            ):
                output(line_num, "instr", m.groupdict(), depth)
                depth -= 1
                if in_define:
                    in_define = False

            elif (
                m := re.match(
                    r"""
                    (?P<ws0>\s+)
                    (?P<op>LDA|LDX|LDY|STA|STX|STY)
                    (?P<ws1>\s+)
                    (?P<operand><[A-Z]+>\+1)
                    $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and in_define:
                output(line_num, "instr", m.groupdict(), depth)

            elif (
                (
                    m := re.match(
                        r"""
                    (?P<ws0>\s+)
                    (?P<op>LDX|LDY|STA|STX|STY)
                    (?P<ws1>\s+)
                    (?P<operand><[A-Z]+>\+1)
                (?P<delim1>>)
                $
            """,
                        line,
                        re.VERBOSE,
                    )
                )
                and in_define
                and depth > 0
            ):
                output(line_num, "instr", m.groupdict(), depth)
                depth -= 1
                if in_define:
                    in_define = False

            elif m := re.match(
                r"""
                (?P<ws0>\s+)
                (?P<op>INC|LDA|LDX|LSR|ORA|STA|STX)
                (?P<ws1>\s+)
                (?P<operand>[A-Z]+)
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "instr", m.groupdict(), depth)

            elif m := re.match(
                rf"""
                (?P<ws0>\s+)
                (?P<op>CMPI|SBCI)
                (?P<ws1>\s+)
                (?P<operand>\"[^"]\"|\d+-\"[^"]\")
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "instr", m.groupdict(), depth)

            elif m := re.match(
                r"""
                (?P<ws0>\s+)
                (?P<op>INC)
                (?P<ws1>\s+)
                (?P<operand>[A-Z]+\+\d+)
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "instr", m.groupdict(), depth)

            elif m := re.match(
                rf"""
                (?P<ws0>\s+)
                (?P<op>BCC|BEQ|BNE|BCS)
                (?P<ws1>\s+)
                (?P<operand>\.\+\d|%[A-Z]+|[A-Z]+)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "instr", m.groupdict(), depth)

            elif (
                m := re.match(
                    r"""
                        (?P<ws0>\s+)
                        (?P<op>STA)
                        (?P<ws1>\s+)
                        (?P<operand>[A-Z]+)
                    (?P<delim1>>)
                (?P<delim2>>)
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 1:
                output(line_num, "instr", m.groupdict(), depth)
                depth -= 2
                if in_define:
                    in_define = False

            elif (
                m := re.match(
                    r"""
                    (?P<ws0>\s+)
                    (?P<op>JMP|JSR|STA)
                    (?P<ws1>\s+)
                    (?P<operand>[A-Z]+)
                (?P<delim1>>)
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "instr", m.groupdict(), depth)
                depth -= 1
                if in_define:
                    in_define = False

            elif m := re.match(
                r"""
                    (?P<ws0>\s+)
                    (?P<op>PHA|PLA|SEC)
                    $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "instr", m.groupdict(), depth)

            elif (
                m := re.match(
                    r"""
                    (?P<ws0>\s+)
                    (?P<op>PHA|PLA)
                (?P<delim1>>)
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "instr", m.groupdict(), depth)
                depth -= 1
                if in_define:
                    in_define = False

            elif m := re.match(
                rf"""
                    (?P<ws0>\s+)
                    (?P<value>\d+)
                    {COMMENT}?
                    $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "instr", m.groupdict(), depth)

            elif m := re.match(
                rf"""
                (?P<label>[A-Z]+)
                (?P<delim>:)
                (?P<ws0>\s+)
                (?P<sym>LINLEN|NCMPOS|\d+)
                {COMMENT}?
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "label-instr", m.groupdict(), depth)

            elif (
                m := re.match(
                    rf"""
                    (?P<label>[A-Z]+)
                    (?P<delim>:)
                    (?P<ws0>\s+)
                    (?P<value>\d+)
                (?P<delim1>>)
                {COMMENT}?
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "label-instr", m.groupdict(), depth)
                depth -= 1

            elif (
                m := re.match(
                    r"""
                    (?P<ws0>\s+)
                    (?P<value>\d+)
                (?P<delim1>>)
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "instr", m.groupdict(), depth)
                depth -= 1
                if in_define:
                    in_define = False

            elif (
                m := re.match(
                    r"""
                    (?P<label>%[A-Z]+:)
                (?P<delim1>>)
                $
            """,
                    line,
                    re.VERBOSE,
                )
            ) and depth > 0:
                output(line_num, "instr", m.groupdict(), depth)
                depth -= 1
                if in_define:
                    in_define = False

            elif m := re.match(
                r"""
                (?P<label>[A-Z0-9]+)
                (?P<delim>:)
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "instr", m.groupdict(), depth)

            ## COMMENTS

            elif m := re.match(
                r"""
                (?P<dir>COMMENT)
                (?P<ws1>\s+)
                (?P<delim>.)
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "instr", m.groupdict(), depth)
                comment = m.groupdict()["delim"]

            elif m := re.match(
                r"""
                (?P<comment>;.*)
                $
            """,
                line,
                re.VERBOSE,
            ):
                output(line_num, "comment", m.groupdict(), depth)

            else:
                if error == 0:
                    print(line_num, repr(line), depth, in_define, comment)
                error += 1

        if error:
            print("Errors:", error)

        print("</main></body></html>", file=out)
