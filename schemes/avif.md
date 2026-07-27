# `avif:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for specifying an
[AVIF](https://en.wikipedia.org/wiki/AVIF) image.

## Base resource kind

The base resource must refer to a `file`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url =/ avif-url
avif-url        =  "avif" [ ":" ]
```

## Resource kind

The resultant [data resource kind](../README.md#data-resource-kinds) is an
`array` corresponding to the image content.

## Examples

- `file:/path/to/image.avif|avif:`

  Refers to the content of the image at the local filesystem path
  `/path/to/image.avif`.

- `file:/path/to/image.avif|avif`

  Equivalent to the above.

## Invalid examples

- `file:/path/to/image.avif|avif:x`

  Invalid: the `avif:` scheme does not accept a path.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/driver/image/avif/index.html#json-TensorStoreUrl/avif)
