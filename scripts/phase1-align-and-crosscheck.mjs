#!/usr/bin/env node
/**
 * Phase 1 Post-Export Processor:
 * 1. Verifies 100% export completeness for PRD1 (160) & PRD2 (158).
 * 2. Cross-checks Online PRD2 (11167952065278097692) against Sanbao upstream/main's
 *    archived baseline (assets/stitch-design-system/baseline/2.7 + stitch-27-baseline-index.json + DESIGN.md).
 * 3. Builds normalized alignment manifest (.audit/prd-code-diff/screen-alignment-manifest.json)
 *    between PRD1 and PRD2 across Exact_Matched, Only_in_PRD1, Only_in_PRD2, and Renamed_or_Split.
 */
import { createHash } from 'node:crypto'
import { existsSync, mkdirSync, readFileSync, writeFileSync } from 'node:fs'
import { resolve } from 'node:path'

import {
  normalizeStitchHtml,
  stripSharedBlocks,
} from '../sanbao-upstream/scripts/stitch/stitch-baseline.mjs'

const ROOT = resolve('.audit/prd-code-diff')
const PRD1_DIR = resolve(ROOT, 'raw/prd1')
const PRD2_DIR = resolve(ROOT, 'raw/prd2')
const SANBAO_DIR = resolve(ROOT, 'sanbao-upstream')

function sha256(str) {
  return createHash('sha256').update(str, 'utf8').digest('hex')
}

function loadScreens(dir) {
  const list = JSON.parse(readFileSync(resolve(dir, 'screens.json'), 'utf8'))
  return list.map((s) => {
    const meta = JSON.parse(readFileSync(resolve(dir, 'screens', `${s.id}.json`), 'utf8'))
    const htmlPath = resolve(dir, 'screens', `${s.id}.html`)
    const html = readFileSync(htmlPath, 'utf8')
    const normalized = normalizeStitchHtml(html)
    const stripped = normalizeStitchHtml(stripSharedBlocks(html))
    return {
      ...meta,
      htmlPath,
      htmlBytes: Buffer.byteLength(html, 'utf8'),
      rawSha256: sha256(html),
      normalizedSha256: sha256(normalized),
      screenOnlySha256: sha256(stripped),
      code: extractScreenCode(meta.title, meta.id),
    }
  })
}

function extractScreenCode(title, id) {
  if (!title) return `ID:${id}`
  // Spec boards & Prototypes
  if (title.includes('圆角模态对话框体系')) return 'SPEC-DIALOG'
  if (title.includes('圆角会话画布与输入区')) return 'SPEC-COMPOSER'
  if (title.includes('导航栏、交互控件与主题矩阵规范')) return 'SPEC-NAV-CONTROLS'
  if (title.startsWith('Prototype ·')) {
    if (title.includes('核心全景')) return 'PROTO-CORE'
    if (title.includes('启动门控')) return 'PROTO-GATE'
  }
  // App / Web numbered screens: "App端 · A01 ..." or "网站端 · W03b ..." or "App端 · DS1-A1 ..." or "App端 · 98-S1 ..." or "App端 · S2-24 ..."
  const m = /(?:App端|网站端)\s*·\s*([A-Za-z0-9]+(?:-[A-Za-z0-9]+)*)/u.exec(title)
  if (m) return m[1]
  return `TITLE:${title}`
}

function extractVisibleTextFingerprint(html) {
  const withoutHead = html.replace(/<head[\s\S]*?<\/head>/iu, '').replace(/<script[\s\S]*?<\/script>/giu, '').replace(/<style[\s\S]*?<\/style>/giu, '')
  const text = withoutHead.replace(/<[^>]+>/gu, ' ').replace(/\s+/gu, ' ').trim()
  return text
}

function jaccardTokens(a, b) {
  const ta = new Set(a.split(/\s+/u).filter((t) => t.length >= 2))
  const tb = new Set(b.split(/\s+/u).filter((t) => t.length >= 2))
  if (ta.size === 0 || tb.size === 0) return 0
  let inter = 0
  for (const t of ta) if (tb.has(t)) inter += 1
  return inter / (ta.size + tb.size - inter)
}

const prd1Screens = loadScreens(PRD1_DIR)
const prd2Screens = loadScreens(PRD2_DIR)

