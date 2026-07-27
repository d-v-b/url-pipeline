#!/usr/bin/env python3

import argparse
import os
import pathlib
import re
import sys
import typing

import abnf
import abnf.parser
import normalize  # type: ignore[import-untyped]


def print_error(
    message: str,
    path: str | pathlib.Path | None = None,
    line: int | None = None,
    col: int | None = None,
) -> None:
    if os.environ.get("GITHUB_ACTIONS"):
        parts = []
        if path:
            parts.append(f"file={path}")
        if line:
            parts.append(f"line={line}")
        if col:
            parts.append(f"col={col}")

        location = f" {','.join(parts)}" if parts else ""
        print(f"::error{location}::{message}")
    else:
        location = ""
        if path:
            location += f"{path}:"
        if line:
            location += f"{line}:"
        if col:
            location += f"{col}:"

        prefix = f"{location} " if location else ""
        print(f"{prefix}{message}")


def get_headings(content: str) -> set[str]:
    return set(re.findall(r"^(#+ .*)", content, re.MULTILINE))


def get_schemes_from_readme(readme_content: str, section_title: str) -> set[str]:
    schemes = set()
    in_section = False
    for line in readme_content.splitlines():
        if line.startswith(f"### {section_title}"):
            in_section = True
            continue
        if in_section and line.startswith("###"):
            break
        if in_section and line.startswith("- ["):
            link_text_match = re.search(r"\[([^\]]+)\]", line)
            if link_text_match:
                link_text = link_text_match.group(1)
                found_schemes = re.findall(r"([\w\+\-]+):", link_text)
                schemes.update(found_schemes)
    return schemes


class Rule(abnf.Rule):
    pass


def find_abnf_blocks(text: str) -> list[tuple[int, str]]:
    """Finds all ABNF code blocks in a string."""
    return [
        (m.start(1), m.group(1))
        for m in re.finditer(r"^```abnf\r\n(.*?)^```", text, re.DOTALL | re.MULTILINE)
    ]


class RuleText(typing.NamedTuple):
    name: str
    op: str
    definition: str
    offset: int


def find_abnf_rules(text: str, base_offset: int) -> list[RuleText]:
    rules: list[RuleText] = []
    rule_offsets = [
        m.start(0)
        for m in re.finditer(
            r"^(?=[a-zA-Z][a-zA-Z0-9-]*\s*=/?)", text, flags=re.MULTILINE
        )
    ]
    for rule_start_offset, rule_end_offset in zip(
        rule_offsets, rule_offsets[1:] + [len(text)]
    ):
        rule = text[rule_start_offset:rule_end_offset]
        m = re.match(r"([a-zA-Z][a-zA-Z0-9-]*)\s*(=/?)", rule)
        assert m is not None
        rules.append(
            RuleText(
                name=m.group(1),
                op=m.group(2),
                definition=rule,
                offset=base_offset + rule_start_offset,
            )
        )
    return rules


