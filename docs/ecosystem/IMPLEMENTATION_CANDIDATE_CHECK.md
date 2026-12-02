# Implementation identity candidates and explicit validation context

**Status:** client-tool guidance. This does not add an ontology profile or alter released shapes. Follow ADR 0062's open, uniform ecosystem contribution path: list, record, notify, review, enrich. Contributors may prepare a proposed implementation record for curator review. Publication is a separate decision under the existing governance.

The released Full profile requires an implementation to identify a framework. To validate the candidate alone, supply the relevant framework/protocol definitions as explicit local context, not the existing implementation catalog. Context cannot contain triples with the candidate's subject or redefine released subjects. Universal term namespaces are derived from the complete release manifest, even when validating a narrower profile. Framework-owned vocabularies outside those namespaces may be supplied explicitly; unresolved fragment references still fail containment. Use sources from a reviewed version or immutable commit. Optional hash pins verify the exact supplied bytes; neither a hash nor successful SHACL establishes that a claimed product or framework exists.

For example, after preparing a synthetic candidate and obtaining the reviewed framework context and its independently recorded digest:

```sh
sstim validate candidate.ttl --profile full --version 0.21.0 \
  --context "$EXPECTED_FRAMEWORK_SHA256:framework.ttl" \
  --implementation-iri https://example.org/products/controller --json
```

The `--context`, `--shapes` and `--implementation-iri` options are new in `sstim` 0.4.0; older releases reject them. Check the installed version and `sstim validate --help` before use. If 0.4.0 is not available from the package index, install from a checkout of the corresponding commit with `pip install ./packages/sstim`.

Here the context hash is an expected value recorded independently of the file being checked, for instance in a source manifest at a pinned commit. The CLI also accepts plain local paths, recording their actual hashes without claiming independent pinning. Supply additional dependency files with repeated `--context` options. Additional local `--shapes` files are tested separately from the released shape graph. Neither may override normative shapes.

The optional bundled identity shape is a bounded metadata check for a single implementation, not a normative SSTIM profile. It targets the nominated node even when its type is absent. Metadata such as sources, website links and dates is checked when present, not required as a higher bar for newcomers. Use the same checks for any implementation. A generic product without a real implemented framework cannot be forced into this released class.

Explicit implementation review permits the exact nominated curator-assigned implementation IRI, never a vocabulary term or permission to mint records. Other SSTIM instance references not supplied in context are listed separately, not represented as verified. Required class references still have to satisfy released and supplemental SHACL. The ordinary external validation namespace rule remains in force when no implementation IRI is nominated.

Report the candidate hash, release and profile, module hashes, context and supplemental-shape hashes and results separately. Use the same file locations (or absolute RDF IRIs), input bytes, frozen manifest and tool version to reproduce the semantic validation result. The JSON report is not necessarily byte-identical across machines. Additional shape conformance only means those supplied constraints were satisfied; the caller must select appropriate shapes. No result validates scientific truth, regulatory claims, source authenticity, publication status, or independent product measurements.

## External software and technique-level interoperability

An external renderer, authoring tool or controller need not realize a
stimulation framework. Its artifact-level interoperability can still be
demonstrated independently of the committed implementation catalog:

- Describe the software identity in its own namespace with established
  metadata terms (for example Schema.org or Dublin Core); cite its version
  and sources. Reuse SSTIM technique IRIs for documented mappings without
  inventing framework membership or positive SSTIM status terms.
- Validate a concrete stimulus description against the frozen profile it
  uses. Select the profile and version explicitly. Additional local shapes
  must target the actual statements being checked; an untargeted shape
  check is not evidence that the software supports a technique.
- Test the consumer with an independently authored description and record
  its exact input, required controls, software version, output measurements
  and unsupported or rejected cases. A shared semantic description does
  not entail sample-identical output or physical delivery.
- Keep the product identity, documentary mapping, observed digital
  rendering, physical delivery and efficacy claims distinct. Do not infer
  any of the latter from successful artifact conformance.

For example, the same method applies to a general audio generator, a
haptic renderer or a laboratory stimulus-authoring library. Use ADR 0062's
directory path for sourced domain relevance; a canonical identity or
positive capability publication requires its own applicable review.
ADR 0072 remains a proposal and reserves the representation of software
without a realized framework or protocol for a separate decision. This
guidance does not settle that decision, add terms or broaden the released
implementation shape.

## Tests

`make sstim-package` runs the package tests with synthetic candidates against the frozen release. These include missing type, label and framework, unresolved and invented vocabulary references, overlapping context, wrong hash/release, extra shape independence, and the explicit namespace boundary. A synthetic implementation also exercises exact copies of the public BSC framework and its vocabulary from the pinned v0.21.0 Git commit, held as test dependencies outside the ontology inventory. The regression checks independently recorded digests, rejects omitted vocabulary, and accepts complete context. No Git history or network is required to run the test from a repository snapshot. No real product is embedded as a test fixture.