// 1. Cross-check Online PRD2 vs Sanbao upstream/main baseline
const repoIndex = JSON.parse(readFileSync(resolve(SANBAO_DIR, 'docs/specs/stitch-27-baseline-index.json'), 'utf8'))
const repoViewportManifest = JSON.parse(readFileSync(resolve(SANBAO_DIR, 'docs/specs/stitch-27-viewport-manifest.json'), 'utf8'))
const repoBaselineDir = resolve(SANBAO_DIR, 'assets/stitch-design-system/baseline/2.7')
const repoDesignMd = readFileSync(resolve(SANBAO_DIR, 'apps/sage-shell/DESIGN.md'), 'utf8')
const prd2DesignMd = readFileSync(resolve(PRD2_DIR, 'files/DESIGN.md'), 'utf8')
const prd1DesignMd = readFileSync(resolve(PRD1_DIR, 'files/DESIGN.md'), 'utf8')
const prd2DesignSystem = JSON.parse(readFileSync(resolve(PRD2_DIR, 'design-systems.json'), 'utf8'))
const prd1DesignSystem = JSON.parse(readFileSync(resolve(PRD1_DIR, 'design-systems.json'), 'utf8'))

const prd2ById = new Map(prd2Screens.map((s) => [s.id, s]))
const repoIndexById = new Map(repoIndex.screens.map((s) => [s.screenId, s]))

const crossCheckItems = []
let exactNormMatch = 0
let screenOnlyMatch = 0
let htmlDrifted = 0
let viewportDrifted = 0
let titleDrifted = 0
let missingInOnline = 0

for (const r of repoIndex.screens) {
  const sid = r.screenId
  const online = prd2ById.get(sid)
  const repoHtmlPath = resolve(repoBaselineDir, `${sid}.html`)
  const repoHtml = existsSync(repoHtmlPath) ? readFileSync(repoHtmlPath, 'utf8') : null
  const repoDiskSha = repoHtml ? sha256(repoHtml) : null
  if (!online) {
    missingInOnline += 1
    crossCheckItems.push({ screenId: sid, status: 'missing_online', repoTitle: r.title })
    continue
  }
  const normEqual = online.normalizedSha256 === r.normalizedSha256
  const screenEqual = online.screenOnlySha256 === r.screenOnlySha256
  const vpEqual = online.width === r.viewport.width && online.height === r.viewport.height
  const titleEqual = online.title === r.title
  if (normEqual) exactNormMatch += 1
  else htmlDrifted += 1
  if (screenEqual) screenOnlyMatch += 1
  if (!vpEqual) viewportDrifted += 1
  if (!titleEqual) titleDrifted += 1

  if (!normEqual || !vpEqual || !titleEqual) {
    crossCheckItems.push({
      screenId: sid,
      code: online.code,
      onlineTitle: online.title,
      repoTitle: r.title,
      onlineViewport: `${online.width}x${online.height}`,
      repoViewport: `${r.viewport.width}x${r.viewport.height}`,
      normEqual,
      screenOnlyEqual: screenEqual,
      vpEqual,
      titleEqual,
      onlineNormSha: online.normalizedSha256.slice(0, 12),
      repoNormSha: r.normalizedSha256.slice(0, 12),
      repoDiskMatchesIndex: repoDiskSha === r.rawSha256,
    })
  }
}

const extraInOnlinePrd2 = prd2Screens.filter((s) => !repoIndexById.has(s.id)).map((s) => ({
  screenId: s.id,
  code: s.code,
  title: s.title,
  viewport: `${s.width}x${s.height}`,
}))

const prd2OnlineDsStr = JSON.stringify(prd2DesignSystem)
const prd1OnlineDsStr = JSON.stringify(prd1DesignSystem)

