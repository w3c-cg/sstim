import { readFileSync, mkdtempSync, rmSync } from 'node:fs'
import { tmpdir } from 'node:os'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { createHash } from 'node:crypto'
import { expect, test } from 'vitest'
import { Parser } from 'n3'
import { RDF, SSTIM, SCHEMA } from '../src/rdf/namespaces.js'
import { buildImplementationCatalog, committedImplementationPaths, generateImplementationCatalog, CATALOG_PATH } from './gen-implementation-catalog.mjs'

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const PREFIX = `@prefix sstim: <https://w3id.org/sstim#> .
@prefix rdfs: <http://www.w3.org/2000/01/rdf-schema#> .
@prefix dct: <http://purl.org/dc/terms/> .
@prefix schema: <https://schema.org/> .
@prefix demo: <https://example.org/> .
`
test('projects all and only committed typed identities; retains multiple labels, parent and missing metadata', () => {
  const body = PREFIX + `
demo:a a sstim:SensoryStimulationImplementation ; rdfs:label "One"@en, "Um"@pt ;
  schema:url <https://example.org/one> ; sstim:implementsFramework demo:f .
demo:b a sstim:SensoryStimulationImplementation ; dct:isPartOf demo:a .
demo:untyped schema:url <https://example.org/not-an-implementation> .
`
  const result = buildImplementationCatalog([{ path: 'fixture.ttl', body }])
  expect(result.count).toBe(2)
  expect(result.records.map(x => x.iri)).toEqual(['https://example.org/a','https://example.org/b'])
  expect(result.records[0].labels.map(x => x.language)).toEqual(['en','pt'])
  expect(result.records[0].websites).toEqual(['https://example.org/one'])
  expect(result.records[1].componentOf).toEqual(['https://example.org/a'])
  expect(result.records[1].websites).toEqual([])
  expect(result.records[0]).not.toHaveProperty('capabilities')
  expect(result.sourceFiles[0].sha256).toBe(createHash('sha256').update(body).digest('hex'))
  const reordered = PREFIX + body.slice(PREFIX.length).split(' .\n').filter(x=>x.trim()).reverse().map(x=>x+' .\n').join('')
  expect(buildImplementationCatalog([{path:'fixture.ttl',body:reordered}]).records).toEqual(result.records)
})

test('malformed field fails closed and source duplication is rejected', () => {
  expect(() => buildImplementationCatalog([{ path:'bad', body: PREFIX + 'demo:a a sstim:SensoryStimulationImplementation ; schema:url "not an IRI" .'}])).toThrow()
  expect(() => buildImplementationCatalog([{ path:'same',body:PREFIX },{ path:'same',body:PREFIX }])).toThrow()
})

test('actual build artifact equals its source identities and asserted websites, not a hard-coded product list', () => {
  const temp=mkdtempSync(join(tmpdir(),'sstim-identities-'))
  try {
    const result = generateImplementationCatalog({root:ROOT,dist:temp})
    const first = readFileSync(join(temp,CATALOG_PATH),'utf8')
    generateImplementationCatalog({root:ROOT,dist:temp})
    expect(readFileSync(join(temp,CATALOG_PATH),'utf8')).toBe(first)
    const quads = committedImplementationPaths().flatMap(path => new Parser().parse(readFileSync(join(ROOT,'static',path),'utf8')))
    const identities = [...new Set(quads.filter(q=>q.predicate.equals(RDF('type')) && q.object.equals(SSTIM('SensoryStimulationImplementation')) && q.subject.termType==='NamedNode').map(q=>q.subject.value))].sort()
    expect(result.records.map(x=>x.iri)).toEqual(identities)
    expect(result.count).toBeGreaterThan(0)
    for (const row of result.records) {
      expect(row.websites).toEqual([...new Set(quads.filter(q=>q.subject.value===row.iri && q.predicate.equals(SCHEMA('url'))).map(q=>q.object.value))].sort())
    }
    expect(result.sourceFiles.map(x=>x.path)).toEqual(committedImplementationPaths())
  } finally { rmSync(temp,{recursive:true,force:true}) }
})
