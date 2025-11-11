#!/usr/bin/env python3

import argparse
import pathlib
import re


def format_abnf_block(block: str) -> str:
    lines = block.splitlines()

    # First pass: find max length of rule names for alignment
    definitions = []
    max_len = 0
    max_op_len = 0
    for line in lines:
        # Match lines that start a new rule definition
        match = re.match(r"^\s*(\S+)\s*(=/?)\s*(.*)", line)
        if match:
            rule, operator, _ = match.groups()
            max_len = max(max_len, len(rule))
            max_op_len = max(max_op_len, len(operator))
        definitions.append(match)

    new_lines = []
    continuation = False
    for i, line in enumerate(lines):
        match = definitions[i]
        if match:
            # This line is a rule definition
            rule, operator, value = match.groups()
            new_line = f"{rule:<{max_len}} {operator:<{max_op_len}} {value}"
            new_lines.append(new_line)
            continuation = True
        else:
            # This line is not a new rule definition.
            # Check if it's a continuation line (i.e., it's not empty and starts with whitespace)
            stripped_line = line.strip()
            if continuation and stripped_line and line[0].isspace():
                if stripped_line.startswith("/"):
                    new_line = f"{'':<{max_len}} {'/':<{max_op_len}} {stripped_line[1:].strip()}"
                else:
                    new_line = f"{'':<{max_len}} {'':<{max_op_len}} {stripped_line}"
                new_lines.append(new_line)
            else:
                # It's a comment, a blank line, or something else. Reset indentation.
                continuation = False
                new_lines.append(line)

    return "\n".join(new_lines)


def process_file(path: pathlib.Path) -> None:
    content = path.read_text(encoding="utf-8")
    new_content = re.sub(
        r"(?<=```abnf\n)(.*?)(?=\n```)",
        lambda m: format_abnf_block(m.group(1)),
        content,
        flags=re.DOTALL,
    )

    if new_content != content:
        path.write_text(new_content, encoding="utf-8")
        print(f"Formatted ABNF blocks in {path}")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", type=pathlib.Path, nargs="*", default=[])
    args = ap.parse_args()
    for filepath in args.files:
        process_file(filepath)


if __name__ == "__main__":
    main()
