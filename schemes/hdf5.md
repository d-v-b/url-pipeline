# `hdf5:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for
[HDF5](https://en.wikipedia.org/wiki/Hierarchical_Data_Format) files.

## Base resource kind

The base resource must refer to a `file`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url =/ hdf5-url
hdf5-url        =  "hdf5" [ ":" [ "/" ] hdf5-path ]
hdf5-path       =  [ pchar *( pchar / "/" ) ]
```

If the `hdf5-path` starts with a `/`, it is ignored.

## Resource kind

The resultant resource kind may be either `array` or `array-group`.

## Examples

- `s3://bucket/path/to/file.h5|hdf5:/path/to/dataset`

  Refers to the dataset or group `path/to/dataset` within the HDF5 file at
  `s3://bucket/path/to/file.h5`.

- `s3://bucket/path/to/file.h5|hdf5:a`

  Refers to the dataset or group `a` within the HDF5 file at
  `s3://bucket/path/to/file.h5`.

- `file:///path/to/file.h5|hdf5:`

  Refers to the root group of the HDF5 file.

- `file:///path/to/file.h5|hdf5`

  Equivalent to the above.

## Invalid examples

- `file:///path/to/file.h5|hdf5://a`

  Invalid: more than one leading slash before the `<hdf5-path>`.

## Implementations

(None)
