# `memory:` root URL scheme

- Version: 1

This is a root URL scheme that uses ephemeral, in-memory storage. Data is not
persisted.

## Syntax

```abnf
root-sub-url =/ memory-url
memory-url   =  "memory:" 0*2( "/" ) memory-path
memory-path  =  [ pchar *( pchar / "/" ) ]
```

> [!NOTE]
>
> Following the `memory:` scheme identifier, up to 2 `/` (slash) characters may
> be present before the `<memory-path>`. These characters are not considered
> part of the path.

## Resource kind

If the path is empty or ends with `/`, the resultant resource kind is known
syntactically to be a `directory`.

Otherwise, the resultant resource kind may be either `file` or `directory`.

## Examples

- `memory:`

  Refers to the root of the in-memory store.

- `memory:/`

  Equivalent to `memory:`.

- `memory://`

  Equivalent to `memory:`.

- `memory:path/to/resource`

  Refers to a file or directory at `path/to/resource` within the in-memory
  store.

- `memory:a`

  Refers to a file or directory at `a` within the in-memory store.

- `memory:another@path+with,lots&of(special;characters)*_!-$'`

  Refers to a file or directory at the key
  `another@path+with,lots&of(special;characters)*_!-$'` within the in-memory
  store.

- `memory:/path/to/resource`

  Equivalent to `memory:path/to/resource`.

- `memory://path/to/resource`

  Equivalent to `memory:path/to/resource`.

## Invalid examples

- `memory:///path/to/resource`

  Invalid: at most two `/` characters may follow `memory:`.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/kvstore/memory/index.html#json-KvStoreUrl/memory)

  Must use `memory://` syntax.
