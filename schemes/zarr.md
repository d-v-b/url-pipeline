# `zarr:`, `zarr2:`, and `zarr3:` adapter URL schemes

- Version: 1

This is an adapter URL scheme for [Zarr](https://zarr.dev) arrays and groups.

## Base resource kind

The base resource must refer to a `directory`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url =/ zarr-url
zarr-url        =  zarr-scheme [ ":" [ "/" ] zarr-path ]
zarr-scheme     =  "zarr" / "zarr2" / "zarr3"
zarr-path       =  [ pchar *( pchar / "/" ) ]
```

The `zarr2:` and `zarr3:` schemes explicitly indicate the Zarr format version.
For the `zarr:` scheme, the implementation must automatically detect the Zarr
format version.

The `<zarr-path>` specifies the path of a node within the Zarr hierarchy. An
optional leading `/` before the `<zarr-path>` is ignored. More than one leading
slash is invalid.

## Resource kind

The resultant resource kind may be either `array` or `array-group`.

## Examples

- `file:///path/to/node.zarr/|zarr3:`

  Refers to the Zarr v3 array or group specified by the base URL.

- `file:///path/to/node.zarr/|zarr3`

  Equivalent to the above.

- `file:///path/to/node.zarr/|zarr2:`

  Refers to the Zarr v2 array or group specified by the base URL.

- `file:///path/to/node.zarr/|zarr2`

  Equivalent to the above.

- `file:///path/to/node.zarr/|zarr:`

  Refers to the Zarr array or group specified by the base URL, with format
  version auto-detection.

- `file:///path/to/node.zarr/|zarr`

  Equivalent to the above.

- `file:///path/to/node.zarr/|zarr3:path/to/array`

  Refers to the Zarr v3 array or group at the path `path/to/array` within the
  Zarr hierarchy specified by the base URL.

- `file:///path/to/node.zarr/|zarr3:/path/to/array`

  Equivalent to the above; the leading `/` is ignored.

- `file:///path/to/node.zarr/|zarr3:a`

  Refers to the Zarr v3 array or group at the path `a` within the Zarr hierarchy
  specified by the base URL.

## Invalid examples

- `file:///path/to/node.zarr/|zarr3://a`

  Invalid: more than one leading slash before the `<zarr-path>`.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/driver/zarr3/index.html#json-KvStoreUrl/zarr3)

  > [!NOTE]
  >
  > The `zarr:` auto-detection scheme is not implemented.

- [Neuroglancer](https://neuroglancer-docs.web.app/datasource/zarr/index.html)
