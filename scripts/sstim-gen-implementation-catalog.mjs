#!/usr/bin/env node
// Generated mutable implementation-instance index, not a frozen concept API.
import { createHash } from 'node:crypto'
import { mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { dirname, join, resolve } from 'node:path'
import { fileURLToPath } from 'node:url'
import { INSTANCE_URLS } from '../src/rdf/loader.js'
import { logicalApplicationPath } from '../src/config/applicationUrls.js'
import { implementationCatalog } from '../src/rdf/implementationCatalog.js'

const ROOT = resolve(dirname(fileURLToPath(import.meta.url)), '..')
const target = resolve(ROOT, process.argv[2] || 'dist', 'api/v1/implementations/index.json')
const sources = INSTANCE_URLS.implementations.map(url => {
  const path = logicalApplicationPath(url).replace(/^\/+/, '')
  if (!path.startsWith('ontology/instances/implementations/') || path.includes('..')) {
    throw new Error('Unexpected implementation catalog source: ' + path)
  }
  const body = readFileSync(join(ROOT, 'static', path))
  return { path, text: body.toString('utf8'), sha256: createHash('sha256').update(body).digest('hex') }
})
const catalog = implementationCatalog(sources)
catalog.sources = sources.map(({ path, sha256 }) => ({ path, sha256 }))
mkdirSync(dirname(target), { recursive: true })
writeFileSync(target, JSON.stringify(catalog, null, 2) + '\n')
console.log('Implementation catalog:', catalog.records.length, 'records from', sources.length, 'source(s)')
