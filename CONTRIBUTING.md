# Guidelines for contributions

## Proposing a new URL scheme

To propose a new URL pipeline scheme for inclusion in this specification, open a
pull request containing the following changes:

- Add a new file named `schemes/xxx.md` that defines the scheme, making sure to
  follow the format of existing scheme specifications. Any ABNF rules defined as
  part of the syntactic specification must include the scheme in their name to
  avoid ambiguity with ABNF rules defined for other schemes.

- Add a link to the list of root or adapter schemes in <./README.md>.

Root schemes should be designed and named carefully in consideration of
compatibility with
[IANA-registered URI schemes](https://www.iana.org/assignments/uri-schemes/uri-schemes.xhtml)
and with existing practice.

## Extending or clarifying an existing URL scheme

To propose an extension or clarification to an existing URL scheme, open a pull
request containing the following changes:

- The changes to the scheme specification;
- For changes that extend the allowed syntax for the scheme, the scheme version
  number must also be incremented. The version number must not be incremented
  for purely editorial changes.

> [!IMPORTANT]
>
> All changes to an existing scheme must be backwards compatible: the meaning of
> existing, valid URL pipelines using the scheme must not change. To introduce
> backwards-incompatible changes, a new scheme must be defined.

## Scope

URL pipeline schemes are intended to specify how to locate resources in order to
facilitate linking and sharing data resources between users and across different
software tools.

URL pipeline schemes are _not_ intended to support all possible parameters and
options. It is expected that implementations will rely on an alternative
mechanism for specifying data resources in order to support advanced use cases
that cannot be accommodated by URL pipeline syntax. For example,
[TensorStore](https://github.com/google/tensorstore) translates URL pipelines
into its native Spec representation; in cases where a URL pipeline does not
suffice, the Spec can be specified in JSON format directly.

## Out of scope

Certain functionality is explicitly out-of-scope for this specification.

- Information that is not necessary to locate or access a resource and is likely
  to be implementation-specific:

  - Caching options
  - Logging options
  - Concurrency options

Out-of-scope functionality may instead be specified using a
[nonstandard-specific URL scheme](README.md#nonstandard-schemes).

## Linting

For any changes, ensure that the pre-commit checks pass:

```shell
uv run pre-commit run --all-files
```
