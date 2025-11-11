# `file:` root URL scheme

- Version: 1

This is a root URL scheme that is equivalent to the standard `file` URL scheme
as specified by [RFC8089](https://datatracker.ietf.org/doc/html/rfc8089).

## Syntax

```abnf
root-sub-url       =/ file-url
file-url           =  "file:" file-suffix
file-suffix        =  [ "//" ] absolute-file-path
                   /  relative-file-path
absolute-file-path =  "/" relative-file-path
relative-file-path =  [ pchar *( pchar / "/" ) ]
```

[RFC8089](https://datatracker.ietf.org/doc/html/rfc8089) only permits absolute
file paths, but this specification permits relative paths, which are interpreted
relative to some _current working directory_, as an extension.

> [!NOTE]
> Implementations MUST NOT support `file://relative/path` since that is
> ambiguous with the `file://hostname/path` syntax defined by
> [RFC8089](https://datatracker.ietf.org/doc/html/rfc8089).

## Resource kind

If the path is empty or ends with `/`, the resultant
[resource kind](../README.md#data-resource-kinds) is known syntactically to be a
`directory`.

Otherwise, the resultant resource kind may be either `file` or `directory`.

## Examples

- `file:/path/to/file.txt`

  Refers to the absolute path `/path/to/file.txt`.

- `file:///path/to/file.txt`

  Equivalent to `file:/path/to/file.txt`.

- `file:relative/path/to/file.txt`

  Refers to the path `relative/path/to/file.txt` relative to the current working
  directory.

- `file:`

  Refers to the current working directory.

- `file:a`

  Refers to the path `a` relative to the current working directory.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/kvstore/file/index.html#json-KvStoreUrl/file)

## Rationale

While non-standard, the relative path syntax is convenient for use in scripts
and command-line tools where the current working directory is relevant, and this
non-standard syntax is supported by many existing tools and libraries including:

- `java.net.URL`, and many libraries and tools built on top of it
- sqlite
- ffmpeg
- npm dependencies specified in `package.json`
- fsspec
