import normalize  # type: ignore[import-untyped]
import pytest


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