def _transform_abnf_rule_for_coverage(
    rule: Rule,
    parser_definition_locations: dict[abnf.parser.Parser, SourceSpan],
    coverage_parents: dict[str, tuple[str, str | None]],
) -> None:
    next_idx = 0

    def _factor_out(
        parser: abnf.parser.Parser,
        parent_rule_name: str,
        description: str | None = None,
        recurse: bool = True,
    ) -> abnf.parser.Parser:
        nonlocal next_idx
        name = f"{rule.name}--coverage-{next_idx}"
        next_idx += 1
        new_rule = type(rule)(name)
        coverage_parents[name] = (parent_rule_name, description)
        if recurse:
            new_rule.definition = _transform(parser, name)
        else:
            new_rule.definition = parser
        span = parser_definition_locations.get(
            new_rule.definition, parser_definition_locations.get(parser)
        )
        if span is not None:
            parser_definition_locations[new_rule] = span
        return new_rule

    def _transform(
        parser: abnf.parser.Parser, parent_rule_name: str
    ) -> abnf.parser.Parser:
        orig_location = parser_definition_locations.get(parser)

        def register(p: abnf.parser.Parser) -> abnf.parser.Parser:
            if orig_location:
                parser_definition_locations[p] = orig_location
            return p

        match parser:
            case abnf.parser.Alternation():
                parser.parsers = [
                    _factor_out(p, parent_rule_name) for p in parser.parsers
                ]
                return parser
            case abnf.parser.Option():
                # Require coverage of both present and empty case.
                present = parser.alternation
                absent = register(abnf.parser.Concatenation())

                return register(
                    abnf.parser.Alternation(
                        _factor_out(
                            present, parent_rule_name, description="option present"
                        ),
                        _factor_out(
                            absent, parent_rule_name, description="option absent"
                        ),
                    )
                )

            case abnf.parser.Repetition():
                # Handle repetition coverage requirements
                min_val = parser.repeat.min
                max_val = parser.repeat.max
                element = parser.element

                if max_val is not None and min_val == max_val:
                    # Fixed count - just ensure element is covered
                    parser.element = _factor_out(element, parent_rule_name)
                    return parser

                # Variable repetition - split into cases
                # First factor out element to share it across cases
                element_rule = _factor_out(element, parent_rule_name)

                alternatives = []

                # Case 1: Exactly min count
                min_rep = register(
                    abnf.parser.Repetition(
                        abnf.parser.Repeat(min_val, min_val), element_rule
                    )
                )
                alternatives.append(
                    _factor_out(
                        min_rep,
                        parent_rule_name,
                        description=f"minimum count of {min_val}",
                        recurse=False,
                    )
                )

                if max_val is None:
                    # Case 2: More than min (min+1 or more)
                    # This covers "at least two different counts" (min and >min)
                    more_rep = register(
                        abnf.parser.Repetition(
                            abnf.parser.Repeat(min_val + 1, None), element_rule
                        )
                    )
                    alternatives.append(
                        _factor_out(
                            more_rep,
                            parent_rule_name,
                            description=f"count > {min_val}",
                            recurse=False,
                        )
                    )
                else:
                    # Bounded range [min, max]
                    # We need to cover min and max.

                    # Intermediate counts (min < count < max)
                    if max_val > min_val + 1:
                        mid_rep = register(
                            abnf.parser.Repetition(
                                abnf.parser.Repeat(min_val + 1, max_val - 1),
                                element_rule,
                            )
                        )
                        alternatives.append(
                            _factor_out(
                                mid_rep,
                                parent_rule_name,
                                description=f"count between {min_val} and {max_val}",
                                recurse=False,
                            )
                        )

                    # Case 3: Exactly max count
                    max_rep = register(
                        abnf.parser.Repetition(
                            abnf.parser.Repeat(max_val, max_val), element_rule
                        )
                    )
                    alternatives.append(
                        _factor_out(
                            max_rep,
                            parent_rule_name,
                            description=f"maximum count of {max_val}",
                            recurse=False,
                        )
                    )

                return register(abnf.parser.Alternation(*alternatives))

            case abnf.parser.Concatenation():
                parser.parsers = [
                    _factor_out(p, parent_rule_name) for p in parser.parsers
                ]
                return parser

            case abnf.parser.Literal():
                if (
                    not parser.case_sensitive
                    and isinstance(parser.value, str)
                    and parser.value.lower() != parser.value.upper()
                ):
                    exact_match = register(
                        abnf.parser.Literal(parser.value, case_sensitive=True)  # ty: ignore[invalid-argument-type]
                    )
                    return register(
                        abnf.parser.Alternation(
                            _factor_out(
                                exact_match,
                                parent_rule_name,
                                description=f"literal '{parser.value}' (exact case)",
                                recurse=False,
                            ),
                            _factor_out(
                                parser,
                                parent_rule_name,
                                description=f"literal '{parser.value}' (case-insensitive variant)",
                                recurse=False,
                            ),
                        )
                    )
                return parser

            case _:
                return parser

    rule.definition = _transform(rule.definition, rule.name)


type SourceSpan = tuple[pathlib.Path, int, int]


