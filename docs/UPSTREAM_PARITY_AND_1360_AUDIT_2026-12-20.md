# PS5 13.60 fork parity and validation audit — 2026-12-20

> **Historical note (2026-12-27):** This audit describes the repository on
> 2026-12-20, when it was still a fork. `niakw/kstuff-ng-13.60` is now a
> standalone repository. For current validation status and the full-shutdown
> guard, see [PS5_13_60_SHUTDOWN_LIFECYCLE.md](PS5_13_60_SHUTDOWN_LIFECYCLE.md)
> and release `v1.05-fw13.60-shutdown.2`.

## Scope and reproducibility

Compared complete GitHub Git tree blob hashes for `niakw/kstuff-ng-13.60`
and `EchoStretch/kstuff-ng`, both on `main`, during the audit. Before
adding this report and the isolated host test workflow, the fork had 255 blob
files, 247 of which were byte-identical to the current upstream. Only eight
paths differed.

At this report's commit there should be 258 blob files in the fork, including
247 byte-identical upstream blobs and 11 fork-specific/modified paths. Recheck
tree hashes when merging future upstream changes.

The five modified upstream paths are:

- `.github/workflows/build.yml`
- `src/fpkg/fpkg_manager.c`
- `src/fpkg/fpkg_manager.h`
- `src/ldr/shellui_patch.c`
- `src/main.c`

Six fork-only paths are:

- `docs/PS5_13_60_SHUTDOWN_LIFECYCLE.md`
- `docs/UPSTREAM_PARITY_AND_1360_AUDIT_2026-12-20.md`
- `.github/workflows/static-checks.yml`
- `tests/test_power_lifecycle.py`
- `tests/test_fw1360_contract.py`
- `tests/test_ci_guard.py`

## Code paths examined

- Core loader, memory allocation, socket/RW locking, sysentvec copies and
  13.60 offsets: identical to current upstream. No offset rewrites justified.
- Kernel UELF syscall/FPKG handlers, mailbox and resume worker: identical to
  upstream; no separate fork-specific code drift detected.
- A53 transport initialization, transaction response matching, FINISH cleanup,
  persistent descriptor release and quiet-window constants: identical upstream.
- Fork-only power monitor and ShellUI thread changes: audited for the
  SHUTDOWN_ON_GOING guard, failed ShellCore gate ACK, bounded event wait,
  startup fallback and no kernel code unloading after resident install.

## Host CI and build freeze

Previously, the only workflow automatically built a PS5 payload on push or
pull request, and there were **zero visible Actions runs** when checked.
A missing run is not a successful run. The build workflow is now only
manual (`workflow_dispatch`) or tied to an explicitly published release.
A second lightweight workflow runs only Python contract tests on push, PR,
or manual dispatch; it installs neither an SDK nor a compiler toolchain.

## Unresolved, hardware-dependent work

These findings **do not** prove the original DualSense power-on issue is fixed:

- FPKG/A53 transactions can be in flight before state 100 is observed.
- No local PS5 SDK compilation, smoke test or instrumented suspend/resume
  cycle has been performed for these commits.
- Other simultaneously loaded payloads may change shutdown behavior.
- Static contracts cannot prove absence of memory corruption, interrupt
  regressions, kernel hangs or controller wake problems.

Do not change firmware offsets or shorten A53 timeout/quiet periods without
hardware data. Retain the known-good ELF and run only one targeted console
qualification after explicit build approval.

## Approved one-shot build request (2026-12-20)

Once the 14 host tests and both CodeQL jobs passed, the console owner
explicitly approved a build if the audit was sufficient. The connected
GitHub tool cannot issue a direct workflow_dispatch, so a strictly
path-filtered `push` trigger on `.github/build-request-1360.txt`
was introduced. This is *not* an automatic source-code build; only
an intentional edit to the request file, a manual dispatch, or a published
release starts the SDK compilation. The static CI safeguard asserts the
exact path filter and prevents accidental broadening of the build trigger.

Candidate build status and artifact must be verified from GitHub Actions;
nothing is deployed to the physical console automatically.
