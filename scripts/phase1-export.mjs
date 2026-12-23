#!/usr/bin/env node
/**
 * Phase 1 full offline exporter for Stitch PRD1 (14193097608986504913) & PRD2 (11167952065278097692).
 * Downloads 100% of active screens (HTML + metadata JSON), design system docs,
 * engineering alignment specs, Layer 0-8 canvas text blocks, and shared CSS/Tailwind configs.
 * Supports resume and automatic retries; enforces 100% completeness gate before exit.
 */
import { execFile } from 'node:child_process'
import { existsSync, mkdirSync, readFileSync, statSync, writeFileSync } from 'node:fs'
import { dirname, resolve } from 'node:path'
import { promisify } from 'node:util'

const execFileAsync = promisify(execFile)

const PROJECTS = [
  { key: 'prd1', id: '14193097608986504913' },
  { key: 'prd2', id: '11167952065278097692' },
]

const CONCURRENCY = 4
const MAX_RETRIES = 4
const STITCH_ENV = {
  ...process.env,
  HTTP_PROXY: process.env.HTTP_PROXY || 'http://127.0.0.1:7890',
  HTTPS_PROXY: process.env.HTTPS_PROXY || 'http://127.0.0.1:7890',
  NODE_USE_ENV_PROXY: '1',
}

async function execStitch(args, maxBuffer = 32 * 1024 * 1024) {
  let lastErr = null
  for (let attempt = 1; attempt <= MAX_RETRIES; attempt += 1) {
    try {
      const { stdout } = await execFileAsync('stitch', args, {
        encoding: 'utf8',
        maxBuffer,
        timeout: 90_000,
        env: STITCH_ENV,
      })
      return stdout
    } catch (err) {
      lastErr = err
      if (attempt < MAX_RETRIES) {
        await new Promise((r) => setTimeout(r, 700 * 2 ** (attempt - 1)))
      }
    }
  }
  throw lastErr
}

async function runPool(items, concurrency, worker) {
  let idx = 0
  const errors = []
  async function next() {
    while (idx < items.length) {
      const i = idx++
      try {
        await worker(items[i], i)
      } catch (err) {
        errors.push({ item: items[i], error: err?.message || String(err) })
      }
    }
  }
  await Promise.all(Array.from({ length: Math.min(concurrency, items.length) }, () => next()))
  return errors
}

function writeText(filePath, content) {
  mkdirSync(dirname(filePath), { recursive: true })
  writeFileSync(filePath, content, 'utf8')
}