class SourceLocationManager:
    def __init__(self) -> None:
        self._path_content: dict[pathlib.Path, str] = {}

    def add_content(self, path: pathlib.Path, content: str) -> None:
        self._path_content[path] = content

    def print_error_with_span(self, span: SourceSpan, message: str) -> None:
        path, start, end = span
        content = self._path_content[path]
        lineno = content.count("\n", 0, start) + 1

        beginning_of_line_offset = content.rfind("\n", 0, start) + 1
        print_error(
            message, path=path, line=lineno, col=start - beginning_of_line_offset
        )
        while beginning_of_line_offset < end:
            end_of_line_offset = content.find("\n", beginning_of_line_offset)
            if end_of_line_offset == -1:
                end_of_line_offset = len(content)
            line = content[beginning_of_line_offset:end_of_line_offset].rstrip()
            print(f"{lineno:>4} | {line}")
            start_offset_within_line = max(0, start - beginning_of_line_offset)
            end_offset_within_line = min(len(line), end - beginning_of_line_offset)
            count_within_line = end_offset_within_line - start_offset_within_line
            print(
                f"{'':>4} | {'':<{start_offset_within_line}}{'^' * count_within_line}"
            )
            lineno += 1
            beginning_of_line_offset = end_of_line_offset + 1


class AbnfGrammarNodeVisitor(abnf.parser.ABNFGrammarNodeVisitor):
    """Stores source location information."""

    def __init__(
        self,
        *,
        parser_definition_locations: dict[abnf.parser.Parser, SourceSpan],
        rule_reference_locations: dict[str, list[SourceSpan]],
        source_path: pathlib.Path,
        source_base_offset: int,
        rule_cls: type[Rule],
    ) -> None:
        self.__source_path = source_path
        self.__source_base_offset = source_base_offset
        self.__source_location_cache: dict[int, tuple[int, int]] = {}
        self.__rule_reference_locations = rule_reference_locations
        self.__parser_definition_locations = parser_definition_locations
        super().__init__(rule_cls=rule_cls)

    def __get_source_location(self, node: abnf.Node) -> tuple[int, int]:
        key = id(node)
        cached_value = self.__source_location_cache.get(key)
        if cached_value is not None:
            return cached_value
        if isinstance(node, abnf.LiteralNode):
            cached_value = (node.offset, node.offset + node.length)
        else:
            start_offset = self.__get_source_location(node.children[0])[0]
            end_offset = self.__get_source_location(node.children[-1])[1]
            cached_value = (start_offset, end_offset)
        self.__source_location_cache[key] = cached_value
        return cached_value

    def visit(self, node: abnf.Node) -> abnf.parser.Parser:
        parser = super().visit(node)
        start_offset, end_offset = self.__get_source_location(node)
        source_span = (
            self.__source_path,
            start_offset + self.__source_base_offset,
            end_offset + self.__source_base_offset,
        )
        if node.name == "rulename":
            self.__rule_reference_locations.setdefault(parser.name, []).append(
                source_span
            )
        elif isinstance(parser, abnf.parser.Parser):
            if node.name == "rule":
                self.__parser_definition_locations.setdefault(parser, source_span)
                self.__parser_definition_locations.setdefault(
                    parser.definition, source_span
                )
            elif not isinstance(parser, abnf.Rule):
                self.__parser_definition_locations.setdefault(parser, source_span)

        return parser


class ParsedAbnf(typing.NamedTuple):
    errors: bool
    parser_definition_locations: dict[abnf.parser.Parser, SourceSpan]
    coverage_parents: dict[str, tuple[str, str | None]]


