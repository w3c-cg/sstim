# Implementation identity candidate checks and delivery boundary

**Status:** proposed operational helper, not a new ontology profile. The identity
checker is vendor neutral and separate from the normative Full profile. The
ordinary external artifact client remains `sstim validate` with a pinned
release. This helper implements the narrower, curator-facing identity metadata
admission check needed for reviewed product descriptions.

## Check a candidate, not the existing graph

Supply one Turtle file describing exactly one explicitly typed
SensoryStimulationImplementation. For current released SSTIM, a real implemented
framework is required. Supply each necessary context file with its SHA256.
The framework/protocol definition must be present in the frozen semantic
closure or the supplied, verified context. Do not pass the canonical
implementation catalog as context: it would duplicate the subject. Nothing in
the checker grants a vendor permission to mint SSTIM identifiers; a candidate
under an implementation IRI is prepared for the curator's review, not published.

From a checkout with the Nix toolchain:

```sh
nix develop
PYTHONPATH=packages/sstim/src python scripts/sstim-check-implementation.py \
  candidate.ttl --iri https://example.org/products/controller \
  --version 0.21.0 --manifest static/ontology/0.21.0/manifest.json \
  --dependency "$(sha256sum reviewed-framework.ttl | cut -d' ' -f1):reviewed-framework.ttl" \
  --shacl-report validation-report.ttl > validation.json
```

Outside the checkout install the existing `sstim` Python package and run the
script with the explicitly selected release; omit `--manifest` to resolve its
published manifest. Pin the script revision and the package version for a
reproducible report. Dependency hashes record bytes, not whether a dependency
is authoritative: use reviewed, versioned sources and record their origin.
Check date/label/source/website, disallow competing descriptions in the same
language and unknown predicates, reject missing framework and unknown SSTIM
terms, then perform full SHACL including SHACL-SPARQL on the frozen closure
with explicit context. A successful result names the release, module and
candidate hashes, and dependency hashes. Exit 0 = pass, 1 = fail, 2 =
incomplete/error. Never interpret a missing RDF report as conformance; SHACL
only runs after the independent checks pass.

This checker does not verify a website's content, certify a product, evaluate
clinical claims, approve publication, validate positive capability statements,
or record conformance claims on behalf of a third party. The metadata
allowlist is a deliberately bounded delivery acceptance contract, not an
exhaustive list of predicates all SSTIM implementations may use. A generic
tool without a true implemented framework cannot be represented this way yet.

## Customer delivery workflow

1. Confirm the organization, product/version and sources; document the
   integration objective and the limits of the information supplied. Follow
   ADR 0062 (list, record, notify, enrich); archive only reviewed
   implementation data, keep live-only relationships and private approval
   evidence in their existing ledger.
2. Produce a complete candidate record, not an overlay that changes the
   same IRI from another graph. Use SSTIM's canonical implementation
   identity where assigned by the curator and schema.org product metadata
   where appropriate. Preserve organization identity separately.
3. Produce an RDF/JSON-LD pair, pinned validation report and a reproducible
   query with actual results. Independently review provenance and sources.
   Keep general product features outside the sensory capability model when
   they are not stimulation semantics. No invented measurements or negative
   statuses.
4. Positive delivery assertions require the proposed [ADR 0072](../decisions/0072-scoped-positive-delivery-status.md)
   to be reviewed and implemented. Until then, a product dossier may list
   source-backed capability candidates in human-readable form, but not claim
   that they are standardized positive SSTIM assertions.
5. The curator decides acceptance independently of payment. Follow the
   existing publication and release process; verify dereferencing and
   discovery after deployment. A customer retains the reusable private
   package even if publication is deferred or rejected.

For a first-party BioSynCare engagement, disclose the maintainer's commercial
interest and obtain the same reviews as for other products. Use its existing
implementation IRI, not a duplicate identity, and exclude the private
catalog. No first-party candidate is embedded in the validation harness.

## Tests

`make sstim-package` exercises the checker with synthetic candidates against
the exact 0.21.0 frozen manifest, with a successful case and independently
failing type/label/framework/reference/release/dependency/date/source/namespace
checks, including a real SHACL failure in the dependency. The test corpus is
not a product catalog.

## Discovery surface (proposed implementation)

The static build derives `api/v1/implementations/index.json` exclusively from
the committed sources in the existing loader's implementation inventory.
It includes canonical identity, language-tagged descriptions, explicit
framework/protocol references, product URLs and operating-system metadata
when actually asserted, and source-file SHA256 hashes. It is a mutable
instance catalog, not part of the frozen Concept Reference API. It does not
read live agent relationships, private ledgers or synthetic fixtures. A
duplicate implementation identity fails the build.

The Workbench catalog at `/ecosystem/implementations/` uses that same view.
Searching textual descriptions and filtering recorded framework membership
are supported; positive capability filters are deliberately not exposed until
the proposed ADR is approved and implemented. SDKs and MCP consumers can
retrieve this JSON directly, but package releases, hosted MCP tool updates
and public publication are separate steps. No existing product listing is
changed or enriched by the code itself.
