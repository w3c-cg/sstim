# ADR 0072 — Scoped positive delivery status for implementation capability discovery

**Status:** Proposed · 2026-12-02 · product-motivated proposal; independent review required.

## Context

ADR 0061 replaced implementation-specific negative delivery statuses with neutral scoped knowledge-status assertions. ADR 0062 permits reviewed products to enter the committed implementation catalog. Searching by what a product actually offers requires an equivalent positive statement: framework membership alone does not establish that an implementation delivers every technique of that framework. A product can document a capability without any independent measurement or evidence of an effect.

## Proposed decision

Add a vendor-neutral positive delivery status to the existing KnowledgeStatus scheme owned by the exposure module, tentatively named `currentlyUsed`. It means the named implementation is reported to use the identified technique or exposure as of the assertion date. It is not a claim of effectiveness, certification, delivery under all configurations, measurement accuracy, or universal availability. A vendor document is an appropriate source for a statement explicitly attributed to that vendor; independent measurement requires its own source and method.

Use the existing KnowledgeStatusAssertion, knowledgeScope, knowledgeAsOfDate and KnowledgeStatusActivity pattern (ADR 0027). The subject is the identified technique or exposure; the scope is exactly one typed implementation; the activity carries the actual source, date, responsible agent and role. Do not copy facts from a framework record as proof about a product. Unknown remains unknown; negative status requires a source. Version/platform scope must be stated when material. Retain the identity and historical review context for superseded assertions; a new observation receives a new dated assertion.

Review the proposal against the currently released shapes and all existing negative statuses; require actual negative tests for unknown status, missing/multiple or untyped scope, missing subject, unresolved technique and missing qualified provenance. Discovery uses only reviewed positive assertions for capability filters, exposes date/source, and never derives positive capabilities from framework membership or absence of negative assertions.

## Alternatives

A direct implementation-to-technique property loses provenance and scope. A second vendor-specific profile duplicates existing terms and is not interoperable. Inferring capabilities from the framework gives false positives.

## Consequences

No protected ontology edits or new canonical status are authorized by this proposal. Before implementation, the maintainer must explicitly name the affected ontology files and record independent advisory review under the coalition-neutrality safeguards. BioSynCare motivates this proposal; its founder maintains SSTIM and has a financial interest. The same contract must be available to any participant, without payment or preferential publication. Separately, general-purpose hardware/software that realizes no framework or protocol needs its own modeling decision; do not fabricate frameworks or treat all ecosystem resources as implementations. Bibliographic records retain their existing class.

See [ADR 0061](0061-universal-namespaces-carry-no-framework-structure.md), [ADR 0062](0062-sensory-stimulation-ecosystem-contributor.md), [ADR 0027](0027-evidence-claim-family-and-public-claim-gate.md), and [coalition safeguards](../ecosystem/PATCH_STUDIO_CONFORMANCE_AND_NEUTRALITY.md#8-coalition-safeguards).
