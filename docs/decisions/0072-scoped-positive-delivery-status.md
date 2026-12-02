# ADR 0072 — Scoped positive delivery status for implementation capability discovery

**Status:** Proposed · 2026-12-02 · product-motivated proposal; independent advisory review required.

## Context

ADR 0061 replaced implementation-specific negative delivery statuses with neutral scoped knowledge-status assertions. ADR 0062 permits reviewed products to enter the committed implementation catalog. Framework membership alone does not establish that an implementation uses each technique of that framework. A positive counterpart to `notCurrentlyUsed` would permit capability discovery without treating absence of negative data as a positive assertion.

## Proposed decision

Add a vendor-neutral value, tentatively `sstim-ex:currentlyUsed`, to the existing KnowledgeStatus scheme. Its meaning is that the scoped implementation currently uses the identified subject (as of the assertion date), the plain counterpart of `notCurrentlyUsed`. The status itself says nothing about who reported it, how it was verified, effectiveness, safety, certification, or universal availability.

Use the existing KnowledgeStatusAssertion and KnowledgeStatusActivity pattern (ADR 0027): one identified subject, one controlled status, one as-of date, one named implementation scope, and qualified provenance. Keep the date, agent, source, method and reporting/review roles separate from the status. Distinguish the following proposed controlled roles in qualified PROV associations:

- Vendor self-report: an accountable product representative reports what the implementation uses, with a product-specific primary source.
- Curator review: a curator checks identity, source and semantic mapping. Review does not imply independent measurement.
- Independent measurement: an unaffiliated party documents observed delivery under a stated method, configuration and conditions.

These roles are proposed concepts, not existing vocabulary. They can coexist as distinct activities or associations when their evidence warrants it. An independent measurement must not be inferred from a curator review. Record any relevant product version, platform or configuration scope; do not infer availability under every configuration. Do not copy a framework description as proof of product behavior. Unknown remains unknown. Preserve dated assertions and their provenance when later assertions supersede them.

### Shape and test changes required if accepted

The protected development files `static/ontology/sstim-exposure.ttl` and `static/ontology/sstim-shapes.ttl` would need explicit maintainer authorization before any implementation. Define the status and controlled provenance roles in their appropriate owning module after checking the term index and existing role scheme. Update `sstim-sh:DeliveryStatusScopeShape` (which currently enumerates three negative delivery statuses), to include the new positive status and require exactly one IRI scope typed as SensoryStimulationImplementation for delivery assertions. Review compatibility of existing negative records before strengthening the scope rule; migrate only under explicit authorization. Review `sstim-sh:KnowledgeStatusAssertionShape` and the existing qualified activity/provenance constraints to enforce the proposed controlled role requirements for positive claims.

Test the actual new shape coverage with synthetic passing examples and failing mutations: absent or multiple scope, untyped or unresolved scope, missing subject, unresolved subject, undefined status, missing activity, agent, source or required controlled role. Verify that a vendor statement does not become an independently measured assertion by adding an unrelated curator review. Do not publish or change a frozen release.

Discovery must expose the scope, as-of date, provenance and review status and must not infer positive capabilities from framework membership, missing negatives, or a successful structural validation. Discovery infrastructure and adoption tooling are separate changes.

## Alternatives

A direct implementation-to-technique property loses provenance and scope. A second vendor-specific profile duplicates existing terms. Inferring capabilities from the framework gives false positives.

## Consequences

This is a proposal only. The maintainer of SSTIM is also founder of BioSynCare, a commercial product that motivated this proposal. Record an unaffiliated advisory review and the maintainer's response publicly before implementing it, under the coalition safeguards. Apply the same model and review rules to every implementation. General-purpose products that realize no stimulation framework or protocol require a separate modeling decision. Bibliographic records retain their existing class.

See [ADR 0061](0061-universal-namespaces-carry-no-framework-structure.md), [ADR 0062](0062-sensory-stimulation-ecosystem-contributor.md), [ADR 0027](0027-evidence-claim-family-and-public-claim-gate.md), and [coalition safeguards](../ecosystem/PATCH_STUDIO_CONFORMANCE_AND_NEUTRALITY.md#8-coalition-safeguards).
