# Licensing

Lianban is open source under the [Apache License 2.0](LICENSE). The whole
repository — server, app, desktop shell, build scripts and tests — uses that
single license. There is no separate commercial or source-available layer in
this codebase.

## Contributions

Contributions are under Apache 2.0. No DCO sign-off or Contributor License
Agreement is required. Submit only code you wrote or have the right to
contribute. The cloud seam, the brand and the licensing files are covered by
[`CODEOWNERS`](.github/CODEOWNERS), so a maintainer reviews changes there.

## Optional deployment adapters

A deployment may supply its own adapter (for example a hosted workspace sign-in
implementation) outside this repository. The server loads such a layer only
when it is explicitly configured; without one it runs the open-source edition.
An adapter you deploy is your own code and is not covered by this repository's
license.

## Third-party components and trademarks

Bundled third-party software keeps its own licenses; notices, license texts
and source locations are listed under [`third_party/`](third_party/) and in
the per-component license files. The Lianban name and mascot are trademarks;
the Apache License does not grant trademark rights (section 6), so a product
built on Lianban needs its own name unless a partner agreement says otherwise.
