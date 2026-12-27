# Repository Preservation Backup Report

- Date: 2026-12-27
- Repository: https://github.com/mryujruu/yujruu-os
- Default branch: `main`
- Integration branch: `work/unified-shell-integration-2026-12-27`
- Backup workflow branch: `backup/github-actions-mirror-2026-12-27`
- Workflow run: [52067438432](https://github.com/mryujruu/yujruu-os/actions/runs/52067438432)
- Artifact: [yujruu-os-full-backup-52067438432](https://github.com/mryujruu/yujruu-os/actions/runs/52067438432)
- Artifact ID: `17959162191`
- Artifact SHA-256: `71ab3589d56ad1b8bea7cb24115cfbdd04de2b736e584e97d0e90fa577f210f7`
- Artifact size: 20,796,987 bytes
- Artifact expiry: 2027-03-27

## Backup contents

The verified GitHub Actions artifact contains:
- `yujruu-os.bundle`: complete-history Git bundle.
- `yujruu-os-mirror.tar.gz`: full bare mirror archive.
- `backup-manifest.json`: verification manifest.
- `pull_requests.json`: all 15 accessible PR records and metadata.
- `remote_heads_tags.txt`: remote heads and tags at backup time.
- `remote_pr_refs.txt`: all accessible PR refs.
- `mirror_all_refs.txt`: refs included in the mirror.

## Verification results

The GitHub Actions run completed successfully:
- `git fsck --full`: passed.
- `git bundle verify`: passed.
- Remote heads/tags versus mirror: identical.
- Remote pull-request refs versus mirror: identical.
- Mirror refs versus bundle refs: identical.
- 42 branch refs captured, 0 tag refs present.
- 23 pull-request refs captured (head and available merge refs).
- 15 PR metadata records exported.

The downloaded ZIP was independently checked in the working environment:
- ZIP SHA-256 matched GitHub's artifact digest.
- Archive listing was readable.
- Mirror tarball passed `tar -tzf`.
- Bundle independently passed `git bundle verify` and reported 66 refs with complete history.

## Preservation boundaries

The artifact is a downloadable independent backup of all refs exposed by the repository at the workflow snapshot. GitHub exposes no tag refs at this snapshot (zero tags). PR review threads, comments, check-run history, issues, releases, repository settings, secrets, and external LFS objects are not represented by the exported PR JSON or Git bundle; this artifact must not be described as a backup of those GitHub-side records. Git LFS pointer blobs, if present, require their corresponding LFS objects separately.

No source branch, tag, PR, or `main` was deleted or rewritten. No force push was performed. No local checkout, installed system, ISO build, partition, or bootloader was touched.

## Recovery

1. Download the artifact ZIP from the linked Actions run.
2. Extract `yujruu-os.bundle` and/or `yujruu-os-mirror.tar.gz`.
3. Verify with `git bundle verify yujruu-os.bundle`.
4. Clone from the mirror archive or create a working clone from the bundle.
5. Compare refs against `remote_heads_tags.txt` and `remote_pr_refs.txt`.

The GitHub artifact is retained for 90 days. Keep an additional copy in durable storage before its expiry.


## Post-integration snapshot

A second snapshot was created after the integration work and package-manifest changes:

- Workflow run: [52068497766](https://github.com/mryujruu/yujruu-os/actions/runs/52068497766)
- Artifact: `yujruu-os-full-backup-52068497766`
- Artifact ID: `17959935019`
- SHA-256: `9ad79797540a8239c7357f6859502c9f06ea409638af1c7072ae81aafa4324a5`
- Size: 20,835,485 bytes
- Expiry: 2027-03-27
- Captured integration branch head: `a70547f848a447ca73636d37473fc2b3a5197be6`

This second artifact independently passed the same mirror/ref parity checks, `git bundle verify`, and mirror archive integrity check after download. It contains the updated integration branch and the same 42 branch refs, 23 PR refs, and 15 PR metadata records.
