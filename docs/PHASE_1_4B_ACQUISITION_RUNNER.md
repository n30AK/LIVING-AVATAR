# Phase 1.4B — Acquisition runner

## Runner decision

Repository inspected with `gh repo view`: `n30AK/LIVING-AVATAR` is public and current credential has ADMIN permission. No pre-existing `.github/workflows` files or CI workflows were present. The repository actions-permissions API check returned HTTP 403 (`Resource not accessible by integration`), so repository-level Actions policy could not be independently read from this integration.

A narrowly scoped workflow was added at `.github/workflows/living-avatar-asset-acquisition.yml`: `workflow_dispatch` only, `ubuntu-latest`, 10-minute timeout, read-only `contents` permission, a pinned checkout action, no secrets, and an explicit confirmation input. It probes only the approved HTTPS source-page domains and extracts visible license text to its job report. It never fetches model/archive bytes.

## Binary-artifact security decision

The repository is public. Its workflow/artifact access configuration could not be read due the above 403, and public repository read access does not provide a basis to guarantee that binary workflow artifacts are restricted to the owner. Therefore no GLB/ZIP is downloaded or uploaded. No GitHub release or public binary storage is used. The script contains size/redirect/format validation groundwork only for a future private acquisition environment; binary acquisition remains disabled in the workflow.

The runner must be manually dispatched with `acknowledge_metadata_only=true`. Job output is public and must contain only public source/license page information, no credentials or owner-private data. The evidence pages are written only to the ephemeral runner temp directory; no source HTML or binary artifact is persisted in this public repository.

## Dispatch attempt and exact blocker

The workflow and script were pushed on the active branch in commit `6883d38`. A manual `gh workflow run living-avatar-asset-acquisition.yml --ref arena/9c83c3ea-living-avatar -f acknowledge_metadata_only=true` was attempted and GitHub returned `HTTP 404: Not Found` for `/repos/n30AK/LIVING-AVATAR/actions/workflows/living-avatar-asset-acquisition.yml`. `gh workflow list --all` showed no registered workflows before dispatch. This is consistent with GitHub's workflow-dispatch requirement that the workflow be registered on the default branch; the active development branch is not the default branch. No run was created, no runner was allocated, and no source-page network request was made.

The workflow must not be merged into `main` or another production branch without owner authorization. Consequently runner availability and source-host connectivity remain **NOT VERIFIED**. See the evidence and acceptance reports for exact status. No asset purchases, subscriptions, paid runners, paid APIs, database migrations, or production deployments are part of this workflow.
