# `ocdbt:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for
[OCDBT databases](https://google.github.io/tensorstore/kvstore/ocdbt/index.html).

## Base resource kind

The base resource must refer to a `directory`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url      =/ ocdbt-url
ocdbt-url            =  "ocdbt" [ ":" ocdbt-suffix ]
ocdbt-suffix         =  "//" ocdbt-version [ "/" ocdbt-path ]
                     /  [ "/" ] ocdbt-path
ocdbt-path           =  [ pchar *( pchar / "/" ) ]
ocdbt-version        =  ocdbt-version-number / ocdbt-commit-time
ocdbt-version-number =  %s"v" 1*DIGIT
ocdbt-commit-time    =  4DIGIT "-" 2DIGIT "-" 2DIGIT %s"T"
                        2DIGIT ":" 2DIGIT ":" 2DIGIT [ "." 1*9DIGIT ] %s"Z"
```

## Resource kind

The resultant [data resource kind](../README.md#data-resource-kinds) may be
either `file` or `directory`.

## Examples

- `file:///path/to/repo.ocdbt/|ocdbt:`

  Root directory of the latest generation.

- `file:///path/to/repo.ocdbt/|ocdbt`

  Equivalent to the above.

- `file:///path/to/repo.ocdbt/|ocdbt:path/within/repo/`

  Sub-directory of the latest generation corresponding to the key prefix
  `path/within/repo/`.

- `file:///path/to/repo.ocdbt/|ocdbt:path/within/repo`

  File or directory of the latest generation corresponding to the key prefix
  `path/within/repo`.

- `file:///path/to/repo.ocdbt/|ocdbt:a`

  File or directory of the latest generation corresponding to the key prefix
  `a`.

- `file:///path/to/repo.ocdbt/|ocdbt:/path/within/repo`

  Equivalent to `file:///path/to/repo.ocdbt/|ocdbt:path/within/repo`; the
  leading `/` is ignored.

- `file:///path/to/repo.ocdbt/|ocdbt://v123/`

  Root directory of generation `123`.

- `file:///path/to/repo.ocdbt/|ocdbt://v1`

  Root directory of generation `1`.

- `file:///path/to/repo.ocdbt/|ocdbt://v123/path/within/repo`

  File or directory of generation `123` corresponding to the key prefix
  `path/within/repo`.

- `file:///path/to/repo.ocdbt/|ocdbt://2025-01-01T01:23:45.678Z/path/within/database`

  File or directory of the earliest commit with
  `commit_time >= 2025-01-01T01:23:45.678Z` at key prefix
  `path/within/database`.

- `file:///path/to/repo.ocdbt/|ocdbt://2025-01-01T01:23:45Z`

  Root directory of the earliest commit with
  `commit_time >= 2025-01-01T01:23:45Z`.

- `file:///path/to/repo.ocdbt/|ocdbt://2025-01-01T01:23:45.1Z`

  Root directory of the earliest commit with
  `commit_time >= 2025-01-01T01:23:45.1Z`.

- `file:///path/to/repo.ocdbt/|ocdbt://2025-01-01T01:23:45.123456789Z`

  Root directory of the earliest commit with
  `commit_time >= 2025-01-01T01:23:45.123456789Z`.

## Invalid examples

- `file:///path/to/repo.ocdbt/|ocdbt://main/`

  Invalid: `main` is neither a version number (`v` followed by digits) nor a
  commit timestamp.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/kvstore/ocdbt/index.html#json-KvStoreUrl/ocdbt)

  Uses earlier syntax proposal `@version` rather than `//version`.

- [Neuroglancer](https://neuroglancer-docs.web.app/datasource/ocdbt/index.html)

  Uses earlier syntax proposal `@version` rather than `//version`.