async function exportProject(proj) {
  const baseDir = resolve('.audit/prd-code-diff/raw', proj.key)
  const screensDir = resolve(baseDir, 'screens')
  const filesDir = resolve(baseDir, 'files')
  mkdirSync(screensDir, { recursive: true })
  mkdirSync(filesDir, { recursive: true })

  const phase0Dir = resolve('.audit/prd-code-diff/raw/phase0')
  const projectRaw = JSON.parse(readFileSync(resolve(phase0Dir, `${proj.key}-project.json`), 'utf8')).data.data
  const dsRaw = JSON.parse(readFileSync(resolve(phase0Dir, `${proj.key}-design-systems.json`), 'utf8')).data.data
  const screensRaw = JSON.parse(readFileSync(resolve(phase0Dir, `raw-screens-${proj.key}.json`), 'utf8')).data.items
  const nodesRaw = JSON.parse(readFileSync(resolve(phase0Dir, `raw-nodes-${proj.key}.json`), 'utf8')).data.items
  const filesRaw = JSON.parse(readFileSync(resolve(phase0Dir, `raw-files-${proj.key}.json`), 'utf8')).data.items

  writeText(resolve(baseDir, 'project.json'), JSON.stringify(projectRaw, null, 2))
  writeText(resolve(baseDir, 'design-systems.json'), JSON.stringify(dsRaw, null, 2))
  writeText(resolve(baseDir, 'screens.json'), JSON.stringify(screensRaw, null, 2))
  writeText(resolve(baseDir, 'nodes.json'), JSON.stringify(nodesRaw, null, 2))
  writeText(resolve(baseDir, 'files.json'), JSON.stringify(filesRaw, null, 2))

  // Batch-fetch all non-binary project text/doc/css/js/md/json files (excluding screens/* which come compiled from download screen)
  const textFiles = filesRaw
    .filter((f) => !f.path.startsWith('screens/') && f.mimeType !== 'image/png' && !f.path.endsWith('.png'))
    .map((f) => f.path)

  console.log(`[${proj.key}] Batch-fetching ${textFiles.length} project text/spec/config files...`)
  for (let i = 0; i < textFiles.length; i += 15) {
    const chunk = textFiles.slice(i, i + 15)
    const out = await execStitch(['batch-get', 'file', ...chunk, '--allow-missing', '--project', proj.id, '--json'])
    const parsed = JSON.parse(out)
    const items = parsed?.data?.items || []
    for (const item of items) {
      if (typeof item.content === 'string') {
        writeText(resolve(filesDir, item.path), item.content)
      }
    }
  }

  // Export all active screens (HTML + metadata JSON)
  const nodeById = new Map(nodesRaw.map((n) => [n.id, n]))
  let done = 0
  const errors = await runPool(screensRaw, CONCURRENCY, async (screen) => {
    const sid = screen.id
    const node = nodeById.get(sid) || null
    const meta = {
      id: sid,
      title: screen.title,
      width: Number(screen.width),
      height: Number(screen.height),
      deviceType: screen.deviceType,
      screenType: screen.screenType,
      sourceUri: node?.sourceUri ?? screen.sourceUri ?? null,
      canvasPosition: node ? { x: node.x, y: node.y, width: node.width, height: node.height } : null,
      htmlCode: screen.htmlCode ?? null,
    }
    writeText(resolve(screensDir, `${sid}.json`), JSON.stringify(meta, null, 2))

    const htmlPath = resolve(screensDir, `${sid}.html`)
    if (!existsSync(htmlPath) || statSync(htmlPath).size < 200) {
      const html = await execStitch(['download', 'screen', sid, '--project', proj.id, '--html'])
      if (!html || html.length < 200 || !html.includes('<')) {
        throw new Error(`Invalid HTML downloaded for ${sid} (len=${html?.length ?? 0})`)
      }
      writeText(htmlPath, html)
    }
    done += 1
    if (done % 25 === 0 || done === screensRaw.length) {
      console.log(`[${proj.key}] Screens exported: ${done}/${screensRaw.length}`)
    }
  })

  if (errors.length > 0) {
    console.error(`[${proj.key}] Retrying ${errors.length} failed screens sequentially...`)
    for (const errItem of [...errors]) {
      const sid = errItem.item.id
      const htmlPath = resolve(screensDir, `${sid}.html`)
      const html = await execStitch(['download', 'screen', sid, '--project', proj.id, '--html'])
      writeText(htmlPath, html)
    }
  }

  // Gate verification
  let htmlOk = 0
  let jsonOk = 0
  const missing = []
  for (const s of screensRaw) {
    const hp = resolve(screensDir, `${s.id}.html`)
    const jp = resolve(screensDir, `${s.id}.json`)
    if (existsSync(hp) && statSync(hp).size >= 200) htmlOk += 1
    else missing.push(`${s.id}.html`)
    if (existsSync(jp) && statSync(jp).size >= 20) jsonOk += 1
    else missing.push(`${s.id}.json`)
  }
  return {
    key: proj.key,
    id: proj.id,
    expectedScreens: screensRaw.length,
    htmlOk,
    jsonOk,
    textFilesFetched: textFiles.length,
    missing,
  }
}

const results = []
for (const proj of PROJECTS) {
  results.push(await exportProject(proj))
}
writeText(resolve('.audit/prd-code-diff/raw/phase1-gate.json'), JSON.stringify(results, null, 2))
console.log('PHASE1_GATE:', JSON.stringify(results, null, 2))
for (const r of results) {
  if (r.missing.length > 0 || r.htmlOk !== r.expectedScreens || r.jsonOk !== r.expectedScreens) {
    process.exitCode = 1
  }
}
