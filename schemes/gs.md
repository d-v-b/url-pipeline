# `gs:` root URL scheme

- Version: 1

This is a root URL scheme that specifies a path within a Google Cloud Storage
(GCS) bucket.

> [!NOTE]
>
> This always refers to the official Google Cloud Storage service, not a
> separate endpoint that implements the same protocol.

The endpoint, protocol (e.g. HTTP XML, HTTP JSON, or gRPC) and credentials are
determined automatically by the implementation.

## Syntax

```abnf
root-sub-url =/ gs-url
gs-url       =  "gs://" gs-bucket [ "/" gs-path ]
gs-bucket    =  3*220( pchar ) ; GCS imposes additional bucket name restrictions
gs-path      =  *( pchar / "/" ) ; GCS imposes additional object name restrictions
```

> [!NOTE]
>
> In the unusual case that the path to a `file` resource ends with `/`, it must
> be percent-encoded as `%2F`, as otherwise it would be syntactically identified
> as a directory.

## Resource kind

If the path is empty or ends with `/`, the resultant resource kind is known
syntactically to be a `directory`.

Otherwise, the resultant resource kind may be either `file` or `directory`.

## Examples

- `gs://bucket` (bare bucket)

- `gs://bucket/`

  Bucket with empty path.

- `gs://bucket/path/within/bucket`

  Path within a bucket

- `gs://aaa`

  Root of bucket with minimum-length name.

- `gs://label1-is-sixty-two-characters-long-xxxxxxxxxxxxxxxxxxxxxxxxxx.label2-is-sixty-two-characters-long-yyyyyyyyyyyyyyyyyyyyyyyyyy.label3-is-sixty-two-characters-long-zzzzzzzzzzzzzzzzzzzzzzzzzz.label4-is-thirty-one-characters`

  Root of bucket with maximum-length name.

## Invalid examples

- `gs://`

  Invalid: the bucket name is required.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/kvstore/gcs/index.html#json-KvStoreUrl/gcs)
- [Neuroglancer](https://neuroglancer-docs.web.app/datasource/gcs/index.html)
