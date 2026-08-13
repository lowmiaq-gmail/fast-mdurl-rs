# Third-Party Notices

This project derives its compatibility contract from `mdurl` version 0.1.2,
copyright its contributors and licensed under the MIT License. Its frozen
source, unmodified tests, repository metadata, and license are retained under
`upstream/`.

The native extension directly uses PyO3 and `regex`. Their locked versions and
all transitive dependency license expressions are recorded in `Cargo.lock` and
the crates.io metadata resolved by Cargo. The direct crates are licensed under
MIT OR Apache-2.0; the release wheel does not bundle a second Python runtime
dependency.
