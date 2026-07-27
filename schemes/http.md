# `http:` and `https:` root URL schemes

- Version: 1

This is a root URL scheme that corresponds to the standard `http` URL scheme as
specified by
[RFC 3986](https://datatracker.ietf.org/doc/html/rfc3986#section-3.1).

## Syntax

```abnf
root-sub-url   =/ http-url
http-url       =  "http" [ "s" ] ":" http-authority [ "/" http-path ] [ "?" query ]
http-authority =  "//" host [ ":" port ]
http-path      =  *( pchar / "/" )
```

## Resource kind

The resultant resource kind may be either `file` or `directory`.

## Examples

- `https://example.com/path/to/resource%20name`
- `https://example.com/path/to/resource?query=value`
- `https://example.com/path/to/?query=value`
- `https://example.com/path/with:colon`
- `https://server.example.com:1234/path/to/array`

- `http://a`

  Refers to the root of `a`.

- `http://example.com`

  Refers to the root of `example.com`.

- `http://local%68ost`

  Refers to the root of `localhost`.

- `http://example.com:`

  Refers to the root of `example.com`.

- `http://192.168.10.1:1234`

  Refers to the root of the host with IPv4 address `192.168.10.1` and port
  number 1234.

- `http://[::1]`

  Refers to the root of the host with IPv6 address `::1`.

- `http://[::ffff:127.0.0.1]`

  Refers to the root of the host with IPv6 address `::ffff:7f00:1`.

- `http://example.com/`

  Refers to the root of `example.com`.

## Invalid examples

- `http://`

  Invalid: the host is required.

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
