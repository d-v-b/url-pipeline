# `file:` root URL scheme

- Version: 1

This is a root URL scheme that is equivalent to the standard `file` URL scheme
as specified by [RFC8089](https://datatracker.ietf.org/doc/html/rfc8089).

## Syntax

```abnf
root-sub-url       =/ file-url
file-url           =  "file:" file-hier-part
file-hier-part     =  ( "//" [ file-auth ] file-path-absolute )
                   /  file-path-absolute
file-auth          =  "localhost"
                   /  host
file-path-absolute =  "/" [ pchar *( pchar / "/" ) ]
```

> [!NOTE]
> Implementations MUST NOT support the non-standard variation `file:///C|/Path`
> for `file:///C:/Path` that is described in
> [RFC8089](https://datatracker.ietf.org/doc/html/rfc8089), since that syntax
> conflicts with the use of `|` to separate sub-URLs.

> [!IMPORTANT]
> Only absolute paths are supported. Implementations MUST NOT support the
> non-standard relative path syntax `file:relative/path`. A future version of
> this specification is expected to add support for relative URLs, which will
> allow specifying paths relative to the current working directory.

## Resource kind

If the path ends with `/`, the resultant
[resource kind](../README.md#data-resource-kinds) is known syntactically to be a
`directory`.

Otherwise, the resultant resource kind may be either `file` or `directory`.

## Examples

- `file:/`

  Refers to the root directory `/`.

- `file:/a`

  Refers to the directory `/a`.

- `file:/path/to/file.txt`

  Refers to the absolute path `/path/to/file.txt`.

- `file://localhost/path/to/file.txt`

  Equivalent to `file:/path/to/file.txt`.

- `file://LOCALHOST/path/to/file.txt`

  Equivalent to `file:/path/to/file.txt` (authority is case-insensitive).

- `file:///path/to/file.txt`

  Equivalent to `file:/path/to/file.txt`.

- `file://somehost/sharename/path/to/file.txt`

  On Windows, equivalent to the path `path\to\file.txt` on the network share
  `\\somehost\sharename`.

  On other systems where such network shares not supported, the authority must
  be unspecified or equal to the empty string or `localhost`.

## Invalid examples

- `file://`

  Invalid: a path is required.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/kvstore/file/index.html#json-KvStoreUrl/file)
