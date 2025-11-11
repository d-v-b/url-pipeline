# `tiff:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for specifying a
[TIFF](https://en.wikipedia.org/wiki/TIFF) image.

## Base resource kind

The base resource must refer to a `file`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url =/ tiff-url
tiff-url        =  "tiff" [ ":" ]
```

## Resource kind

The resultant [data resource kind](../README.md#data-resource-kinds) is an
`array` corresponding to the image content.

## Examples

- `file:/path/to/image.tiff|tiff:`

  Refers to the content of the image at the local filesystem path
  `/path/to/image.tiff`.

- `file:/path/to/image.tiff|tiff`

  Equivalent to the above.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/driver/image/tiff/index.html#json-TensorStoreUrl/tiff)