const prd2VsRepoCrossCheck = {
  generatedAt: new Date().toISOString(),
  onlineProjectId: '11167952065278097692',
  onlineUpdateTime: JSON.parse(readFileSync(resolve(PRD2_DIR, 'project.json'), 'utf8')).updateTime,
  repoCommit: '6193a9939794da73eb613c97a9ee4b63d8d7b9da',
  repoBaselineFetchedAt: repoIndex.fetchedAt,
  counts: {
    repoIndexScreens: repoIndex.screens.length,
    onlinePrd2Screens: prd2Screens.length,
    exactNormalizedShaMatch: exactNormMatch,
    screenOnlyShaMatch: screenOnlyMatch,
    htmlDriftedCount: htmlDrifted,
    viewportDriftedCount: viewportDrifted,
    titleDriftedCount: titleDrifted,
    missingInOnlineCount: missingInOnline,
    extraInOnlineCount: extraInOnlinePrd2.length,
  },
  designDocs: {
    repoAppsDesignMdSha256: sha256(repoDesignMd),
    repoAppsDesignMdBytes: Buffer.byteLength(repoDesignMd, 'utf8'),
    onlinePrd2FilesDesignMdSha256: sha256(prd2DesignMd),
    onlinePrd2FilesDesignMdBytes: Buffer.byteLength(prd2DesignMd, 'utf8'),
    onlinePrd1FilesDesignMdSha256: sha256(prd1DesignMd),
    onlinePrd1FilesDesignMdBytes: Buffer.byteLength(prd1DesignMd, 'utf8'),
    repoIndexRecordedOnlineDesignMdSha256: repoIndex.authority?.designMdSha256 ?? null,
    onlinePrd2DesignSystemJsonSha256: sha256(prd2OnlineDsStr),
    onlinePrd1DesignSystemJsonSha256: sha256(prd1OnlineDsStr),
    prd2DesignMdEqualsPrd1DesignMd: prd2DesignMd === prd1DesignMd,
    prd2DesignSystemEqualsPrd1: prd2OnlineDsStr === prd1OnlineDsStr,
  },
  extraInOnlinePrd2,
  driftedItems: crossCheckItems,
}

// 2. Pair PRD1 and PRD2 screens
const prd1ById = new Map(prd1Screens.map((s) => [s.id, s]))
const prd2MatchedIds = new Set()
const prd1MatchedIds = new Set()

const exactMatched = []
// First pass: match by identical Stitch node ID
for (const s1 of prd1Screens) {
  const s2 = prd2ById.get(s1.id)
  if (s2) {
    prd1MatchedIds.add(s1.id)
    prd2MatchedIds.add(s2.id)
    exactMatched.push({
      matchKey: s1.code,
      matchMethod: 'node_id',
      prd1: {
        id: s1.id,
        code: s1.code,
        title: s1.title,
        viewport: `${s1.width}x${s1.height}`,
        width: s1.width,
        height: s1.height,
        rawSha256: s1.rawSha256,
        normalizedSha256: s1.normalizedSha256,
        screenOnlySha256: s1.screenOnlySha256,
      },
      prd2: {
        id: s2.id,
        code: s2.code,
        title: s2.title,
        viewport: `${s2.width}x${s2.height}`,
        width: s2.width,
        height: s2.height,
        rawSha256: s2.rawSha256,
        normalizedSha256: s2.normalizedSha256,
        screenOnlySha256: s2.screenOnlySha256,
      },
      sameTitle: s1.title === s2.title,
      sameViewport: s1.width === s2.width && s1.height === s2.height,
      sameNormalizedHtml: s1.normalizedSha256 === s2.normalizedSha256,
      sameScreenOnlyHtml: s1.screenOnlySha256 === s2.screenOnlySha256,
    })
  }
}

// Second pass on remaining unmatched screens: match by extracted code
const unmatched1 = prd1Screens.filter((s) => !prd1MatchedIds.has(s.id))
const unmatched2 = prd2Screens.filter((s) => !prd2MatchedIds.has(s.id))
const u2ByCode = new Map()
for (const s2 of unmatched2) {
  if (!u2ByCode.has(s2.code)) u2ByCode.set(s2.code, [])
  u2ByCode.get(s2.code).push(s2)
}

for (const s1 of unmatched1) {
  const candidates = u2ByCode.get(s1.code)
  if (candidates && candidates.length === 1) {
    const s2 = candidates[0]
    prd1MatchedIds.add(s1.id)
    prd2MatchedIds.add(s2.id)
    exactMatched.push({
      matchKey: s1.code,
      matchMethod: 'business_code_different_node_id',
      prd1: {
        id: s1.id, code: s1.code, title: s1.title, viewport: `${s1.width}x${s1.height}`,
        width: s1.width, height: s1.height, rawSha256: s1.rawSha256,
        normalizedSha256: s1.normalizedSha256, screenOnlySha256: s1.screenOnlySha256,
      },
      prd2: {
        id: s2.id, code: s2.code, title: s2.title, viewport: `${s2.width}x${s2.height}`,
        width: s2.width, height: s2.height, rawSha256: s2.rawSha256,
        normalizedSha256: s2.normalizedSha256, screenOnlySha256: s2.screenOnlySha256,
      },
      sameTitle: s1.title === s2.title,
      sameViewport: s1.width === s2.width && s1.height === s2.height,
      sameNormalizedHtml: s1.normalizedSha256 === s2.normalizedSha256,
      sameScreenOnlyHtml: s1.screenOnlySha256 === s2.screenOnlySha256,
    })
  }
}

