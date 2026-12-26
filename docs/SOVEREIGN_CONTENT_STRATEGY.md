# Sovereign Content Strategy

Version: 0.1.0
Status: implementation scaffold; not yet independently tested on an owner device.

## Purpose
Create a discoverable, portable catalogue for content held across multiple repositories and local/offline storage. The 50,000-file milestone is a capacity target, not a requirement to generate placeholder files.

## Architecture
- **Buddy.gov:** governance, catalogue schema, operating instructions and safe tooling.
- **Category repositories:** independently versioned collections for learning packs, videos, financial simulations, visualisations, creative works and agent configurations.
- **Local/offline vault:** authoritative location for private or sensitive source material. GitHub is optional synchronisation, not the only copy.
- **Catalogue manifests:** SHA-256 checksums, relative paths, byte sizes, timestamps and repository identifiers. Metadata only, never file contents.
- **Search:** local search over generated JSONL manifests; no network required.
- **Large assets:** Git LFS is recommended for eligible binaries. Check account storage and bandwidth quotas before bulk migration.

## Safety model
1. Default to local-only scanning. The scanner does not upload files or contact external services.
2. Exclude secrets and common private-key files by default. Review manifests before sharing.
3. Never commit .env files, credentials, personal records, private keys, or raw financial/customer data.
4. Encryption uses age and signing uses minisign on the owner's device. Private keys stay outside repositories.
5. A hash detects later changes; it does not prove authorship. A signature authenticates only against a trusted public key.
6. Repository registration is not permission to publish or mirror contents.
7. No agent may expand its own access, publish data, alter permissions, or approve its own changes.

## Commands
~~~bash
./scripts/add-repo.sh /path/to/content --repo owner/category-repo
./scripts/search.sh /path/to/content/.sovereign/manifest.jsonl "trade policy"
./scripts/add-repo.sh /path/to/content --repo owner/category-repo --sign-key ~/.config/minisign/content.key
./scripts/add-repo.sh /path/to/content --repo owner/category-repo --encrypt-to age1...
~~~
Requires Python 3.9+. Optional signing/encryption require minisign and age.

## Suggested categories
docs-exam-packs, videos-essays, data-financial-simulations, visualizations-rack, creative-haikus, buddy-agent-configs. These are proposals, not newly created repositories.

## Rollout gates
- **Built:** scripts and docs exist in Git.
- **Tested:** repeatable clean-checkout tests pass for exclusions, hashes, search, signing and encryption where enabled.
- **Operational:** owner device indexes approved real content, verifies hashes, restores an offline pack and records evidence.
- **Scale gate:** measure repo count, file count, bytes, LFS usage, backup/restore time and search latency before expanding beyond 50,000 records.

## Limitations
This is a catalogue and packaging foundation. It does not yet implement a distributed search API, automatic repository creation, cloud mirroring, agent ingestion, key management, or a verified offline restore workflow.
