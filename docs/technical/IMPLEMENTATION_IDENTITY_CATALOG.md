# Committed implementation identity catalog (proposed read-only surface)

The build generates `api/instances/v1/implementations.json` from the exact committed public implementation sources used by Workbench. This is a separate, mutable identity inventory, not an extension of the frozen Concept Reference API v1, not a new ontology module or a complete product catalog. The RDF sources and stable identifiers remain authoritative.

The object contains `model`, `status`, `limitations`, `sourceFiles` (mount-relative source path and SHA-256), `count`, and `records`. Every record is a named individual explicitly typed as SensoryStimulationImplementation, with its source paths and arrays of asserted identities, labels, descriptions, framework/protocol and component links, websites, identity links, operating systems, creator/contributor/source/license/date metadata. Literal entries preserve value, language and datatype. Empty arrays mean no such assertion in these sources. The stable IRI is the key; records are sorted by IRI; metadata is deduplicated and sorted deterministically. Clients resolve source paths relative to the application root, not relative to the catalog file. The source checksums identify content, not a signature. The site's build-info.json separately identifies the deployed build.

Read-only consumer example (after the change is merged, built and deployed):
```js
const root = new URL('https://w3c-cg.github.io/sstim/')
const response = await fetch(new URL('api/instances/v1/implementations.json', root))
if (!response.ok) throw new Error('Implementation catalog unavailable')
const data = await response.json()
if (data.model !== 'sstim-committed-implementation-identities-1') throw new Error('Unexpected model')
const matches = data.records.filter(record =>
  record.labels.some(label => label.value.toLowerCase().includes('example')))
```

Framework membership is not technique support. No measured output, evidence of benefit, endorsement, certification, review independence or exhaustive discovery follows from these records. Do not mix in the live ecosystem store, private ledger, synthetic fixtures, customer delivery-local mappings or directory listings. General-purpose enabling hardware is not automatically an implementation. Any future positive capability surface must follow the accepted ontology and review rules (ADR 0072 remains proposed).

SSTIM CLI/SDK/MCP tools do not currently consume this surface; their existing release API stays unchanged. After review and deployment, inspect the live artifact and source hashes before extending clients. There is no search ranking or paid inclusion. Attribution and license follow the underlying public RDF dataset (CC BY 4.0). Run the repository's tests and build, including the generator regression, before publication.