const rem1 = prd1Screens.filter((s) => !prd1MatchedIds.has(s.id))
const rem2 = prd2Screens.filter((s) => !prd2MatchedIds.has(s.id))

// Third pass: check text/DOM similarity among unmatched screens for Renamed_or_Split
const renamedOrSplit = []
const splitPaired1 = new Set()
const splitPaired2 = new Set()
for (const s1 of rem1) {
  const t1 = extractVisibleTextFingerprint(readFileSync(s1.htmlPath, 'utf8'))
  let best = null
  for (const s2 of rem2) {
    if (splitPaired2.has(s2.id)) continue
    const t2 = extractVisibleTextFingerprint(readFileSync(s2.htmlPath, 'utf8'))
    const sim = jaccardTokens(t1, t2)
    if (sim >= 0.55 && (!best || sim > best.sim)) {
      best = { s2, sim }
    }
  }
  if (best) {
    splitPaired1.add(s1.id)
    splitPaired2.add(best.s2.id)
    renamedOrSplit.push({
      similarity: Number(best.sim.toFixed(3)),
      prd1: { id: s1.id, code: s1.code, title: s1.title, viewport: `${s1.width}x${s1.height}` },
      prd2: { id: best.s2.id, code: best.s2.code, title: best.s2.title, viewport: `${best.s2.width}x${best.s2.height}` },
    })
  }
}

const onlyInPrd1 = rem1
  .filter((s) => !splitPaired1.has(s.id))
  .map((s) => ({ id: s.id, code: s.code, title: s.title, viewport: `${s.width}x${s.height}`, width: s.width, height: s.height, sourceUri: s.sourceUri }))

const onlyInPrd2 = rem2
  .filter((s) => !splitPaired2.has(s.id))
  .map((s) => ({ id: s.id, code: s.code, title: s.title, viewport: `${s.width}x${s.height}`, width: s.width, height: s.height, sourceUri: s.sourceUri }))

const manifest = {
  generatedAt: new Date().toISOString(),
  prd1ProjectId: '14193097608986504913',
  prd2ProjectId: '11167952065278097692',
  counts: {
    prd1Total: prd1Screens.length,
    prd2Total: prd2Screens.length,
    exactMatched: exactMatched.length,
    exactMatchedIdenticalNormalizedHtml: exactMatched.filter((x) => x.sameNormalizedHtml).length,
    exactMatchedIdenticalScreenOnlyHtml: exactMatched.filter((x) => x.sameScreenOnlyHtml).length,
    exactMatchedTitleDiffs: exactMatched.filter((x) => !x.sameTitle).length,
    exactMatchedViewportDiffs: exactMatched.filter((x) => !x.sameViewport).length,
    renamedOrSplit: renamedOrSplit.length,
    onlyInPrd1: onlyInPrd1.length,
    onlyInPrd2: onlyInPrd2.length,
  },
  exactMatched,
  renamedOrSplit,
  onlyInPrd1,
  onlyInPrd2,
}

mkdirSync(resolve(ROOT, 'reports'), { recursive: true })
writeFileSync(resolve(ROOT, 'screen-alignment-manifest.json'), JSON.stringify(manifest, null, 2))
writeFileSync(resolve(ROOT, 'prd2-vs-repo-crosscheck.json'), JSON.stringify(prd2VsRepoCrossCheck, null, 2))

console.log('CROSS_CHECK_COUNTS:', JSON.stringify(prd2VsRepoCrossCheck.counts, null, 2))
console.log('DESIGN_DOCS:', JSON.stringify(prd2VsRepoCrossCheck.designDocs, null, 2))
console.log('ALIGNMENT_COUNTS:', JSON.stringify(manifest.counts, null, 2))
console.log('ONLY_IN_PRD1:', onlyInPrd1.map((x) => `${x.code} (${x.title})`))
console.log('ONLY_IN_PRD2:', onlyInPrd2.map((x) => `${x.code} (${x.title})`))
console.log('RENAMED_OR_SPLIT:', renamedOrSplit)
