# URL Pipeline Test Gaps Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use
> superpowers:subagent-driven-development (recommended) or
> superpowers:executing-plans to implement this plan task-by-task. Steps use
> checkbox (`- [ ]`) syntax for tracking.

**Goal:** Add negative-example and verified-equivalence checking to the URL
pipeline spec's lint tooling, closing test gaps 1 and 2 from the
zarr-python#2943 discussion.

**Architecture:** Tighten the two ABNF grammars (zip, zarr) whose prose forbids
what the grammar accepts; add an optional `## Invalid examples` doc section
whose bullets the linter asserts _fail_ to parse; harvest the existing
"Equivalent to …" prose into pairs verified by a new string-level reference
normalizer (`scripts/normalize.py`).

**Tech Stack:** Python 3.14, `uv`, `abnf` library, pytest (new dev dep). Spec:
`docs/superpowers/specs/2026-07-27-url-pipeline-test-gaps-design.md`.

## Global Constraints

- Run all commands from the repo root with `uv run …` (Python is uv-managed,
  `requires-python = ">=3.14"`).
- All new/modified Python must pass ruff rules `C4, PTH, I, ANN, SIM, F`
  (annotate every function) plus `ruff format` and `ty check`.
- Before every commit run: `SKIP=lychee uv run pre-commit run --all-files`
  (hooks: lint, format-abnf, dprint, ruff, ty). Re-stage anything the formatters
  change. `lychee` needs network; it runs only in Task 6.
- Commit messages: conventional commits with trailer
  `Assisted-by: ClaudeCode:claude-fable-5`.
- Do NOT bump any `- Version:` line in any scheme file. The grammar tightening
  is a correction of grammar/prose disagreement (covered by the spec's
  versioning exception for "minor corrections"); example additions are
  editorial.
- `uv run scripts/lint.py` prints nothing and exits 0 on success. Every
  "Expected: PASS" below means exactly that.

---

### Task 1: Tighten zip/zarr grammars + equivalence-prose consistency edits

**Files:**

- Modify: `schemes/zip.md`
- Modify: `schemes/zarr.md`
- Modify: `schemes/n5.md`
- Modify: `schemes/ocdbt.md`

**Interfaces:**

- Consumes: nothing.
- Produces: docs in the exact shape Tasks 3–5 assume — every "Equivalent to the
  above" refers to the _immediately preceding_ bullet; every explicit target is
  a _full pipeline_ in backticks; `zip://…`/`zarr3://…` no longer parse.

- [ ] **Step 1: Tighten the zip grammar** — in `schemes/zip.md` replace

```abnf
zip-url         =  "zip" [ ":" zip-path ]
zip-path        =  *( pchar / "/" )
```

with

```abnf
zip-url         =  "zip" [ ":" [ "/" ] zip-path ]
zip-path        =  [ pchar *( pchar / "/" ) ]
```

- [ ] **Step 2: Update the zip prose** — in `schemes/zip.md` replace the
      paragraph

```
If the `zip-path` starts with a `/`, it is ignored. More than one leading slash
is invalid.
```

with

```
An optional leading `/` before the `<zip-path>` is ignored. More than one
leading slash is invalid.
```

- [ ] **Step 3: Tighten the zarr grammar** — in `schemes/zarr.md` replace

```abnf
zarr-url        =  zarr-scheme [ ":" zarr-path ]
zarr-scheme     =  "zarr" / "zarr2" / "zarr3"
zarr-path       =  *( pchar / "/" )
```

with

```abnf
zarr-url        =  zarr-scheme [ ":" [ "/" ] zarr-path ]
zarr-scheme     =  "zarr" / "zarr2" / "zarr3"
zarr-path       =  [ pchar *( pchar / "/" ) ]
```

and insert this paragraph directly after the existing paragraph "The `zarr2:`
and `zarr3:` schemes explicitly indicate …":

```
The `<zarr-path>` specifies the path of a node within the Zarr hierarchy. An
optional leading `/` before the `<zarr-path>` is ignored. More than one leading
slash is invalid.
```