def validate_abnf(source_location_manager: SourceLocationManager) -> ParsedAbnf:
    root_dir = pathlib.Path(__file__).parent.parent.relative_to(pathlib.Path.cwd())
    all_paths = sorted([*root_dir.glob("schemes/*.md"), root_dir / "README.md"])

    rule_locations: dict[str, tuple[pathlib.Path, int]] = {}
    rule_reference_locations: dict[str, list[SourceSpan]] = {}
    parser_definition_locations: dict[abnf.parser.Parser, SourceSpan] = {}
    coverage_parents: dict[str, tuple[str, str | None]] = {}

    errors = False

    for path in all_paths:
        # Ensure "\r\n" line endings as required by ABNF.
        content = path.read_text("utf-8").replace("\r\n", "\n").replace("\n", "\r\n")
        source_location_manager.add_content(path, content)

        for block_offset, block in find_abnf_blocks(content):
            for rule in find_abnf_rules(block, base_offset=block_offset):
                if rule.op == "=":
                    lineno = content.count("\n", 0, rule.offset) + 1
                    if prev_location := rule_locations.get(rule.name):
                        print_error(
                            f"Rule {rule.name} previously defined in {prev_location[0]}:{prev_location[1]}",
                            path=path,
                            line=lineno,
                        )
                        errors = True
                    rule_locations[rule.name] = (path, lineno)
                try:
                    parse_tree = abnf.parser.ABNFGrammarRule("rulelist").parse_all(
                        rule.definition
                    )
                    visitor = AbnfGrammarNodeVisitor(
                        rule_cls=Rule,
                        source_path=path,
                        source_base_offset=rule.offset,
                        parser_definition_locations=parser_definition_locations,
                        rule_reference_locations=rule_reference_locations,
                    )
                    visitor.visit(parse_tree)
                except abnf.ParseError as e:
                    print_error(f"Error parsing rule: {rule}: {e}", path=path)
                    errors = True

    for rule in sorted(Rule.rules(), key=lambda r: r.name):
        if not hasattr(rule, "definition"):
            for ref_loc in rule_reference_locations.get(rule.name, []):
                print_error(
                    f"{rule.name} not defined",
                    path=ref_loc[0],
                    line=ref_loc[1] if isinstance(ref_loc[1], int) else None,
                )
            errors = True
        else:
            # Must be done after parsing all rules, rather than after
            # each rule is defined, since `=/` definitions modify
            # existing rules.
            _transform_abnf_rule_for_coverage(
                rule=rule,
                coverage_parents=coverage_parents,
                parser_definition_locations=parser_definition_locations,
            )

    return ParsedAbnf(
        errors=errors,
        coverage_parents=coverage_parents,
        parser_definition_locations=parser_definition_locations,
    )


def validate_schemes() -> bool:
    project_dir = pathlib.Path(__file__).parent.parent
    schemes_dir = project_dir / "schemes"
    readme_path = project_dir / "README.md"

    readme_content = readme_path.read_text("utf-8")

    root_schemes = get_schemes_from_readme(readme_content, "Root schemes")
    adapter_schemes = get_schemes_from_readme(readme_content, "Adapter schemes")

    base_required_headings = {
        "## Syntax",
        "## Resource kind",
        "## Examples",
        "## Implementations",
    }

    errors = False
    for path in sorted(schemes_dir.glob("*.md")):
        lines = path.read_text("utf-8").splitlines()

        rel_path = path.relative_to(pathlib.Path.cwd())
        scheme_name = path.stem

        if not lines:
            print_error("File is empty", path=rel_path)
            errors = True
            continue

        title = lines[0]
        is_root = "root URL scheme" in title
        is_adapter = "adapter URL scheme" in title

        if not is_root and not is_adapter:
            print_error(
                "Title does not contain 'root URL scheme' or 'adapter URL scheme'",
                path=rel_path,
            )
            errors = True

        if is_root and scheme_name not in root_schemes:
            print_error(
                f"Root scheme '{scheme_name}' not listed in README.md", path=rel_path
            )
            errors = True

        if is_adapter:
            schemes_in_file_title = {
                s.strip("`") for s in re.findall(r"`([^`:]+):`", title)
            }
            if not schemes_in_file_title:
                schemes_in_file_title = {scheme_name}

            if not schemes_in_file_title.issubset(adapter_schemes):
                print_error(
                    f"Adapter scheme(s) '{', '.join(schemes_in_file_title - adapter_schemes)}' not listed in README.md",
                    path=rel_path,
                )
                errors = True

        if len(lines) < 3 or not lines[2].startswith("- Version: "):
            print_error(
                "Missing or misplaced '- Version: ' entry. Expected '- Version: ' on the 3rd line after a blank line.",
                path=rel_path,
            )
            errors = True

        content = "\n".join(lines)
        syntax_match = re.search(r"## Syntax\s+```abnf\n(.*?)\n```", content, re.DOTALL)
        if not syntax_match:
            print_error(
                "Missing ABNF syntax block under '## Syntax' heading", path=rel_path
            )
            errors = True
        else:
            abnf_content = syntax_match.group(1)
            if is_root and not re.search(
                r"^\s*root-sub-url\s*=\/", abnf_content, re.MULTILINE
            ):
                print_error(
                    "root-sub-url must be defined as an incremental alternative (e.g. 'root-sub-url =/ ...')",
                    path=rel_path,
                )
                errors = True
            if is_adapter and not re.search(
                r"^\s*adapter-sub-url\s*=\/", abnf_content, re.MULTILINE
            ):
                print_error(
                    "adapter-sub-url must be defined as an incremental alternative (e.g. 'adapter-sub-url =/ ...')",
                    path=rel_path,
                )
                errors = True

        required_headings = set(base_required_headings)
        if is_adapter:
            required_headings.add("## Base resource kind")

        headings = get_headings(content)
        headings.discard(title)

        if not required_headings.issubset(headings):
            print_error(
                f"Heading mismatch. Missing: {sorted(required_headings - headings)}",
                path=rel_path,
            )
            errors = True

    return errors


