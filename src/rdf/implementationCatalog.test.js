import { describe, expect, it } from 'vitest'
import { implementationCatalog, searchImplementationCatalog } from './implementationCatalog.js'

const source = {
  path: 'synthetic.ttl',
  text: '@prefix s: <https://w3id.org/sstim#> .\n' +
    '@prefix r: <http://www.w3.org/2000/01/rdf-schema#> .\n' +
    '@prefix d: <http://purl.org/dc/terms/> .\n' +
    '@prefix schema: <https://schema.org/> .\n' +
    '<https://example.org/a> a s:SensoryStimulationImplementation ; r:label "Fixture A" ; ' +
    'd:description "Synthetic software"@en ; s:implementsFramework <https://example.org/framework> ; ' +
    'schema:operatingSystem "Linux" .\n' +
    '<https://example.org/framework> s:incorporatesTechnique <https://example.org/technique> .\n' +
    '<https://example.org/other> r:label "Not an implementation" .',
}
describe('implementation instance catalog', () => {
  it('indexes only explicit implementation records, without capability inference', () => {
    const catalog = implementationCatalog([source])
    expect(catalog.records).toHaveLength(1)
    expect(catalog.records[0].frameworks).toEqual(['https://example.org/framework'])
    expect(catalog.records[0].operatingSystems[0].value).toBe('Linux')
    expect(catalog.records[0].source).toBe('synthetic.ttl')
    expect(catalog.records[0]).not.toHaveProperty('techniques')
    expect(searchImplementationCatalog(catalog, { query: 'linux' }).totalMatches).toBe(1)
    expect(searchImplementationCatalog(catalog, { query: 'technique' }).totalMatches).toBe(0)
    expect(searchImplementationCatalog(catalog, { framework: 'https://example.org/framework' }).totalMatches).toBe(1)
    expect(searchImplementationCatalog(catalog, { framework: 'https://example.org/unknown' }).totalMatches).toBe(0)
  })
  it('fails on duplicate canonical records', () => {
    expect(() => implementationCatalog([source, { ...source, path: 'duplicate.ttl' }])).toThrow('Duplicate implementation')
  })
  it('fails on incomplete identity, malformed data and invalid search input', () => {
    expect(() => implementationCatalog([{ ...source, text: source.text.replace('d:description "Synthetic software"@en ; ', '') }])).toThrow('Incomplete')
    expect(() => implementationCatalog([{ ...source, text: '<invalid' }])).toThrow()
    expect(() => searchImplementationCatalog(implementationCatalog([source]), { limit: 0 })).toThrow()
  })
})
