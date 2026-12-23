#!/usr/bin/env python3
"""
Stage the self-contained private GitHub repository at /Users/ll/Documents/Sage/sage-appui
containing all SageOS PRD1/PRD2 & Sanbao audit reports, visual diff viewer, assets,
raw Stitch exports (excluding local auth probes in raw/phase0/), structured JSON/DOM data,
and audit scripts.

Performs GitHub-friendly link rewriting and strict integrity/security assertions.
"""
from __future__ import annotations

import re
import shutil
from pathlib import Path

SRC = Path('/Users/ll/Documents/Sage/.audit/prd-code-diff')
PKG = SRC / 'desktop-package/Sage-PRD-Code-Audit-20261223'
DEST = Path('/Users/ll/Documents/Sage/sage-appui')
SANBAO_COMMIT = '6193a9939794da73eb613c97a9ee4b63d8d7b9da'
SANBAO_BLOB_PREFIX = f'https://github.com/zjgulai/Sanbao/blob/{SANBAO_COMMIT}/'

REPORT_FILES = [
    '00-审计结果总览.md',
    '01-PRD1-vs-PRD2-Full-Comparison.md',
    '02-Sanbao-Code-vs-PRD2-Strict-Audit.md',
    '03-Code-to-PRD1-Delta-Assessment.md',
    '04-PRD1-Superior-Features-Protection.md',
]

TOP_JSON_FILES = [
    'screen-alignment-manifest.json',
    'prd2-vs-repo-crosscheck.json',
    'prd1-vs-prd2-diff.json',
    'prd1-vs-prd2-deep-audit.json',
    'phase3a-screen-mapping.json',
    'phase3a-static-audit.json',
    'code-vs-prd2-diff.json',
    'prd1-superior-audit.json',
]


def rewrite_links_for_github(text: str) -> str:
    abs_prefix = 'file:///Users/ll/Documents/Sage/.audit/prd-code-diff/'
    # 1. Sanbao upstream source links -> pinned GitHub blob URLs
    text = re.sub(
        re.escape(abs_prefix + 'sanbao-upstream/') + r'([^)#\s]+)(#L[0-9-]+)?',
        lambda m: SANBAO_BLOB_PREFIX + m.group(1) + (m.group(2) or ''),
        text,
    )
    # 2. Script links -> ./scripts/
    text = re.sub(
        re.escape(abs_prefix + 'scripts/') + r'([^)#\s]+)',
        r'./scripts/\1',
        text,
    )
    # 3. Top-level JSON links -> ./data/
    text = re.sub(
        re.escape(abs_prefix) + r'([^/#\s]+\.json)',
        r'./data/\1',
        text,
    )
    # 4. Catch any renders/diffs/live-electron local file:// URIs just in case
    text = text.replace(abs_prefix + 'renders/', './assets/renders/')
    text = text.replace(abs_prefix + 'diffs/', './assets/diffs/')
    text = text.replace(abs_prefix + 'live-electron/', './assets/live-electron/')
    return text


def ignore_junk(_dir: str, names: list[str]) -> set[str]:
    return {n for n in names if n in ('.DS_Store', '__pycache__', 'node_modules') or n.endswith('.pyc')}


