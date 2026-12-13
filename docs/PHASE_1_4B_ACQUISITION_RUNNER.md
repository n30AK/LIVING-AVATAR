# Phase 1.4B — Acquisition runner

## Runner decision

Repository inspected with `gh repo view`: `n30AK/LIVING-AVATAR` is public and current credential has ADMIN permission. No pre-existing `.github/workflows` files or CI workflows were present. The repository actions-permissions API check returned HTTP 403 (`Resource not accessible by integration`), so repository-level Actions policy could not be independently read from this integration.

A narrowly scoped workflow was added at `.github/workflows/living-avatar-asset-acquisition.yml`: `workflow_dispatch` only, `ubuntu-latest`, 10-minute timeout, read-only `contents` permission, a pinned checkout action, no secrets, and an explicit confirmation input. It probes only the approved HTTPS source-page domains and extracts visible license text to its job report. It never fetches model/archive bytes.

## Binary-artifact security decision

The repository is public. Its workflow/artifact access configuration could not be read due the above 403, and public repository read access does not provide a basis to guarantee that binary workflow artifacts are restricted to the owner. Therefore no GLB/ZIP is downloaded or uploaded. No GitHub release or public binary storage is used. The script contains size/redirect/format validation groundwork only for a future private acquisition environment; binary acquisition remains disabled in the workflow.

The runner must be manually dispatched with `acknowledge_metadata_only=true`. Job output is public and must contain only public source/license page information, no credentials or owner-private data. The evidence pages are written only to the ephemeral runner temp directory; no source HTML or binary artifact is persisted in this public repository.

## Status at implementation

The workflow file is prepared but runner availability and source-host connectivity are **NOT VERIFIED** until GitHub accepts and executes a manual dispatch. See `PHASE_1_4B_ASSET_EVIDENCE.md` and `PHASE_1_4B_ACCEPTANCE_REPORT.md` for actual run results. No asset purchases, subscriptions, paid runners, paid APIs, database migrations, or production deployments are part of this workflow.
