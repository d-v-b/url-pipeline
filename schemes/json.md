# `json:` adapter URL scheme

- Version: 1

This is an adapter URL scheme for specifying a
[JSON](https://en.wikipedia.org/wiki/JSON) document.

## Base resource kind

The base resource must refer to a `file`
[data resource kind](../README.md#data-resource-kinds).

## Syntax

```abnf
adapter-sub-url =/ json-url
json-url        =  "json" [ ":" json-pointer ]
json-pointer    =  *( "/" *pchar )
```

The `json-pointer`, when percent-decoded, must conform to the JSON Pointer
syntax defined by [RFC 6901](https://datatracker.ietf.org/doc/html/rfc6901).

## Resource kind

The resultant [data resource kind](../README.md#data-resource-kinds) is an
`array`, specifically a rank-0 array with data type `json`.

## Examples

- `file:/path/to/data.json|json:`

  Refers to the entire JSON document at `/path/to/data.json` on the local
  filesystem.

- `file:/path/to/data.json|json`

  Equivalent to the above.

- `file:/path/to/data.json|json:/path/to/node`

  Refers to the `"node"` member of the `"to"` member of the `"path"` member of
  the JSON document at `/path/to/data.json` on the local filesystem.

- `file:/path/to/data.json|json:/abc~0def`

  Refers to the `"abc~def"` member of the JSON document at `/path/to/data.json`
  on the local filesystem.

  > [!NOTE]
  >
  > JSON pointer escapes the special characters `~` and `/` using a special
  > escape syntax.

- `file:/path/to/data.json|json:/abc~1def`

  Refers to the `"abc/def"` member of the JSON document at `/path/to/data.json`
  on the local filesystem.

- `file:/path/to/data.json|json:/`

  Refers to the member named `""` of the root object of the JSON document at
  `/path/to/data.json` on the local filesystem.

## Invalid examples

- `file:/path/to/data.json|json:x`

  Invalid: a non-empty JSON Pointer must start with `/`.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/driver/json/index.html#json-TensorStoreUrl/json)
