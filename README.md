# Labor Economics Monitor 2.0

Independent, static Chinese research workspace. No changes are made to the original GitHub repository.

## Run locally

`python -m http.server 8080 --directory dist`, then open http://localhost:8080.

## Data provenance (read 2026-12-24)

- Original repository (master, API pushed_at 2026-12-21): `https://github.com/chejinxuan623/labor-econ-monitor`. Original data, processing scripts, tests and workflows preserved under `upstream/`.
- Original published MkDocs index (Last-Modified 2026-11-15): `https://chejinxuan623.github.io/labor-econ-monitor/search/search_index.json`. 137 independent paper detail pages; original index reports 138 rows. Historical count discrepancy retained, not invented.
- 68 latest candidates (11 relevant, 57 off_topic), 51 Reading list records. The catalog merges exact DOI / normalized title matches and labels origin. Original review reasons are retained as title-level judgments, not full text findings.

## Update
The site is a dated snapshot; no schedule is connected to the preview. The original weekly GitHub workflow is preserved under upstream only, not enabled on the independent Sites repository. To collect fresh metadata locally, run:

```sh
cd upstream
python -m unittest discover -s tests -v
python scripts/fetch.py
python scripts/merge_versions.py
cd ..
python scripts/build_data.py
```

The original fetcher reads Crossref by ISSN and NBER RSS; network access is necessary. This can produce new candidates without modifying the upstream GitHub repository. Before an updated deployment, update the snapshot and source labels in the builder and UI if necessary. Keep old snapshots to retain historical candidates. Review and publish the refreshed dist directory via the independent deployment workflow. AI and full-text processing are not configured. No external account is needed for browser-local bookmarks.

## 修复记录（2026-12-24）

- 修复 app.js 顶层函数名 top 与 window.top 冲突导致页面卡在加载中的问题（更名为 topPick）。
- 构建脚本改为动态取当天日期，并为预排期（online-first）论文加 onlineFirst 标记与界面标签。
