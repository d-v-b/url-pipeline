# `jpeg:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for specifying a
[JPEG](https://en.wikipedia.org/wiki/JPEG) image.

## Base resource kind

The base resource must refer to a `file`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url =/ jpeg-url
jpeg-url        =  "jpeg" [ ":" ]
```

## Resource kind

The resultant [data resource kind](../README.md#data-resource-kinds) is an
`array` corresponding to the image content.

## Examples

- `file:/path/to/image.jpeg|jpeg:`

  Refers to the content of the image at the local filesystem path
  `/path/to/image.jpeg`.

- `file:/path/to/image.jpeg|jpeg`

  Equivalent to the above.

## Invalid examples

- `file:/path/to/image.jpeg|jpeg:x`

  Invalid: the `jpeg:` scheme does not accept a path.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/driver/image/jpeg/index.html#json-TensorStoreUrl/jpeg)