def collect_coverage(node: abnf.Node, seen_rules: set[str], debug: bool) -> None:
    if debug and node.name not in seen_rules:
        print(f"  Covered: {node.name}")
    seen_rules.add(node.name)
    for child in node.children:
        collect_coverage(child, seen_rules, debug)


def uppercase_schemes(example: str) -> str:
    def repl(match: re.Match[str]) -> str:
        return match.group(1) + match.group(2).upper()

    return re.sub(r"((?:^|\|)\s*)([a-zA-Z][a-zA-Z0-9+.-]*)", repl, example)


class ExampleEntry(typing.NamedTuple):
    lineno: int
    url: str
    is_invalid: bool
    equivalent_to: str | None
    equivalent_to_above: bool


def collect_example_entries(content: str) -> list[ExampleEntry]:
    """Collects example bullets with their section context and equivalence claims.

    Bullets under an "Invalid examples" heading are flagged `is_invalid`.
    Under an "Examples" heading, an explanation paragraph beginning with
    "Equivalent to the above" or "Equivalent to `<url>`" records an
    equivalence claim.
    """
    lines = content.splitlines()
    entries: list[ExampleEntry] = []
    heading = ""
    for i, line in enumerate(lines):
        heading_match = re.match(r"^#+\s+(.*)", line)
        if heading_match:
            heading = heading_match.group(1).strip().lower()
            continue
        match = re.search(r"^- `([^`]+)`", line)
        if match is None:
            continue
        example = match.group(1)
        # Heuristic to avoid validating non-urls
        if heading != "invalid examples" and ":" not in example and "|" not in example:
            continue
        j = i + 1
        while j < len(lines) and not lines[j].strip():
            j += 1
        description_lines = []
        while j < len(lines) and lines[j].startswith("  ") and lines[j].strip():
            description_lines.append(lines[j].strip())
            j += 1
        description = " ".join(description_lines)
        equivalent_to = None
        equivalent_to_above = False
        if heading == "examples":
            equivalent_to_above = description.startswith("Equivalent to the above")
            target_match = re.match(r"^Equivalent to\s+`([^`]+)`", description)
            if target_match:
                equivalent_to = target_match.group(1)
        entries.append(
            ExampleEntry(
                lineno=i + 1,
                url=example,
                is_invalid=heading == "invalid examples",
                equivalent_to=equivalent_to,
                equivalent_to_above=equivalent_to_above,
            )
        )
    return entries