def main() -> None:
    if DEST.exists():
        shutil.rmtree(DEST)
    DEST.mkdir(parents=True, exist_ok=True)

    # .gitignore
    (DEST / '.gitignore').write_text(
        '.DS_Store\nnode_modules/\n__pycache__/\n*.pyc\n',
        encoding='utf-8',
    )

    # 1. Reports (00~04) + visual-diff-viewer.html
    for fname in REPORT_FILES:
        txt = (PKG / fname).read_text(encoding='utf-8')
        txt = rewrite_links_for_github(txt)
        (DEST / fname).write_text(txt, encoding='utf-8')

    shutil.copy2(PKG / 'visual-diff-viewer.html', DEST / 'visual-diff-viewer.html')

    # 2. assets/ (renders, diffs, live-electron/app13)
    shutil.copytree(SRC / 'renders', DEST / 'assets/renders', ignore=ignore_junk)
    shutil.copytree(SRC / 'diffs', DEST / 'assets/diffs', ignore=ignore_junk)
    (DEST / 'assets/live-electron/app13').mkdir(parents=True, exist_ok=True)
    for fp in sorted((SRC / 'live-electron/app13').iterdir()):
        if fp.is_file() and fp.suffix in ('.png', '.json'):
            shutil.copy2(fp, DEST / 'assets/live-electron/app13' / fp.name)

    # 3. raw/ (phase1-gate.json, prd1/, prd2/ — strictly skip raw/phase0/)
    (DEST / 'raw').mkdir(parents=True, exist_ok=True)
    shutil.copy2(SRC / 'raw/phase1-gate.json', DEST / 'raw/phase1-gate.json')
    shutil.copytree(SRC / 'raw/prd1', DEST / 'raw/prd1', ignore=ignore_junk)
    shutil.copytree(SRC / 'raw/prd2', DEST / 'raw/prd2', ignore=ignore_junk)

    # 4. data/ (8 top-level JSONs + sanbao-gate-quick.json + dom/)
    (DEST / 'data').mkdir(parents=True, exist_ok=True)
    for jf in TOP_JSON_FILES:
        shutil.copy2(SRC / jf, DEST / 'data' / jf)
    shutil.copy2(SRC / 'reports/sanbao-gate-quick.json', DEST / 'data/sanbao-gate-quick.json')
    shutil.copytree(SRC / 'dom', DEST / 'data/dom', ignore=ignore_junk)

    # 5. scripts/
    shutil.copytree(SRC / 'scripts', DEST / 'scripts', ignore=ignore_junk)

    # 6. README.md built from 00-审计结果总览.md with extra raw/data/scripts navigation
    readme = (DEST / '00-审计结果总览.md').read_text(encoding='utf-8')
    extra_nav = (
        '| `assets/` | 自包含离线静态图像库（`renders/` 160+158+148 张渲染图 + `diffs/` 299 张热力图 + `live-electron/app13/` 42 个实机对照文件） | 由报告及 HTML 自动引用 |\n'
        '| [raw/](./raw/) | 双版 Stitch 全量离线原型资产：`prd1/`（160 屏 HTML/PNG/元数据 + 31 份规范文件）、`prd2/`（158 屏 HTML/PNG/元数据 + 32 份规范文件）、`phase1-gate.json`（已排除本机登录探针） | 原始设计真源归档 |\n'
        '| [data/](./data/) | 全量结构化审计 JSON（对齐清单、三方交叉校验、像素与深度扫描、静态审计、PRD1 反超项）及 `dom/` 466 份 Computed DOM/CSS 快照 | 自动化复算与二次分析 |\n'
        '| [scripts/](./scripts/) | Phase 0–4 全套抓取、对齐、像素差分、DOM 提取、代码扫描、桌面打包与校验脚本 | 复现审计流程 |\n'
        '\n'
        '> **本地打开可视化审阅台**：clone 或下载本仓库后，直接用浏览器双击根目录 `visual-diff-viewer.html` 即可离线浏览四图并排（PRD1 / PRD2 / Code / 热力图）与叠影滑块对照。\n'
    )
    readme = re.sub(
        r'\| `assets/` \|[^\n]+\n',
        extra_nav,
        readme,
        count=1,
    )
    (DEST / 'README.md').write_text(readme, encoding='utf-8')

    # --- Strict Integrity & Security Assertions ---
    # A. No raw/phase0 leaked
    assert not (DEST / 'raw/phase0').exists(), 'raw/phase0 must not be staged!'
    assert not (DEST / 'sanbao-upstream').exists(), 'sanbao-upstream must not be staged!'
    assert not (DEST / 'desktop-package').exists(), 'desktop-package must not be staged!'

    # B. No leftover file:///Users/ll/ links in Markdown
    leftover = []
    for md in sorted(DEST.glob('*.md')):
        txt = md.read_text(encoding='utf-8')
        hits = re.findall(r'file:///Users/ll/[^\s)>"]+', txt)
        if hits:
            leftover.append((md.name, hits[:3]))
    assert not leftover, f'Leftover local file:// links: {leftover}'

    # C. All relative Markdown links resolve inside DEST
    broken = []
    for md in sorted(DEST.glob('*.md')):
        txt = md.read_text(encoding='utf-8')
        for m in re.finditer(r'\[[^\]]+\]\((\./[^)#\s]+)(?:#[^)]+)?\)', txt):
            target = (DEST / m.group(1)).resolve()
            if not target.exists():
                broken.append((md.name, m.group(1)))
    assert not broken, f'Broken relative links: {broken[:10]}'

    # D. No single file > 50MB and no real secret tokens
    secret_pat = re.compile(
        r'(AQ\.[A-Za-z0-9_-]{20,}|ghp_[A-Za-z0-9]{20,}|gho_[A-Za-z0-9]{20,}|'
        r'github_pat_[A-Za-z0-9_]{20,}|AIza[0-9A-Za-z_-]{30,}|sk-[A-Za-z0-9_-]{20,})'
    )
    allowed_placeholders = {'sk-ant-api03-example-masked-key'}
    file_count = 0
    total_bytes = 0
    oversized = []
    secret_hits = []
    for p in DEST.rglob('*'):
        if not p.is_file():
            continue
        file_count += 1
        sz = p.stat().st_size
        total_bytes += sz
        if sz > 50 * 1024 * 1024:
            oversized.append((str(p.relative_to(DEST)), sz))
        if p.suffix in ('.md', '.html', '.json', '.py', '.js', '.mjs', '.ts', '.txt', '.sh'):
            txt = p.read_text(encoding='utf-8', errors='ignore')
            for m in secret_pat.finditer(txt):
                val = m.group(0)
                if val not in allowed_placeholders:
                    secret_hits.append((str(p.relative_to(DEST)), val[:14] + '...'))

    assert not oversized, f'Files > 50MB: {oversized}'
    assert not secret_hits, f'Real secret patterns found: {secret_hits}'

    print(f'Staged {DEST} successfully!')
    print(f'Total files: {file_count}, Total size: {total_bytes / (1024 * 1024):.2f} MB')
    print(f'Root entries: {sorted(p.name for p in DEST.iterdir())}')
    print('All assertions passed: 0 broken links, 0 local file:// URIs, 0 oversized files, 0 secrets.')


if __name__ == '__main__':
    main()
