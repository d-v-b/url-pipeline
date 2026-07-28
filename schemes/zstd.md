# `zstd:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for
[Zstd-compressed](https://en.wikipedia.org/wiki/Zstd) files.

## Base resource kind

The base resource must refer to a `file`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url =/ zstd-url
zstd-url        =  "zstd" [ ":" ]
```

## Resource kind

The resultant [data resource kind](../README.md#data-resource-kinds) is a
`file`.

## Examples

- `file:/path/to/data.zstd|zstd:`

  Refers to the _decoded_ content of the Zstd-compressed file at the local
  filesystem path `/path/to/data.zstd`.

- `file:/path/to/data.zstd|zstd`

  Equivalent to the above.

## Invalid examples

- `file:/path/to/data.zstd|zstd:x`

  Invalid: the `zstd:` scheme does not accept a path.

## Implementations

None yet.