def validate_url_examples(
    parsed_abnf: ParsedAbnf,
    source_location_manager: SourceLocationManager,
    debug: bool,
) -> bool:
    """Validates backticked examples in markdown files."""
    root_dir = pathlib.Path(__file__).parent.parent
    all_paths = sorted([*root_dir.glob("schemes/*.md"), root_dir / "README.md"])

    # The grammar is already loaded by validate_abnf()
    url_pipeline_rule = Rule("absolute-url-pipeline")

    covered_rules: set[str] = set()

    errors = False
    for path in all_paths:
        content = path.read_text("utf-8")
        previous_valid: ExampleEntry | None = None
        for entry in collect_example_entries(content):
            if entry.is_invalid:
                try:
                    url_pipeline_rule.parse_all(entry.url)
                except abnf.ParseError:
                    if debug:
                        print(
                            f"Invalid example fails to parse as expected: {entry.url}"
                        )
                else:
                    print_error(
                        f"Invalid example unexpectedly parses\n{entry.url}",
                        path=path,
                        line=entry.lineno,
                    )
                    errors = True
                continue

            examples_to_check = [(entry.url, False)]
            example_upper = uppercase_schemes(entry.url)
            if example_upper != entry.url:
                examples_to_check.append((example_upper, True))

            for ex, is_upper in examples_to_check:
                try:
                    if debug:
                        print(f"Checking URL example: {ex}")
                    node = url_pipeline_rule.parse_all(ex)
                    if debug:
                        print(node)
                    collect_coverage(node, covered_rules, debug=debug)

                except abnf.ParseError as e:
                    print_error(
                        f"Invalid URL example{' (uppercased)' if is_upper else ''}\n{ex}\n{'':<{e.start}}^",
                        path=path,
                        line=entry.lineno,
                    )
                    errors = True

            target = None
            if entry.equivalent_to_above:
                if previous_valid is None:
                    print_error(
                        "'Equivalent to the above' has no previous example",
                        path=path,
                        line=entry.lineno,
                    )
                    errors = True
                else:
                    target = previous_valid.url
            elif entry.equivalent_to is not None:
                target = entry.equivalent_to
                try:
                    url_pipeline_rule.parse_all(target)
                except abnf.ParseError:
                    print_error(
                        f"Equivalence target does not parse\n{target}",
                        path=path,
                        line=entry.lineno,
                    )
                    errors = True
                    target = None

            try:
                normalized = normalize.normalize_url_pipeline(entry.url)
                renormalized = normalize.normalize_url_pipeline(normalized)
                normalized_target = (
                    normalize.normalize_url_pipeline(target)
                    if target is not None
                    else None
                )
            except ValueError as e:
                print_error(f"Normalization failed: {e}", path=path, line=entry.lineno)
                errors = True
            else:
                if normalized != renormalized:
                    print_error(
                        f"Normalizer not idempotent\n{entry.url}\n"
                        f"-> {normalized}\n-> {renormalized}",
                        path=path,
                        line=entry.lineno,
                    )
                    errors = True
                if normalized_target is not None and normalized != normalized_target:
                    print_error(
                        "Equivalence claim not upheld by reference normalizer\n"
                        f"{entry.url}\n  normalizes to {normalized}\n"
                        f"{target}\n  normalizes to {normalized_target}",
                        path=path,
                        line=entry.lineno,
                    )
                    errors = True
            previous_valid = entry

    for rule in Rule.rules():
        if rule.name not in covered_rules:
            parent_info = parsed_abnf.coverage_parents.get(rule.name)
            coverage_parent = parent_info[0] if parent_info else None

            if coverage_parent is None or coverage_parent in covered_rules:
                span = parsed_abnf.parser_definition_locations.get(rule)
                coverage_root = rule.name

                # If we have a description on this node, we want to show it.
                description = parent_info[1] if parent_info else None

                while (
                    parent_info := parsed_abnf.coverage_parents.get(coverage_root)
                ) is not None:
                    coverage_root = parent_info[0]

                if span is not None:
                    coverage_id = coverage_root
                    if debug:
                        coverage_id += f"[{rule.name}]"
                    msg = f"ABNF rule {coverage_id} not covered"
                    if description:
                        msg += f" ({description})"
                    source_location_manager.print_error_with_span(span, msg)
                    errors = True
    return errors


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--debug", action="store_true")

    args = ap.parse_args()
    source_location_manager = SourceLocationManager()
    parsed_abnf = validate_abnf(source_location_manager=source_location_manager)

    errors = (
        validate_schemes()
        or parsed_abnf.errors
        or validate_url_examples(
            source_location_manager=source_location_manager,
            parsed_abnf=parsed_abnf,
            debug=args.debug,
        )
    )
    if errors:
        sys.exit(1)


if __name__ == "__main__":
    main()
