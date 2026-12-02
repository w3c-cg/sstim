#!/usr/bin/env node
// A derived identity inventory, not the frozen Concept Reference API.
// Read ONLY the public implementation sources selected by Workbench.
import { createHash } from 'node:crypto'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { Parser } from 'n3'
import { logicalApplicationPath } from '../src/config/applicationUrls.js'
import { INSTANCE_URLS } from '../src/rdf/loader.js'
import { RDF, RDFS, DCT, SSTIM, SCHEMA } from '../src/rdf/namespaces.js'

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..')
export const CATALOG_PATH = 'api/instances/v1/implementations.json'
const compare = (a, b) => a < b ? -1 : a > b ? 1 : 0
const hash = body => createHash('sha256').update(body).digest('hex')
const fields = [
  ['types', RDF('type'), 'NamedNode'],
  ['labels', RDFS('label'), 'Literal'],
  ['descriptions', DCT('description'), 'Literal'],
  ['frameworks', SSTIM('implementsFramework'), 'NamedNode'],
  ['protocols', SSTIM('implementsProtocol'), 'NamedNode'],
  ['components', DCT('hasPart'), 'NamedNode'],
  ['componentOf', DCT('isPartOf'), 'NamedNode'],
  ['websites', SCHEMA('url'), 'NamedNode'],
  ['identityLinks', SCHEMA('sameAs'), 'NamedNode'],
  ['operatingSystems', SCHEMA('operatingSystem'), 'Literal'],
  ['creators', DCT('creator'), 'NamedNode'],
  ['contributors', DCT('contributor'), 'NamedNode'],
  ['sources', DCT('source'), 'NamedNode'],
  ['licenses', DCT('license'), 'NamedNode'],
  ['created', DCT('created'), 'Literal'],
  ['modified', DCT('modified'), 'Literal'],
  ['seeAlso', RDFS('seeAlso'), 'NamedNode'],
]

export function committedImplementationPaths() {
  return [...new Set(INSTANCE_URLS.implementations.map(url =>
    logicalApplicationPath(url).replace(/^\/+/, '')))].sort(compare)
}

const termValue = term => term.termType === 'Literal'
  ? { value: term.value, language: term.language, datatype: term.datatype.value }
  : term.value

function values(quads, predicate, kind) {
  const unique = new Map()
  for (const q of quads) {
    if (!q.predicate.equals(predicate)) continue
    // Fail closed on malformed identity fields rather than publish lossy data.
    if (q.object.termType !== kind) throw new Error('Unexpected RDF term kind for ' + predicate.value)
    const value = termValue(q.object)
    unique.set(JSON.stringify(value), value)
  }
  return [...unique.entries()].sort(([a], [b]) => compare(a, b)).map(([, value]) => value)
}

export function buildImplementationCatalog(sources) {
  const bySubject = new Map()
  const inputs = []
  for (const { path, body } of [...sources].sort((a,b) => compare(a.path,b.path))) {
    if (inputs.some(input => input.path === path)) throw new Error('Duplicate source path: ' + path)
    inputs.push({ path, sha256: hash(body) })
    for (const quad of new Parser().parse(body.toString())) {
      if (quad.subject.termType !== 'NamedNode') continue
      const record = bySubject.get(quad.subject.value) ?? { quads: [], paths: new Set() }
      record.quads.push(quad)
      record.paths.add(path)
      bySubject.set(quad.subject.value, record)
    }
  }
  const records = []
  for (const [iri, {quads, paths}] of [...bySubject.entries()].sort(([a],[b]) => compare(a,b))) {
    if (!quads.some(q => q.predicate.equals(RDF('type')) &&
      q.object.equals(SSTIM('SensoryStimulationImplementation')))) continue
    const record = { iri, sourcePaths: [...paths].sort(compare) }
    for (const [key, predicate, kind] of fields) record[key] = values(quads, predicate, kind)
    records.push(record)
  }
  return {
    model: 'sstim-committed-implementation-identities-1',
    status: 'mutable-committed-instance-projection',
    limitations: [
      'Identity metadata only; incomplete inventory.',
      'Framework or protocol links are not proof of positive capability or conformance.',
      'No endorsement, measured delivery, efficacy, safety or completeness is inferred.',
      'No live ecosystem projection, private records, or delivery-local mappings are read.',
      'Not part of the frozen Concept Reference API or a frozen vocabulary release.',
    ],
    sourceFiles: inputs,
    count: records.length,
    records,
  }
}

export function generateImplementationCatalog({ root = ROOT, dist = join(ROOT, 'dist') } = {}) {
  const sources = committedImplementationPaths().map(path => ({
    path, body: readFileSync(join(root, 'static', path)),
  }))
  const catalog = buildImplementationCatalog(sources)
  const target = join(dist, CATALOG_PATH)
  mkdirSync(dirname(target), { recursive: true })
  writeFileSync(target, JSON.stringify(catalog, null, 2) + '\n')
  return catalog
}

if (process.argv[1] && resolve(process.argv[1]) === resolve(fileURLToPath(import.meta.url))) {
  try {
    const catalog = generateImplementationCatalog({ dist: resolve(ROOT, process.argv[2] ?? 'dist') })
    console.log('gen-implementation-catalog: ' + catalog.count + ' committed identities')
  } catch (error) {
    console.error('gen-implementation-catalog: ' + error.message)
    process.exitCode = 1
  }
}
