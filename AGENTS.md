# Working in evals

Read README.md and START.md. These instructions apply across agents. Keep experiment definitions, decisions and reproducible commands in the repository.

- Treat sibling repositories as read-only inputs. Pin source revisions. Never copy private brain material or secrets into Git.
- Keep fixtures separate from framework adapters. Keep answer keys, judge code and unredacted logs outside candidate reach. Use only synthetic public controls here.
- Run make check after setup and git diff --check. Report exactly which checks ran. A scripted control is never an agent result.
- Keep local outputs under runs/. Do not initiate paid model calls, publish artifacts or contact upstream projects without authorization.