- [ ] **Step 4: Run lint to see the exact coverage failures (the "failing
      test")**

Run: `uv run scripts/lint.py` Expected: exit 1 with exactly these three errors:

```
schemes/zarr.md:<line>:27: ABNF rule zarr-path not covered (minimum count of 0)
schemes/zarr.md:<line>:39: ABNF rule zarr-url not covered (option present)
schemes/zip.md:<line>:27: ABNF rule zip-path not covered (minimum count of 0)
```

- [ ] **Step 5: Add the zip coverage example** — in `schemes/zip.md`, insert
      before the bullet
      `` - `file:/path/to/outer.zip|zip:path/to/inner.zip|zip:path/to/file.txt` ``:

```markdown
- `file:/path/to/archive.zip|zip:a`

  Refers to the `a` entry of the ZIP archive.
```

- [ ] **Step 6: Add the zarr examples** — in `schemes/zarr.md`, insert before
      `## Implementations` (after the last existing example):

```markdown
- `file:///path/to/node.zarr/|zarr3:path/to/array`

  Refers to the Zarr v3 array or group at the path `path/to/array` within the
  Zarr hierarchy specified by the base URL.

- `file:///path/to/node.zarr/|zarr3:/path/to/array`

  Equivalent to the above; the leading `/` is ignored.

- `file:///path/to/node.zarr/|zarr3:a`

  Refers to the Zarr v3 array or group at the path `a` within the Zarr hierarchy
  specified by the base URL.
```

- [ ] **Step 7: Fix zip.md's ambiguous equivalence prose** — the explanation
      under `` - `file:/path/to/archive.zip|zip:/path/to/file.txt` `` currently
      says "This is equivalent to the example above; …" but the physically
      preceding bullet is `…|zip` (the semantically intended one is two above).
      Replace that explanation paragraph with:

```
Equivalent to `file:/path/to/archive.zip|zip:path/to/file.txt`; the leading
`/` is ignored.
```

- [ ] **Step 8: Fix n5.md's ambiguous equivalence prose** — the explanation
      under `` - `file:///tmp/data.n5/|n5:/path/to/array` `` says "Equivalent to
      the above; …" but the preceding bullet is `…|n5:a`. Replace that
      explanation with:

```
Equivalent to `file:///tmp/data.n5/|n5:path/to/array`; the leading `/` is
ignored.
```

- [ ] **Step 9: Make ocdbt.md's target a full pipeline** — replace the
      explanation

```
Equivalent to `ocdbt:path/within/repo`; the leading `/` is ignored.
```

with

```
Equivalent to `file:///path/to/repo.ocdbt/|ocdbt:path/within/repo`; the
leading `/` is ignored.
```

- [ ] **Step 10: Run lint**

Run: `uv run scripts/lint.py` Expected: PASS (exit 0, no output).

- [ ] **Step 11: Format and commit**

```bash
SKIP=lychee uv run pre-commit run --all-files
git add schemes/zip.md schemes/zarr.md schemes/n5.md schemes/ocdbt.md
git commit -m "fix: encode leading-slash constraints in zip/zarr grammars

The prose already declared multiple leading slashes invalid (zip) but the
ABNF accepted them; zarr had neither. Matches the tight form already used
by hdf5/n5/memory/ocdbt/icechunk. Also makes every equivalence claim refer
unambiguously to the previous bullet or to an explicit full pipeline.

Assisted-by: ClaudeCode:claude-fable-5"
```

---

### Task 2: Reference normalizer with tests

**Files:**

- Modify: `pyproject.toml`
- Create: `tests/test_normalize.py`
- Create: `scripts/normalize.py`

**Interfaces:**

- Consumes: nothing.
- Produces: `normalize.normalize_url_pipeline(url: str) -> str` — raises
  `ValueError` for structurally malformed input (empty sub-URL, no scheme);
  purely string-level, does NOT validate against the grammar. Task 5's lint
  integration imports it as `import normalize`.

- [ ] **Step 1: Add pytest** — in `pyproject.toml`, add `"pytest>=8.4"` to the
      `dev` dependency group and append:

```toml
[tool.pytest.ini_options]
pythonpath = ["scripts"]
testpaths = ["tests"]
```

- [ ] **Step 2: Write the failing tests** — create `tests/test_normalize.py`:

```python
import pytest

import normalize


@pytest.mark.parametrize(
    ("url", "expected"),
    [
        # scheme case-insensitivity
        ("FILE:/p|ZIP:a", "file:/p|zip:a"),
        # memory: up to two leading slashes are not part of the path
        ("memory:", "memory:"),
        ("memory:/", "memory:"),
        ("memory://", "memory:"),
        ("memory:/path/to/resource", "memory:path/to/resource"),
        ("memory://path/to/resource", "memory:path/to/resource"),
        # file: empty and localhost authorities are dropped
        ("file:/path/to/file.txt", "file:/path/to/file.txt"),
        ("file:///path/to/file.txt", "file:/path/to/file.txt"),
        ("file://localhost/path/to/file.txt", "file:/path/to/file.txt"),
        ("file://LOCALHOST/path/to/file.txt", "file:/path/to/file.txt"),
        ("file://somehost/share/f.txt", "file://somehost/share/f.txt"),
        # s3-like roots include the trailing slash
        ("s3://bucket", "s3://bucket/"),
        ("s3://bucket/", "s3://bucket/"),
        ("s3://bucket/path", "s3://bucket/path"),
        ("s3+http://example.com", "s3+http://example.com/"),
        ("s3+https://example.com/p", "s3+https://example.com/p"),
        # bare adapters keep the colon
        ("file:/a.zip|zip", "file:/a.zip|zip:"),
        ("file:/d/|zarr3", "file:/d/|zarr3:"),
        ("file:/f|json", "file:/f|json:"),
        # path adapters: a single leading slash is ignored
        ("file:/a.zip|zip:/p/f", "file:/a.zip|zip:p/f"),
        ("file:/d/|zarr3:/g/a", "file:/d/|zarr3:g/a"),
        ("file:/f.h5|hdf5:/g", "file:/f.h5|hdf5:g"),
        ("file:/d.n5/|n5:/g", "file:/d.n5/|n5:g"),
        # ocdbt: path branch strips the slash, version branch untouched
        ("file:/r/|ocdbt:/p", "file:/r/|ocdbt:p"),
        ("file:/r/|ocdbt://v123/", "file:/r/|ocdbt://v123/"),
        # icechunk: the default ref is expanded
        ("file:/r/|icechunk", "file:/r/|icechunk://branch.main/"),
        ("file:/r/|icechunk:", "file:/r/|icechunk://branch.main/"),
        ("file:/r/|icechunk:p/", "file:/r/|icechunk://branch.main/p/"),
        ("file:/r/|icechunk:/p/", "file:/r/|icechunk://branch.main/p/"),
        ("file:/r/|icechunk://tag.v1/p", "file:/r/|icechunk://tag.v1/p"),
        # json: the leading slash is significant
        ("file:/f|json:/a/b", "file:/f|json:/a/b"),
        # passthrough schemes
        ("http://example.com/p?q=1", "http://example.com/p?q=1"),
        ("gs://bucket/p", "gs://bucket/p"),
        ("file:/f|byte-range:10-20", "file:/f|byte-range:10-20"),
        ("A.B://x", "a.b://x"),
    ],
)
def test_normalize_url_pipeline(url: str, expected: str) -> None:
    assert normalize.normalize_url_pipeline(url) == expected
    # normalization is idempotent
    assert normalize.normalize_url_pipeline(expected) == expected


def test_empty_sub_url_raises() -> None:
    with pytest.raises(ValueError, match="Not a valid sub-URL"):
        normalize.normalize_url_pipeline("file:/a||zip:")


def test_missing_scheme_raises() -> None:
    with pytest.raises(ValueError, match="Not a valid sub-URL"):
        normalize.normalize_url_pipeline("path/no/scheme")
```

- [ ] **Step 3: Run tests to verify they fail**

Run: `uv run pytest -q` Expected: collection error —
`ModuleNotFoundError: No module named 'normalize'`.

- [ ] **Step 4: Implement the normalizer** — create `scripts/normalize.py`:

```python
#!/usr/bin/env python3
"""Reference normalizer for URL pipelines.

Produces the canonical form of a URL pipeline according to the
normalization/equivalence rules stated in the individual scheme
specifications.

Where the specification states an equivalence without prescribing which form
is canonical, this module makes the following choices:

- Adapter sub-URLs with an empty scheme-specific part keep the ":"
  (``zarr3:``, not ``zarr3``).
- ``s3:`` / ``s3+http:`` / ``s3+https:`` URLs referring to the root include
  the trailing "/" (``s3://bucket/``, not ``s3://bucket``).
- ``file:`` URLs use the no-authority form (``file:/path``): an empty or
  ``localhost`` authority is dropped; other authorities are lowercased.
- ``icechunk:`` refs are fully expanded (``icechunk://branch.main/path``).

This module performs purely string-level normalization; it does not verify
that the input conforms to the URL pipeline grammar. ``lint.py`` invokes it
only on grammar-validated examples; the CLI validates before normalizing.
"""

import re
import sys

_SUB_URL_RE = re.compile(r"^([a-zA-Z][a-zA-Z0-9+.-]*)(?::(.*))?$", re.DOTALL)


def _strip_one_leading_slash(rest: str) -> str:
    return rest.removeprefix("/")


def _normalize_memory(rest: str) -> str:
    return re.sub(r"^/{1,2}", "", rest)


def _normalize_file(rest: str) -> str:
    if not rest.startswith("//"):
        return rest
    authority, slash, path = rest[2:].partition("/")
    if authority.lower() in ("", "localhost"):
        return f"{slash}{path}"
    return f"//{authority.lower()}{slash}{path}"


def _normalize_s3_like(rest: str) -> str:
    if rest.startswith("//") and "/" not in rest[2:]:
        return rest + "/"
    return rest


def _normalize_ocdbt(rest: str) -> str:
    if rest.startswith("//"):
        return rest
    return _strip_one_leading_slash(rest)


def _normalize_icechunk(rest: str) -> str:
    if rest.startswith("//"):
        return rest
    return "//branch.main/" + _strip_one_leading_slash(rest)


_SCHEME_NORMALIZERS = {
    "memory": _normalize_memory,
    "file": _normalize_file,
    "s3": _normalize_s3_like,
    "s3+http": _normalize_s3_like,
    "s3+https": _normalize_s3_like,
    "zip": _strip_one_leading_slash,
    "zarr": _strip_one_leading_slash,
    "zarr2": _strip_one_leading_slash,
    "zarr3": _strip_one_leading_slash,
    "hdf5": _strip_one_leading_slash,
    "n5": _strip_one_leading_slash,
    "ocdbt": _normalize_ocdbt,
    "icechunk": _normalize_icechunk,
}


def normalize_sub_url(sub_url: str) -> str:
    match = _SUB_URL_RE.match(sub_url)
    if match is None:
        raise ValueError(f"Not a valid sub-URL: {sub_url!r}")
    scheme = match.group(1).lower()
    rest = match.group(2) or ""
    normalizer = _SCHEME_NORMALIZERS.get(scheme)
    if normalizer is not None:
        rest = normalizer(rest)
    return f"{scheme}:{rest}"


def normalize_url_pipeline(url: str) -> str:
    return "|".join(normalize_sub_url(sub_url) for sub_url in url.split("|"))


def main() -> None:
    import argparse

    import abnf
    import lint

    ap = argparse.ArgumentParser(
        description="Print the canonical form of a URL pipeline."
    )
    ap.add_argument("url")
    args = ap.parse_args()
    lint.validate_abnf(source_location_manager=lint.SourceLocationManager())
    rule = lint.Rule("absolute-url-pipeline")
    try:
        rule.parse_all(args.url)
    except abnf.ParseError:
        print(f"error: not a valid URL pipeline: {args.url}", file=sys.stderr)
        raise SystemExit(1) from None
    print(normalize_url_pipeline(args.url))


if __name__ == "__main__":
    main()
```

(The `lint` import is inside `main()` deliberately: `lint.py` will import
`normalize` at module level in Task 5, and the lazy import avoids a circular
import while letting the CLI reuse the grammar loader.)

- [ ] **Step 5: Run tests to verify they pass**

Run: `uv run pytest -q` Expected: `37 passed`.

- [ ] **Step 6: Format and commit**

```bash
SKIP=lychee uv run pre-commit run --all-files
git add pyproject.toml uv.lock scripts/normalize.py tests/test_normalize.py
git commit -m "feat: add reference URL pipeline normalizer

Assisted-by: ClaudeCode:claude-fable-5"
```

---

### Task 3: Invalid-example support in lint.py, seeded with zip.md

**Files:**

- Modify: `scripts/lint.py` (function `validate_url_examples`, plus new helpers
  above it)
- Modify: `schemes/zip.md`

**Interfaces:**

- Consumes: nothing from earlier tasks.
- Produces: `ExampleEntry` NamedTuple
  (`lineno: int, url: str, is_invalid: bool, equivalent_to: str | None, equivalent_to_above: bool`)
  and `collect_example_entries(content: str) -> list[ExampleEntry]` — Task 5
  consumes the equivalence fields.

- [ ] **Step 1: Add the entry collector** — in `scripts/lint.py`, insert
      immediately before `def validate_url_examples(`:

```python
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
        if ":" not in example and "|" not in example:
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
```

- [ ] **Step 2: Rewrite the per-file loop of `validate_url_examples`** — replace
      the entire `for path in all_paths:` block (currently the lines from
      `for path in all_paths:` down to just before `for rule in Rule.rules():`)
      with:

```python
    for path in all_paths:
        content = path.read_text("utf-8")
        for entry in collect_example_entries(content):
            if entry.is_invalid:
                try:
                    url_pipeline_rule.parse_all(entry.url)
                except abnf.ParseError:
                    if debug:
                        print(f"Invalid example fails to parse as expected: {entry.url}")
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
```

(Behavior is unchanged for existing docs: same bullet regex, same non-URL
heuristic, same uppercase variants, same coverage collection. The docstring line
`"""Validates backticked examples in markdown files."""` and everything
before/after the loop stay as-is.)

- [ ] **Step 3: Run lint to verify behavior is preserved**

Run: `uv run scripts/lint.py` Expected: PASS.

- [ ] **Step 4: Seed zip.md** — in `schemes/zip.md`, insert immediately before
      `## Resource kind`:

```markdown
## Invalid examples

- `file:/path/to/archive.zip|zip://a`

  Invalid: more than one leading slash before the `<zip-path>`.
```

- [ ] **Step 5: Run lint**

Run: `uv run scripts/lint.py` Expected: PASS (the seeded example fails to parse,
as required).

- [ ] **Step 6: Negative control — verify the check actually fires.**
      Temporarily add this bullet under the new `## Invalid examples` section of
      zip.md:

```markdown
- `file:/path/to/archive.zip|zip:ok`
```

Run: `uv run scripts/lint.py` Expected: exit 1 with:

```
schemes/zip.md:<line>: Invalid example unexpectedly parses
file:/path/to/archive.zip|zip:ok
```

Then **remove the temporary bullet** and re-run lint. Expected: PASS.

- [ ] **Step 7: Format and commit**

```bash
SKIP=lychee uv run pre-commit run --all-files
git add scripts/lint.py schemes/zip.md
git commit -m "feat: lint support for must-fail invalid examples

Assisted-by: ClaudeCode:claude-fable-5"
```

---

### Task 4: Seed invalid examples across the spec

**Files:**

- Modify: `README.md` and 22 scheme files (all except zip.md, seeded in Task 3).

**Interfaces:**

- Consumes: Task 3's must-fail check.
- Produces: the negative-example corpus. All URLs below were verified to fail
  the (post-Task-1) grammar.

- [ ] **Step 1: Add the README section** — insert into `README.md` immediately
      before the `### Format auto-detection` heading:

```markdown
### Invalid examples

The following are **not** valid URL pipelines:

- `path/no/scheme`

  Invalid: a URL pipeline must begin with a scheme.

- `file:/a|`

  Invalid: a trailing `|` implies an empty adapter sub-URL.

- `file:/a||zip:`

  Invalid: sub-URLs must not be empty.

- `|zip:`

  Invalid: the root sub-URL must not be empty.

- `file:/a#frag`

  Invalid: fragment syntax is not currently supported.

- `file:/a b`

  Invalid: space characters are not permitted in URL pipelines.

- `custom:x`

  Invalid: `custom:` is not a standard scheme, and nonstandard schemes must
  include a vendor prefix (e.g. `vendor.custom:`).
```

- [ ] **Step 2: Add per-scheme sections.** For each row, insert into the file a
      section in exactly this shape, immediately before the anchor heading:

```markdown
## Invalid examples

- `<url>`

  Invalid: <reason>.
```

| File                                  | Insert before          | URL                                                            | Reason                                                                             |
| ------------------------------------- | ---------------------- | -------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| `schemes/memory.md`                   | `## Implementations`   | `memory:///path/to/resource`                                   | at most two `/` characters may follow `memory:`                                    |
| `schemes/zarr.md`                     | `## Implementations`   | `file:///path/to/node.zarr/\|zarr3://a`                        | more than one leading slash before the `<zarr-path>`                               |
| `schemes/hdf5.md`                     | `## Implementations`   | `file:///path/to/file.h5\|hdf5://a`                            | more than one leading slash before the `<hdf5-path>`                               |
| `schemes/n5.md`                       | `## Implementations`   | `file:///tmp/data.n5/\|n5://a`                                 | more than one leading slash before the `<n5-path>`                                 |
| `schemes/ocdbt.md`                    | `## Implementations`   | `file:///path/to/repo.ocdbt/\|ocdbt://main/`                   | `main` is neither a version number (`v` followed by digits) nor a commit timestamp |
| `schemes/icechunk.md`                 | `## Resource kind`     | `file:///path/to/repo.zarr.icechunk/\|icechunk://main/`        | the ref must be `branch.<name>`, `tag.<name>`, or a snapshot id                    |
| `schemes/byte-range.md`               | `## Implementations`   | `file:/path/to/data\|byte-range:1000`                          | both the start and end bounds are required                                         |
| `schemes/s3.md`                       | `## Resource kind`     | `s3://ab`                                                      | bucket names must be at least 3 characters                                         |
| `schemes/s3+http.md`                  | `## Implementations`   | `s3+http://`                                                   | the endpoint host is required                                                      |
| `schemes/gs.md`                       | `## Implementations`   | `gs://`                                                        | the bucket name is required                                                        |
| `schemes/http.md`                     | `## Directory listing` | `http://`                                                      | the host is required                                                               |
| `schemes/file.md`                     | `## Implementations`   | `file://`                                                      | a path is required                                                                 |
| `schemes/json.md`                     | `## Implementations`   | `file:/path/to/data.json\|json:x`                              | a non-empty JSON Pointer must start with `/`                                       |
| `schemes/png.md`                      | `## Implementations`   | `file:/path/to/image.png\|png:x`                               | the `png:` scheme does not accept a path                                           |
| `schemes/jpeg.md`                     | `## Implementations`   | `file:/path/to/image.jpeg\|jpeg:x`                             | the `jpeg:` scheme does not accept a path                                          |
| `schemes/bmp.md`                      | `## Implementations`   | `file:/path/to/image.bmp\|bmp:x`                               | the `bmp:` scheme does not accept a path                                           |
| `schemes/webp.md`                     | `## Implementations`   | `file:/path/to/image.webp\|webp:x`                             | the `webp:` scheme does not accept a path                                          |
| `schemes/avif.md`                     | `## Implementations`   | `file:/path/to/image.avif\|avif:x`                             | the `avif:` scheme does not accept a path                                          |
| `schemes/tiff.md`                     | `## Implementations`   | `file:/path/to/image.tiff\|tiff:x`                             | the `tiff:` scheme does not accept a path                                          |
| `schemes/gzip.md`                     | `## Implementations`   | `file:/path/to/data.gz\|gzip:x`                                | the `gzip:` scheme does not accept a path                                          |
| `schemes/zstd.md`                     | `## Implementations`   | `file:/path/to/data.zstd\|zstd:x`                              | the `zstd:` scheme does not accept a path                                          |
| `schemes/neuroglancer-precomputed.md` | `## Implementations`   | `file:///tmp/dataset.precomputed/\|neuroglancer-precomputed:x` | the `neuroglancer-precomputed:` scheme does not accept a path                      |

(`\|` in the table denotes a literal `|` in the URL. `schemes/byte-range.md`
gets a **second** bullet in the same section:
`` `file:/path/to/data|byte-range:1000-` `` with reason "both the start and end
bounds are required".)

- [ ] **Step 3: Run lint**

Run: `uv run scripts/lint.py` Expected: PASS.

- [ ] **Step 4: Format and commit**

```bash
SKIP=lychee uv run pre-commit run --all-files
git add README.md schemes/
git commit -m "docs: seed invalid examples for every scheme

Assisted-by: ClaudeCode:claude-fable-5"
```

---

### Task 5: Equivalence verification in lint.py

**Files:**

- Modify: `scripts/lint.py`

**Interfaces:**

- Consumes: `normalize.normalize_url_pipeline` (Task 2),
  `ExampleEntry.equivalent_to` / `.equivalent_to_above` (Task 3).
- Produces: lint failure on any doc equivalence claim the reference normalizer
  cannot confirm, and on any valid example whose normalization is not
  idempotent.

- [ ] **Step 1: Import the normalizer** — in `scripts/lint.py`, after
      `import abnf.parser` add:

```python
import normalize
```

(Let `ruff check --fix` settle the import order.)

- [ ] **Step 2: Add verification to the per-file loop.** In
      `validate_url_examples`, make two edits to the loop written in Task 3:

First, add `previous_valid: ExampleEntry | None = None` directly after
`content = path.read_text("utf-8")`.

Second, append the following after the `for ex, is_upper in examples_to_check:`
block (whose last line is the `except` handler's `errors = True`), still inside
the `for entry in collect_example_entries(content):` loop:

```python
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
```

- [ ] **Step 3: Run lint**

Run: `uv run scripts/lint.py` Expected: PASS — every "Equivalent to" claim in
the docs (~28 pairs across memory, file, s3, s3+http, zip, zarr, hdf5, n5,
ocdbt, icechunk, json, and the image/compression schemes) is confirmed by the
normalizer.

- [ ] **Step 4: Mutation check — verify pair verification fires.** Temporarily
      change `_normalize_icechunk` in `scripts/normalize.py` to `return rest`
      (removing the default-ref expansion).

Run: `uv run scripts/lint.py` Expected: exit 1 with multiple
`Equivalence claim not upheld by reference normalizer` errors in
`schemes/icechunk.md`.

Revert the change, re-run lint. Expected: PASS.

- [ ] **Step 5: Format and commit**

```bash
SKIP=lychee uv run pre-commit run --all-files
git add scripts/lint.py
git commit -m "feat: verify equivalence claims via reference normalizer

Assisted-by: ClaudeCode:claude-fable-5"
```

---

### Task 6: Acceptance verification

**Files:** none (verification only; commit only if fixes are needed).

**Interfaces:**

- Consumes: everything above.
- Produces: evidence for the spec's acceptance criteria.

- [ ] **Step 1: Full lint + tests**

Run: `uv run scripts/lint.py && uv run pytest -q` Expected: lint silent,
`37 passed`.

- [ ] **Step 2: Acceptance criterion — grammar revert makes lint fail.**
      Temporarily revert the zip grammar in `schemes/zip.md` to the loose form
      (`zip-url = "zip" [ ":" zip-path ]` / `zip-path = *( pchar / "/" )`).

Run: `uv run scripts/lint.py` Expected: exit 1 including
`Invalid example unexpectedly parses` for `file:/path/to/archive.zip|zip://a`
(coverage errors may also appear).

Restore the tightened grammar, re-run lint. Expected: PASS.

- [ ] **Step 3: CLI smoke test**

Run: `uv run scripts/normalize.py "file:/r/|icechunk"` Expected output:
`file:/r/|icechunk://branch.main/`

Run: `uv run scripts/normalize.py "file:/a||zip:"` Expected: exit 1,
`error: not a valid URL pipeline: file:/a||zip:` on stderr.

- [ ] **Step 4: Full pre-commit including link check**

Run: `uv run pre-commit run --all-files` Expected: all hooks pass (lychee needs
network; if it fails for network reasons, note it and move on).
