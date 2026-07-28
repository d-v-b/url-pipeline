# `zip:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for [ZIP
archives](https://en.wikipedia.org/wiki/ZIP_(file_format).

## Base resource kind

The base resource must refer to a `file`
[data resource kind](../README.md#data-resource-kinds) (not to be confused with
the [file: URL scheme](./file.md)).

## Syntax

```abnf
adapter-sub-url =/ zip-url
zip-url         =  "zip" [ ":" [ "/" ] zip-path ]
zip-path        =  [ pchar *( pchar / "/" ) ]
```

An optional leading `/` before the `<zip-path>` is ignored. More than one
leading slash is invalid.

## Examples

- `file:/path/to/archive.zip|zip:path/to/file.txt`

  Refers to the `path/to/file.txt` entry of the ZIP archive at the local
  filesystem path `/path/to/archive.zip`.

- `file:/path/to/archive.zip|zip`

  Refers to the root directory of the ZIP archive.

- `file:/path/to/archive.zip|zip:/path/to/file.txt`

  Equivalent to `file:/path/to/archive.zip|zip:path/to/file.txt`; the leading
  `/` is ignored.

- `file:/path/to/archive.zip|zip:a`

  Refers to the `a` entry of the ZIP archive.

- `file:/path/to/outer.zip|zip:path/to/inner.zip|zip:path/to/file.txt`

  Refers to the `path/to/file.txt` entry of the nested ZIP archive contained as
  the `path/to/inner.zip` entry of the ZIP archive at the local filesystem path
  `/path/to/outer.zip`.

## Invalid examples

- `file:/path/to/archive.zip|zip://a`

  Invalid: more than one leading slash before the `<zip-path>`.

## Resource kind

If the path is empty or ends with `/`, the resultant resource kind is known
syntactically to be a `directory`.

Otherwise, the resultant resource kind may be either `file` or `directory`.

## Normalization

In the normalized representation:

- `zip-path` does not start with `/`, and
- only characters that cannot otherwise be represented in `zip-path` are percent
  encoded.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/kvstore/zip/index.html#json-KvStoreUrl/zip)
- [Neuroglancer](https://neuroglancer-docs.web.app/datasource/zip/index.html)
