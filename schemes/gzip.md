# `gzip:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for
[Gzip-compressed](https://en.wikipedia.org/wiki/Gzip) files.

## Base resource kind

The base resource must refer to a `file`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url =/ gzip-url
gzip-url        =  "gzip" [ ":" ]
```

## Resource kind

The resultant [data resource kind](../README.md#data-resource-kinds) is a
`file`.

## Examples

- `file:/path/to/data.gz|gzip:`

  Refers to the _decoded_ content of the gzip-compressed file at the local
  filesystem path `/path/to/data.gz`.

- `file:/path/to/data.gz|gzip`

  Equivalent to the above.

## Invalid examples

- `file:/path/to/data.gz|gzip:x`

  Invalid: the `gzip:` scheme does not accept a path.

## Implementations

- [Neuroglancer](https://neuroglancer-docs.web.app/datasource/gzip/index.html)
