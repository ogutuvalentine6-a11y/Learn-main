# Preservation Report

What is verified and what is not, from terminal output pasted during this audit.

## What the audit wrote
- Only files inside the proposal workspace (now named 1learn_main_proposal). Every script was read-only toward the project
  and refused to overwrite (noclobber, existence checks). The workspace was renamed by someone else; it was not renamed back.

## Baselines
- Baseline 1 (930 files, 2026-11-19 08:47). Checks at 08:58 and 09:06 on Nov 19 found no change to any baseline file.
- By the Step 13 check, 48 baseline files differed and about 50 files had been added in apps/, docs/ and the repo root.
  File modification times place the changes between 2026-11-19 09:53 and 2026-11-20 16:32; HEAD unchanged (e02e9b0); nothing committed.
  A second proposal folder (learn_main_proposal/) and docs/engineering/* show another session worked in the repo.
  Whether those changes were authorised by the owner has not been answered. The audit commands did not make them.
- Baseline 2 (977 files, Step 14): 1learn_main_proposal/baseline2/. It excludes proposal folders, caches, videos, node_modules, .next.
- docs/cloud-engineering/ (two files) was added on 2026-11-23 by a pasted session outside this audit.

## Backup
- ~/Learn-main-backup-20261123-110630.tar.gz (347 MB, 3866 entries). Excludes venv, node_modules, .next and videos/.
  It captures the state after the changes above. Pre-change contents of the 48 files were never backed up; git cannot restore them (apps/ untracked).

## Not claimed
- No restore was performed or attempted. No application test was run by this audit. No production readiness is claimed.
- The 85-test result covers the engine only. Test counts quoted in docs/engineering/* are their claims.

## Result of the latest check
- See review/PRESERVATION_CHECK_4.txt (comparison with baseline 2).
