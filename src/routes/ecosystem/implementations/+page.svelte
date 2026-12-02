<script>
  import { onMount } from 'svelte'
  import { applicationAsset, applicationRoute, logicalApplicationPath } from '../../../config/applicationUrls.js'
  import { implementationCatalog, searchImplementationCatalog, IMPLEMENTATION_CATALOG_MODEL } from '../../../rdf/implementationCatalog.js'
  import { INSTANCE_URLS } from '../../../rdf/loader.js'

  let catalog = $state(null)
  let error = $state('')
  let query = $state('')
  let framework = $state('')
  const displayText = values => values.find(x => x.language === 'en')?.value ?? values[0]?.value ?? ''
  let frameworks = $derived(catalog ? [...new Set(catalog.records.flatMap(record => record.frameworks))].sort() : [])
  let results = $derived(catalog ? searchImplementationCatalog(catalog, { query, framework: framework || undefined, limit: 100 }) : null)
  const safeLink = value => /^https?:\/\//i.test(value)

  onMount(() => {
    let cancelled = false
    async function load() {
      try {
        let data
        if (import.meta.env.DEV) {
          const sources = await Promise.all(INSTANCE_URLS.implementations.map(async url => {
            const response = await fetch(url)
            if (!response.ok) throw new Error('Could not read implementation data')
            return { path: logicalApplicationPath(url).replace(/^\//, ''), text: await response.text() }
          }))
          data = implementationCatalog(sources)
        } else {
          const response = await fetch(applicationAsset('/api/v1/implementations/index.json'), { cache: 'no-store' })
          if (!response.ok) throw new Error('Could not read implementation catalog')
          data = await response.json()
        }
        if (data.model !== IMPLEMENTATION_CATALOG_MODEL || !Array.isArray(data.records)) {
          throw new Error('Unexpected implementation catalog')
        }
        if (!cancelled) catalog = data
      } catch (problem) {
        if (!cancelled) error = String(problem.message ?? problem)
      }
    }
    load()
    return () => { cancelled = true }
  })
</script>

<svelte:head>
  <title>Implementation catalog | SSTIM Workbench</title>
  <meta name="description" content="Browse the documented implementation identities in SSTIM's committed public instance data." />
</svelte:head>

<main>
  <header>
    <p><a href={applicationRoute('/ecosystem/')}>SSTIM ecosystem</a> / Implementations</p>
    <h1>Implementation catalog</h1>
    <p>Browse committed public implementation records. Search identity, description or operating system; filter by a recorded framework.</p>
    <p>Framework membership is not evidence that every technique in the framework is implemented. Inclusion implies neither endorsement nor certification. Positive capability filters require separately reviewed, scoped assertions.</p>
  </header>
  {#if error}
    <p role="alert">Catalog unavailable: {error}</p>
  {:else if !catalog}
    <p role="status">Loading implementation records…</p>
  {:else}
    <label>Search <input type="search" bind:value={query} maxlength="256" placeholder="Product, description or platform" /></label>
    <label>Recorded framework
      <select bind:value={framework}>
        <option value="">All frameworks</option>
        {#each frameworks as iri}<option value={iri}>{iri}</option>{/each}
      </select>
    </label>
    <p>{results.totalMatches} matching implementation records{results.totalMatches > 100 ? ' (first 100 shown)' : ''}.</p>
    {#each results.results as record (record.iri)}
      <article>
        <h2>{displayText(record.labels)}</h2>
        <p>{displayText(record.descriptions)}</p>
        <p><a href={record.iri} rel="external">{record.iri}</a></p>
        {#if record.operatingSystems.length}<p>Operating systems: {record.operatingSystems.map(x => x.value).join(', ')}</p>{/if}
        {#if record.frameworks.length}
          <details><summary>Recorded frameworks</summary>
            {#each record.frameworks as iri}<p><a href={iri} rel="external">{iri}</a></p>{/each}
          </details>
        {/if}
        {#if record.protocols.length}
          <details><summary>Recorded protocols</summary>
            {#each record.protocols as iri}<p><a href={iri} rel="external">{iri}</a></p>{/each}
          </details>
        {/if}
        {#each [...record.websites, ...record.sameAs, ...record.sourceLinks].filter(safeLink) as link}
          <p><a href={link} rel="external">{link}</a></p>
        {/each}
        <p><a href={applicationAsset('/' + record.source)}>Source RDF</a></p>
      </article>
    {/each}
    <p><a href={applicationAsset('/api/v1/implementations/index.json')}>Machine-readable catalog (published build)</a></p>
  {/if}
</main>
