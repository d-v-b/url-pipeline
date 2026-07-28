# `webp:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for specifying a
[WebP](https://en.wikipedia.org/wiki/WebP) image.

## Base resource kind

The base resource must refer to a `file`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url =/ webp-url
webp-url        =  "webp" [ ":" ]
```

## Resource kind

The resultant [data resource kind](../README.md#data-resource-kinds) is an
`array` corresponding to the image content.

## Examples

- `file:/path/to/image.webp|webp:`

  Refers to the content of the image at the local filesystem path
  `/path/to/image.webp`.

- `file:/path/to/image.webp|webp`

  Equivalent to the above.

## Invalid examples

- `file:/path/to/image.webp|webp:x`

  Invalid: the `webp:` scheme does not accept a path.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/driver/image/webp/index.html#json-TensorStoreUrl/webp)
