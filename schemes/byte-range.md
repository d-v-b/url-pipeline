# `byte-range:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for specifying a byte range within a file.

## Base resource kind

The base resource must refer to a `file`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url  =/ byte-range-url
byte-range-url   =  "byte-range:" byte-range-start "-" byte-range-end
byte-range-start =  1*DIGIT
byte-range-end   =  1*DIGIT
```

The `byte-range-start` bound is inclusive, while the `byte-range-end` bound is
exclusive.

## Resource kind

The resultant [data resource kind](../README.md#data-resource-kinds) is a
`file`.

## Examples

- `file:/path/to/data|byte-range:1000-2000`

  Refers to the byte range `[1000, 2000)` within the file at `/path/to/data` on
  the local filesystem.

- `file:/path/to/data|byte-range:0-1`

  Refers to the byte range `[0, 1)` within the file at `/path/to/data`.

## Invalid examples

- `file:/path/to/data|byte-range:1000`

  Invalid: both the start and end bounds are required.

- `file:/path/to/data|byte-range:1000-`

  Invalid: both the start and end bounds are required.

## Implementations

- [Neuroglancer](https://neuroglancer-docs.web.app/datasource/byte_range/index.html)
