# `http:` and `https:` root URL schemes

- Version: 1

This is a root URL scheme that corresponds to the standard `http` URL scheme as
specified by
[RFC 3986](https://datatracker.ietf.org/doc/html/rfc3986#section-3.1).

## Syntax

```abnf
root-sub-url   =/ http-url
http-url       =  "http" [ "s" ] ":" http-authority [ "/" http-path ] [ "?" query ]
http-authority =  "//" 1*( pchar )
http-path      =  *( pchar / "/" )
```

## Resource kind

The resultant resource kind may be either `file` or `directory`.

## Examples

- `https://example.com/path/to/resource%20name`
- `https://example.com/path/to/resource?query=value`
- `https://example.com/path/to/?query=value`
- `https://server.example.com:1234/path/to/array`

- `http://a`

  Refers to the root of `a`.

- `http://example.com`

  Refers to the root of `example.com`.

- `http://example.com/`

  Refers to the root of `example.com`.

## Directory listing

Implementations may choose to heuristically support list operations by detecting
server support for:

- HTML directory listings;
- S3-compatible listing; and/or
- WebDAV directory listing.

## Implementations

- [TensorStore](https://google.github.io/tensorstore/kvstore/http/index.html#json-KvStoreUrl/http)

  Directory listing is not supported.

- [Neuroglancer](https://neuroglancer-docs.web.app/datasource/http/index.html)

  HTML and S3-compatible directory listing support is detected automatically.
