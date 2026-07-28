# `neuroglancer-precomputed:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for
[Neuroglancer precomputed](https://neuroglancer-docs.web.app/datasource/precomputed/index.html)
datasets.

## Base resource kind

The base resource must refer to a `directory`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url              =/ neuroglancer-precomputed-url
neuroglancer-precomputed-url =  "neuroglancer-precomputed" [ ":" ]
```

> [!NOTE]
>
> Currently no path component is allowed by the `neuroglancer-precomputed:` URL
> scheme.

## Resource kind

The resultant resource kind may be either `array` or `other`.

## Examples

- `file:///tmp/dataset.precomputed/|neuroglancer-precomputed:`

  Refers to the Neuroglancer precomputed dataset at the local filesystem path
  `/tmp/dataset.precomputed/`.

- `file:///tmp/dataset.precomputed/|neuroglancer-precomputed`

  Equivalent to the above.

## Invalid examples

- `file:///tmp/dataset.precomputed/|neuroglancer-precomputed:x`

  Invalid: the `neuroglancer-precomputed:` scheme does not accept a path.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/driver/neuroglancer_precomputed/index.html#json-TensorStoreUrl/neuroglancer-precomputed)
- [Neuroglancer](https://neuroglancer-docs.web.app/datasource/precomputed/index.html)
