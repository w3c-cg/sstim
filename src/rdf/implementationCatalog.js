// Read-only view of committed implementation identity records. No synthetic
// fixtures, live/private ecosystem ledger, or inferred product capabilities.
import { Parser, Store } from 'n3'
import { RDF, RDFS, DCT, SCHEMA, SSTIM } from './namespaces.js'

export const IMPLEMENTATION_CATALOG_MODEL = 'sstim-implementation-catalog-v1'
export const IMPLEMENTATION_CATALOG_SCOPE =
  'Committed implementation identity metadata only; framework/protocol links do not establish which individual techniques are available. No endorsement, certification, or capability inference.'
const cmp = (a, b) => a < b ? -1 : a > b ? 1 : 0
const order = (a, b) => cmp(JSON.stringify(a), JSON.stringify(b))

export function implementationCatalog(sources) {
  const records = new Map()
  for (const { path, text } of sources) {
    const store = new Store(new Parser({ format: 'text/turtle' }).parse(text))
    for (const node of store.getSubjects(RDF('type'), SSTIM('SensoryStimulationImplementation'), null)) {
      if (node.termType !== 'NamedNode') throw new Error('Implementation identity must be a named node: ' + path)
      if (records.has(node.value)) throw new Error('Duplicate implementation identity: ' + node.value)
      const iris = predicate => store.getObjects(node, predicate, null)
        .filter(o => o.termType === 'NamedNode').map(o => o.value).sort(cmp)
      const literals = predicate => store.getObjects(node, predicate, null)
        .filter(o => o.termType === 'Literal')
        .map(o => ({ value: o.value, language: o.language, datatype: o.datatype.value })).sort(order)
      const labels = literals(RDFS('label'))
      const descriptions = literals(DCT('description'))
      if (!labels.length || !descriptions.length) throw new Error('Incomplete implementation identity: ' + node.value)
      records.set(node.value, {
        iri: node.value, labels, descriptions, types: iris(RDF('type')),
        frameworks: iris(SSTIM('implementsFramework')),
        protocols: iris(SSTIM('implementsProtocol')),
        websites: iris(SCHEMA('url')), sameAs: iris(SCHEMA('sameAs')),
        operatingSystems: literals(SCHEMA('operatingSystem')),
        sourceLinks: iris(DCT('source')), seeAlso: iris(RDFS('seeAlso')),
        modified: literals(DCT('modified')), source: path,
      })
    }
  }
  return {
    model: IMPLEMENTATION_CATALOG_MODEL, scope: IMPLEMENTATION_CATALOG_SCOPE,
    records: [...records.values()].sort((a, b) => cmp(a.iri, b.iri)),
  }
}

export function searchImplementationCatalog(catalog, { query = '', framework, protocol, limit = 20 } = {}) {
  if (catalog?.model !== IMPLEMENTATION_CATALOG_MODEL || !Array.isArray(catalog.records)) {
    throw new Error('Invalid implementation catalog')
  }
  if (typeof query !== 'string' || query.length > 256 || !Number.isInteger(limit) || limit < 1 || limit > 100) {
    throw new Error('Expected query up to 256 characters and limit 1–100')
  }
  const q = query.trim().toLowerCase()
  const hits = catalog.records.filter(record =>
    (!framework || record.frameworks.includes(framework)) &&
    (!protocol || record.protocols.includes(protocol)) &&
    (!q || [record.iri, ...record.labels.map(x => x.value), ...record.descriptions.map(x => x.value),
      ...record.operatingSystems.map(x => x.value)].some(x => x.toLowerCase().includes(q))))
  return { scope: catalog.scope, totalMatches: hits.length, results: hits.slice(0, limit) }
}
