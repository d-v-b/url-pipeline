# `icechunk:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for [Icechunk](https://icechunk.io/).

## Base resource kind

The base resource must refer to a `directory`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url =/ icechunk-url
icechunk-url    =  "icechunk" [ ":" icechunk-suffix ]
icechunk-suffix =  "//" icechunk-ref [ "/" icechunk-path ]
                /  [ "/" ] icechunk-path
icechunk-path   =  [ pchar *( pchar / "/" ) ]
icechunk-ref    =  %s"branch." branch-name
                /  %s"tag." tag-name
                /  snapshot-id
snapshot-id     =  20( b32char )
branch-name     =  1*pchar ; must not include "/" even if percent-encoded
tag-name        =  1*pchar ; must not include "/" even if percent-encoded
b32char         =  DIGIT ; base32 crockford
                /  %s"A" / %s"B" / %s"C" / %s"D" / %s"E" / %s"F" / %s"G" / %s"H"
                /  %s"J" / %s"K" / %s"M" / %s"N" / %s"P" / %s"Q" / %s"R" / %s"S"
                /  %s"T" / %s"V" / %s"W" / %s"X" / %s"Y" / %s"Z"
```

> [!NOTE]
>
> References to a branch always refer to the latest commit. Prior commits on a
> branch may be specified explicitly using the `//SNAPSHOT` syntax.

## Examples

- `file:///path/to/repo.zarr.icechunk/|icechunk:`

  Equivalent to `file:///path/to/repo.zarr.icechunk/|icechunk://branch.main/`,
  refers to the root of the main (default) branch.

- `file:///path/to/repo.zarr.icechunk/|icechunk`

  Equivalent to the above.

- `file:///path/to/repo.zarr.icechunk/|icechunk://branch.main/`

  Refers to the root of the main branch.

- `file:///path/to/repo.zarr.icechunk/|icechunk:path/to/node/`

  Equivalent to
  `file:///path/to/repo.zarr.icechunk/|icechunk://branch.main/path/to/node/`.

- `file:///path/to/repo.zarr.icechunk/|icechunk:a`

  Equivalent to `file:///path/to/repo.zarr.icechunk/|icechunk://branch.main/a`.

- `file:///path/to/repo.zarr.icechunk/|icechunk:/path/to/node/`

  Equivalent to
  `file:///path/to/repo.zarr.icechunk/|icechunk://branch.main/path/to/node/`,
  the leading `/` is ignored.

- `file:///path/to/repo.zarr.icechunk/|icechunk:path/to/node/zarr.json`

  Refers to the `zarr.json` metadata file of the `path/to/node/` node.

- `file:///path/to/repo.zarr.icechunk/|icechunk:path/to/node/c/0/0/1`

  Refers to the chunk file at chunk coordinate `(0, 0, 1)`, assuming this is a
  valid chunk key according to the `icechunk:path/to/node/zarr.json` metadata
  file.

- `file:///path/to/repo.zarr.icechunk/|icechunk://branch.mybranch/path/to/node/`

  Refers to the node `path/to/node/` within the latest commit on `mybranch`.

- `file:///path/to/repo.zarr.icechunk/|icechunk://branch.a`

  Refers to the root of the `a` branch.

- `file:///path/to/repo.zarr.icechunk/|icechunk://tag.mytag/path/to/node/`

  Refers to the node `path/to/node/` within the `mytag` tag.

- `file:///path/to/repo.zarr.icechunk/|icechunk://tag.a`

  Refers to the root of the `a` tag.

- `file:///path/to/repo.zarr.icechunk/|icechunk://FWWFQGAW742XMX0F5MF0/path/to/node/`

  Refers to the node `path/to/node/` within the `FWWFQGAW742XMX0F5MF0` snapshot.

- `file:///path/to/repo.zarr.icechunk/|icechunk://ABCDEFGHJKMNPQRSTVWX/path/to/node/`

  Refers to the node `path/to/node/` within the `ABCDEFGHJKMNPQRSTVWX` snapshot.

- `file:///path/to/repo.zarr.icechunk/|icechunk:`

  Refers to the root of the Icechunk repository at the local filesystem path
  `/path/to/repo.zarr.icechunk/`.

- `file:///path/to/repo.zarr.icechunk/|icechunk:|zarr3:path/to/array/`

  Refers to the Zarr v3 node at `path/to/array/` within the Icechunk repository
  at the local filesystem path `/path/to/repo.zarr.icechunk/`.

- `file:///path/to/repo.zarr.icechunk/|icechunk://branch.other/|zarr3:path/to/array/`

  Refers to the Zarr v3 node at `path/to/array/` within the `other` branch of
  the Icechunk repository at the local filesystem path
  `/path/to/repo.zarr.icechunk/`.

- `file:///path/to/repo.zarr.icechunk/|icechunk://tag.v5/|zarr3:path/to/array/`

  Refers to the Zarr v3 node at `path/to/array/` within the `v5` tag of the
  Icechunk repository at the local filesystem path
  `/path/to/repo.zarr.icechunk/`.

- `file:///path/to/repo.zarr.icechunk/|icechunk://4N0217AZA4VNPYD0HR0G/|zarr3:path/to/array/`

  Refers to the Zarr v3 node at `path/to/array/` within the
  `4N0217AZA4VNPYD0HR0G` snapshot of the Icechunk repository at the local
  filesystem path `/path/to/repo.zarr.icechunk/`.

## Invalid examples

- `file:///path/to/repo.zarr.icechunk/|icechunk://main/`

  Invalid: the ref must be `branch.<name>`, `tag.<name>`, or a snapshot id.

## Resource kind

If the path is empty or ends with `/`, the resultant resource kind is known
syntactically to be a `directory`.

Otherwise, the resultant resource kind may be either `file` or `directory`.

## Implementations

- [Neuroglancer](https://neuroglancer-docs.web.app/datasource/icechunk/index.html)

  Uses earlier syntax proposal `@ref` rather than `//ref`.
