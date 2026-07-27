# Design: negative examples and verified equivalences for the URL pipeline spec

- Date: 2026-07-27
- Status: approved
- Context:
  [zarr-python#2943](https://github.com/zarr-developers/zarr-python/issues/2943)
  test-gap discussion. The spec's lint tooling (`scripts/lint.py`) currently
  verifies only that documented examples parse and fully cover the ABNF grammar.
  It has no way to assert that a URL must _not_ parse (gap 1), and it never
  verifies the "Equivalent to ..." semantic claims already present in the scheme
  docs (gap 2). This design closes both gaps.

## Goals

1. Negative examples: documented-invalid URLs that the linter asserts fail to
   parse.
2. Verified equivalences: the linter mechanically verifies every "Equivalent to"
   claim in the docs via a reference normalizer.

Out of scope: the full semantic conformance suite (oracle-generated storage
states), machine-readable JSON corpus export. Both are follow-ups that build on
this work.

## A. Grammar and doc corrections (prerequisite)

Two scheme grammars accept forms their prose forbids. All other path-bearing
schemes (memory, hdf5, n5, ocdbt, icechunk) already encode leading-slash
constraints in their ABNF. Tighten the two outliers to match, so the prose
constraints become grammar-enforced and thus testable as negative examples:

- **schemes/zip.md**:

  ```abnf
  zip-url  =  "zip" [ ":" [ "/" ] zip-path ]
  zip-path =  [ pchar *( pchar / "/" ) ]
  ```

  (Identical in shape to hdf5/n5.) Prose keeps "a leading `/` is ignored"; "more
  than one leading slash is invalid" is now true of the grammar itself. Add
  whatever examples the coverage checker demands for the new branches (e.g.
  `file:/path/to/archive.zip|zip:` as an equivalence with `...|zip`).

- **schemes/zarr.md**: same tightening for `zarr-path`:

  ```abnf
  zarr-url  =  zarr-scheme [ ":" [ "/" ] zarr-path ]
  zarr-path =  [ pchar *( pchar / "/" ) ]
  ```

  Plus: add the missing prose sentence ("a leading `/` is ignored; more than one
  leading slash is invalid") and add path-bearing examples
  (`...|zarr3:path/to/array` and `...|zarr3:/path/to/array` as an equivalence
  pair). zarr.md currently has zero non-empty-path examples; the tightened
  grammar's coverage obligations require them anyway.

Consistency edits so the equivalence harvester needs exactly two target forms:

- schemes/zip.md: "This is equivalent to the example above; ..." → "Equivalent
  to the above; ...".
- schemes/ocdbt.md: the bare-sub-URL target `` `ocdbt:path/within/repo` `` → the
  full-pipeline form `` `file:///path/to/repo.ocdbt/|ocdbt:path/within/repo` ``
  (matching icechunk.md's style).

Rationale for tightening rather than a prose-only or linter-side validity layer:
it removes an inconsistency within the spec (hdf5/n5 are structurally identical
to zip and already tight), and an unparseable `zip://...` keeps the
authority-like `//` slot reserved for future syntax the way ocdbt/icechunk use
it for version/ref selectors.

## B. Negative examples

Convention: a new **optional** section per scheme file:

```markdown
## Invalid examples

- `file:/path/to/archive.zip|zip://a`

  Invalid: more than one leading slash before the path.
```

Same bullet style as `## Examples`; each bullet followed by a prose line
explaining why it is invalid. README.md gets an `### Invalid examples`
subsection in the Specification section (after Nonstandard schemes, since the
pipeline-level cases include a nonstandard-scheme example) for structural
negatives.

Linter behavior: bullets under an "Invalid examples" heading must raise
`ParseError` when parsed as `absolute-url-pipeline`. A negative example that
parses is a lint error. (This check is exactly what would have caught the
zip/zarr prose–grammar drift.) Invalid examples contribute no grammar coverage,
and the uppercase-scheme variant check does not apply to them.

Seed corpus:

- **README.md** (structural): empty adapter sub-URL (`file:/a||zip:`), trailing
  `|`, scheme-less string (`path/no/scheme`), fragment (`file:/a#frag`), space
  in URL, nonstandard scheme missing the required vendor dot (`custom:x`).
- **Per scheme** (documented edge cases): `memory:///p` (three slashes);
  `...|zip://p`, `...|zarr3://p`, `...|hdf5://p`, `...|n5://p` (double leading
  slash, post-tightening); `...|ocdbt://main/` (not a valid version);
  `...|icechunk://main/` (ref must be `branch.*`, `tag.*`, or a snapshot id);
  `...|byte-range:1000` (missing end bound); `s3://ab` (bucket shorter than 3
  chars); `...|json:x` (JSON Pointer must start with `/`).
- **Suffix-less schemes** (png, jpeg, bmp, webp, avif, tiff, gzip, zstd, ...): a
  uniform `...|png:x`-style negative wherever the grammar forbids a suffix.
  Verify against each grammar at implementation time; skip any scheme where the
  form actually parses.

## C. Equivalence harvesting

Scope: `## Examples` sections only. An example bullet whose explanation
paragraph **starts with** "Equivalent to" declares an equivalence pair, with
exactly two target forms:

1. `Equivalent to the above` — target is the previous example bullet in the same
   file.
2. `` Equivalent to `URL` `` — target is a full URL pipeline. Wrapped lines are
   handled (the paragraph is joined until a blank line or the next bullet). The
   target URL is also parse-validated.

Mid-sentence, lowercase "equivalent to" (README Related Work sections, file.md's
Windows-share note) is ignored by construction. This harvests the ~25 pairs
already present in the docs with no churn beyond the two edits in section A.

## D. Reference normalizer (`scripts/normalize.py`)

New module, imported by `lint.py` and runnable as a CLI
(`uv run scripts/normalize.py <url>` prints the canonical form) — a small
reference implementation, not just test plumbing.

Algorithm: split the pipeline on `|` (safe: `|` cannot occur inside a sub-URL),
split each sub-URL at the first `:`, lowercase the scheme, dispatch to a
per-scheme canonicalizer for the remainder:

| Rule                                                   | Schemes                                                                      |
| ------------------------------------------------------ | ---------------------------------------------------------------------------- |
| strip up to 2 leading slashes from path                | memory                                                                       |
| strip 1 leading slash from path                        | zip, zarr/zarr2/zarr3, hdf5, n5, ocdbt (path branch), icechunk (path branch) |
| unify bare `scheme` with `scheme:`                     | all adapter schemes                                                          |
| drop empty or `localhost` authority (case-insensitive) | file                                                                         |
| unify empty path with `/`                              | s3, s3+http, s3+https                                                        |
| expand default ref to `//branch.main/`                 | icechunk                                                                     |
| leading slash significant — path untouched             | json                                                                         |
| passthrough (scheme lowercasing only)                  | http, https, gs, byte-range, unknown/nonstandard schemes                     |

Where the spec claims equivalence without prescribing a canonical direction
(`zarr3` vs `zarr3:`; `s3://bucket` vs `s3://bucket/`), the normalizer picks
one, documents the choice in its docstring, and the PR description flags the
choices for the spec editor. Pair verification is direction-free, so these
choices affect only the canonical output, not what the linter accepts.

Errors: input that does not parse as `absolute-url-pipeline` raises (CLI exits
nonzero with a message). The normalizer never guesses on malformed input.

## E. Lint integration (`scripts/lint.py`)

`validate_url_examples` becomes section-aware: it tracks the current markdown
heading while scanning lines. Three new checks, all reported through the
existing `print_error` file:line machinery:

1. **Must-fail**: bullets under "Invalid examples" headings must raise
   `ParseError`; parsing successfully is an error.
2. **Pair verification**: for each harvested pair (X, Y):
   `normalize(X) == normalize(Y)`; explicit targets Y must also parse.
3. **Idempotence**: for every valid example U:
   `normalize(normalize(U)) == normalize(U)` — a free sanity check on the
   normalizer itself.

Existing behavior (positive parse check, uppercase-scheme variants, coverage
obligations) is unchanged. `uv run scripts/lint.py` remains the single entry
point CI calls; no CI changes.

## F. Tests

Per the repo owner's testing convention: `tests/test_normalize.py` with

- one parametrized test asserting expected canonical output for reasonable
  inputs across all scheme rules, and
- one test per error case (unparseable input; unknown-scheme passthrough is a
  positive case, not an error).

pytest is added as a dev dependency. The lint script run against the real spec
docs remains the integration test.

## Acceptance

- `uv run scripts/lint.py` passes on the updated docs.
- Reverting the zip grammar tightening (leaving its negative example in place)
  makes lint fail — demonstrating the must-fail check works.
- Removing an icechunk default-ref expansion from the normalizer makes lint fail
  on the icechunk pairs — demonstrating pair verification works.
- `uv run pytest` passes.
