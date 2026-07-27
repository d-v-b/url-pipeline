# `bmp:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for specifying a
[BMP](https://en.wikipedia.org/wiki/BMP_file_format) image.

## Base resource kind

The base resource must refer to a `file`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url =/ bmp-url
bmp-url         =  "bmp" [ ":" ]
```

## Resource kind

The resultant [data resource kind](../README.md#data-resource-kinds) is an
`array` corresponding to the image content.

## Examples

- `file:/path/to/image.bmp|bmp:`

  Refers to the content of the image at the local filesystem path
  `/path/to/image.bmp`.

- `file:/path/to/image.bmp|bmp`

  Equivalent to the above.

## Invalid examples

- `file:/path/to/image.bmp|bmp:x`

  Invalid: the `bmp:` scheme does not accept a path.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/driver/image/bmp/index.html#json-TensorStoreUrl/bmp)
