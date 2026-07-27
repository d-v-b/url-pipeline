# `png:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for specifying a
[PNG](https://en.wikipedia.org/wiki/PNG) image.

## Base resource kind

The base resource must refer to a `file`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url =/ png-url
png-url         =  "png" [ ":" ]
```

## Resource kind

The resultant [data resource kind](../README.md#data-resource-kinds) is an
`array` corresponding to the image content.

## Examples

- `file:/path/to/image.png|png:`

  Refers to the content of the image at the local filesystem path
  `/path/to/image.png`.

- `file:/path/to/image.png|png`

  Equivalent to the above.

## Invalid examples

- `file:/path/to/image.png|png:x`

  Invalid: the `png:` scheme does not accept a path.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/driver/image/png/index.html#json-TensorStoreUrl/png)
