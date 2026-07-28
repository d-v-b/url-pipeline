# `s3+http:` and `s3+https:` root URL schemes

- Version: 1

This is a root URL scheme that specifies a path on an S3-compatible HTTP
endpoint.

## Syntax

```abnf
root-sub-url =/ s3-http-url
s3-http-url  =  "s3+http" [ "s" ] ":" http-authority [ "/" http-path ]
```

The URL syntax is AMBIGUOUSLY either:

- `s3+https://endpoint/path/within/bucket`, assuming `endpoint` corresponds to a
  single bucket, e.g. `s3+https://mybucket.s3.amazonaws.com/bucket/path`, or;

- `s3+https://endpoint/bucket/path/within/bucket`, assuming `endpoint`
  corresponds to multiple buckets, e.g.
  `s3+https://s3.amazonaws.com/bucket/path`.

The appropriate credentials (and bucket region for non-anonymous access) must be
determined automatically.

For most operations, e.g. to GET a single object, this ambiguity does not
matter, but for LIST operations the implementation must determine the path to
the root of the bucket, e.g. by initially attempting the LIST operation with
both possible paths and checking which one succeeds. For subsequent operations
on the same endpoint the result can be cached to avoid overhead.

## Resource kind

If the path is empty or ends with `/`, the resource kind is known syntactically
to be a `directory`.

Otherwise, the resultant resource kind may be either `file` or `directory`.

## Examples

- `s3+https://mybucket.s3.amazonaws.com/path/to/file`

  Refers to `file` at `path/to/file` within the bucket `mybucket` on AWS S3.

- `s3+https://s3.amazonaws.com/mybucket/path/to/file`

  Refers to `file` at `path/to/file` within the bucket `mybucket` on AWS S3.

- `s3+http://example.com`

  Refers to the root directory of the S3-compatible endpoint
  `http://example.com`.

- `s3+http://example.com/`

  Equivalent to the above.

## Invalid examples

- `s3+http://`

  Invalid: the endpoint host is required.

## Implementations

- [Neuroglancer](https://neuroglancer-docs.web.app/datasource/s3/index.html)
