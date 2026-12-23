#!/usr/bin/env node
/**
 * Phase 0 pre-flight probe for Stitch PRD1 & PRD2 projects.
 * Read-only: queries status, project metadata, design systems, screens, nodes, and files
 * with full pagination support, writing raw JSON outputs to .audit/prd-code-diff/raw/phase0/.
 */
import { execFileSync } from 'node:child_process'
import { mkdirSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'

const PROJECTS = [
  { key: 'prd1', id: '14193097608986504913' },
  { key: 'prd2', id: '11167952065278097692' },
]

const OUT_DIR = resolve('.audit/prd-code-diff/raw/phase0')
mkdirSync(OUT_DIR, { recursive: true })

function runStitch(args) {
  const out = execFileSync('stitch', [...args, '--json'], {
    encoding: 'utf8',
    maxBuffer: 64 * 1024 * 1024,
    env: {
      ...process.env,
      HTTP_PROXY: process.env.HTTP_PROXY || 'http://127.0.0.1:7890',
      HTTPS_PROXY: process.env.HTTPS_PROXY || 'http://127.0.0.1:7890',
      NODE_USE_ENV_PROXY: '1',
    },
  })
  return JSON.parse(out)
}

function runStitchSafe(args) {
  try {
    return { ok: true, data: runStitch(args) }
  } catch (err) {
    const stdout = err?.stdout ? String(err.stdout) : ''
    const stderr = err?.stderr ? String(err.stderr) : ''
    let parsed = null
    try { parsed = JSON.parse(stdout) } catch {}
    return { ok: false, error: parsed || stderr || err.message }
  }
}

function fetchPaginated(resource, projectId, listFieldHints) {
  const pages = []
  const items = []
  let pageToken = null
  const seenTokens = new Set()

  do {
    const args = ['find', resource, '--project', projectId, '--pageSize', '200']
    if (pageToken) args.push('--pageToken', pageToken)
    const res = runStitchSafe(args)
    if (!res.ok) return { ok: false, error: res.error, items, pages }
    const data = res.data
    pages.push(data)
    if (Array.isArray(data)) {
      items.push(...data)
      break
    }
    let chunk = null
    for (const key of listFieldHints) {
      if (Array.isArray(data?.[key])) {
        chunk = data[key]
        break
      }
    }
    if (chunk === null) {
      const firstArrKey = Object.keys(data || {}).find((k) => Array.isArray(data[k]))
      chunk = firstArrKey ? data[firstArrKey] : []
    }
    items.push(...chunk)
    const nextToken = data?.nextPageToken || null
    if (!nextToken || seenTokens.has(nextToken) || chunk.length === 0) break
    seenTokens.add(nextToken)
    pageToken = nextToken
  } while (true)

  return { ok: true, items, pageCount: pages.length, rawSampleKeys: pages[0] ? Object.keys(pages[0]) : [] }
}

const status = runStitchSafe(['status'])
writeFileSync(resolve(OUT_DIR, 'status.json'), JSON.stringify(status, null, 2))
console.log('STATUS:', JSON.stringify(status))

const summary = { checkedAt: new Date().toISOString(), statusOk: status.ok, projects: {} }

for (const proj of PROJECTS) {
  const projectRes = runStitchSafe(['get', 'project', proj.id])
  const dsRes = runStitchSafe(['find', 'design-systems', '--project', proj.id])
  const screensRes = fetchPaginated('screens', proj.id, ['screens'])
  const nodesRes = fetchPaginated('nodes', proj.id, ['nodes'])
  const filesRes = fetchPaginated('files', proj.id, ['files'])

  writeFileSync(resolve(OUT_DIR, `${proj.key}-project.json`), JSON.stringify(projectRes, null, 2))
  writeFileSync(resolve(OUT_DIR, `${proj.key}-design-systems.json`), JSON.stringify(dsRes, null, 2))
  writeFileSync(resolve(OUT_DIR, `${proj.key}-screens.json`), JSON.stringify(screensRes, null, 2))
  writeFileSync(resolve(OUT_DIR, `${proj.key}-nodes.json`), JSON.stringify(nodesRes, null, 2))
  writeFileSync(resolve(OUT_DIR, `${proj.key}-files.json`), JSON.stringify(filesRes, null, 2))

  summary.projects[proj.key] = {
    id: proj.id,
    projectOk: projectRes.ok,
    projectTitle: projectRes.data?.title || projectRes.data?.name || null,
    projectError: projectRes.ok ? null : projectRes.error,
    designSystemsCount: dsRes.ok ? (dsRes.data?.designSystems?.length ?? (Array.isArray(dsRes.data) ? dsRes.data.length : 0)) : null,
    designSystemsOk: dsRes.ok,
    screensOk: screensRes.ok,
    screensCount: screensRes.items.length,
    screensPages: screensRes.pageCount,
    screensError: screensRes.ok ? null : screensRes.error,
    nodesOk: nodesRes.ok,
    nodesCount: nodesRes.items.length,
    nodesPages: nodesRes.pageCount,
    nodesError: nodesRes.ok ? null : nodesRes.error,
    filesOk: filesRes.ok,
    filesCount: filesRes.items.length,
    filesPages: filesRes.pageCount,
    filesError: filesRes.ok ? null : filesRes.error,
  }
}

writeFileSync(resolve(OUT_DIR, 'phase0-summary.json'), JSON.stringify(summary, null, 2))
console.log('PHASE0_SUMMARY:', JSON.stringify(summary, null, 2))
