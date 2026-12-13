# Phase 1.4B — Candidate source evidence

## Run state

Manual dispatch was attempted after publishing the workflow on the active development branch, but GitHub returned `HTTP 404: Not Found` for the workflow dispatch endpoint. The workflow is not registered on the repository's default branch, and no runner job started. No source page was independently retrieved. The owner-provided candidate facts are treated as unverified claims.

| Candidate | Source page | License evidence | Direct file endpoint | Download / hash / size |
|---|---|---|---|---|
| A — InnerScene rigged male base mesh | NOT TESTED | NOT TESTED | NOT TESTED | BLOCKED pending runner result and private binary storage |
| B — Mint Realistic Guy | NOT TESTED | NOT TESTED | NOT TESTED | BLOCKED pending runner result and private binary storage |
| C — Vinish Character Animations | NOT TESTED | NOT TESTED | NOT TESTED | BLOCKED pending runner result and private binary storage |

## Security handling

The GitHub repository is public. No model or ZIP bytes have been retrieved, and no Actions binary artifact is configured. Source-page requests are only made by a successful manual workflow run; redirects must remain HTTPS and on the explicit host allowlist. The current workflow records source-page response status, final URL, redirect chain, content type, retrieval time, and matched license text in its job log/summary. License classification is based only on a literal source-page license identifier; missing or unrecognized statements are BLOCKED, never inferred from the filename or candidate description.

Append actual run IDs, source-page statuses, quoted license context, final URLs, and any errors only after seeing the runner output. No SHA-256, size, archive integrity, GLB structure, or license result is claimed without received bytes or source evidence.
