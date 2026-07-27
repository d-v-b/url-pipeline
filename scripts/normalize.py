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
    import lint  # type: ignore[import-untyped]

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
