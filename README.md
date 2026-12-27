<p align="center">
  <img src=".github/assets/kstuff-ng.svg" alt="kstuff-ng - PlayStation 5 payload" width="100%">
</p>

<p align="center">
  <a href="https://github.com/niakw/kstuff-ng-13.60/releases/latest"><img src="https://img.shields.io/github/v/release/niakw/kstuff-ng-13.60?style=for-the-badge&color=a78bfa&labelColor=171b2b" alt="Latest kstuff-ng 13.60 release"></a>
  <a href="#compatibility"><img src="https://img.shields.io/badge/PS5-1.00_to_13.60-67e8f9?style=for-the-badge&labelColor=171b2b" alt="PS5 firmware 1.00 to 13.60 - see compatibility"></a>
  <a href="LICENSE"><img src="https://img.shields.io/badge/license-GPL--3.0-c4b5fd?style=for-the-badge&labelColor=171b2b" alt="GPL-3.0 license"></a>
</p>

<p align="center">
  <strong>FPKG support. FSELF loading. Integrated rest-mode handling.</strong><br>
  Unofficial PS5 13.60 repository: kstuff-ng v1.05 with the full-shutdown guard from upstream PR #95.<br>
  Next-generation PS5 kstuff by EchoStretch and the community, built on sleirsgoevy's original kstuff.
</p>

<p align="center">
  <a href="https://github.com/niakw/kstuff-ng-13.60/releases/latest"><strong>Download</strong></a> &nbsp; / &nbsp;
  <a href="#getting-started">Getting started</a> &nbsp; / &nbsp;
  <a href="#compatibility">Compatibility</a> &nbsp; / &nbsp;
  <a href="#building-from-source">Build</a> &nbsp; / &nbsp;
  <a href="https://github.com/EchoStretch/kstuff-ng/pull/95">Upstream PR #95</a>
</p>

---

**[kstuff-ng](https://github.com/EchoStretch/kstuff-ng)** is the next-generation PlayStation 5 kstuff payload, built on **[sleirsgoevy's original kstuff](https://github.com/sleirsgoevy/ps4jb-payloads/tree/bd-jb)** in the `bd-jb` branch of `ps4jb-payloads`.

This repository ([niakw/kstuff-ng-13.60](https://github.com/niakw/kstuff-ng-13.60)) is an unofficial, standalone repository for PS5 firmware **13.60**. It contains upstream kstuff-ng v1.05 with the full-shutdown guard proposed in [PR #95](https://github.com/EchoStretch/kstuff-ng/pull/95). See its [releases](https://github.com/niakw/kstuff-ng-13.60/releases) for builds and release notes. The official project, issue tracker and release history are at [EchoStretch/kstuff-ng](https://github.com/EchoStretch/kstuff-ng).

## What it does

kstuff-ng provides kernel and shell patches for **fake packages (FPKGs)** and **fake-signed executables (FSELFs)** on the PlayStation 5. It includes package and executable handling, NPDRM license handling, PFS cryptography, and the system integration needed to keep these components working together.

| Component | Role |
| :--- | :--- |
| **FPKG support** | Installs firmware-specific FPKG patches, with bootstrap retries and readiness checks. |
| **FSELF loading** | Handles fake-signed executables and libraries through the kstuff hooks. |
| **Rest-mode handling** | Coordinates suspend/resume, restores retained FPKG state, and revalidates patch readiness. |
| **Shell integration** | Applies ShellCore patches, watches ShellUI for patching and retries, and updates application database DRM entries. |
| **Crypto** | Uses BearSSL and Intel ISA-L Crypto in the PFS and executable-handling paths. |

> [!IMPORTANT]
> kstuff-ng requires an existing exploit and a compatible payload loader that supplies the PS5 Payload SDK arguments and kernel read/write primitives. Loading this ELF is a step in an established jailbreak setup; the ELF does not provide the initial exploit.

> [!NOTE]
> This is not an official EchoStretch release. The full-shutdown change was tested on PS5 13.60 only.

## Shutdown fix (firmware 13.60)

On firmware 13.60, a user reported a power-on/off issue after full shutdown with kstuff-ng v1.05. The cause is not proven. This repository carries a precautionary guard from [upstream PR #95](https://github.com/EchoStretch/kstuff-ng/pull/95):

- Detect full shutdown or reboot from both `SceSystemStateMgrInfo` and `SceSystemStateMgrStatus`, while keeping rest mode (`MAIN_ON_STANDBY`) distinct.
- Close FPKG readiness and release the persistent A53 transport once on shutdown, then stop A53, mount and security-flag work.
- Deny pending ShellCore gate requests safely and avoid new ShellUI patches during shutdown.
- Refuse hook installation during shutdown or reboot, and wait for `WORKING` during boot.

Validation on PS5 13.60 with the ELF from release [`v1.05-fw13.60-shutdown.2`](https://github.com/niakw/kstuff-ng-13.60/releases/tag/v1.05-fw13.60-shutdown.2) (SHA-256 `386f6751b78d824e01ab95c8affe3b35f4181fba5da777ffc276bed516a663cb`):

- 2026-12-26: one fresh launch and one full shutdown completed without the brief power-on/off symptom or a startup failure.
- 2026-12-27: a second console test after a long session completed without the issue.

Still unverified: repeated full-shutdown cycles, rest mode / Connected Standby resume, and controller power-on. Two successful shutdowns do not prove a permanent fix. See [docs/PS5_13_60_SHUTDOWN_LIFECYCLE.md](docs/PS5_13_60_SHUTDOWN_LIFECYCLE.md) for technical details and the remaining limits.

## Getting started

1. **Check compatibility.** Confirm your console firmware and loader are suitable for the release you intend to use.
2. **Download the payload.** Get **`kstuff.elf`** (and its matching **`kstuff.elf.sha256`**) from the [latest release](https://github.com/niakw/kstuff-ng-13.60/releases/latest). The current release is `v1.05-fw13.60-shutdown.2`.
3. **Load the payload.** Use your existing exploit's compatible ELF-loading workflow to launch the downloaded ELF.
4. **Wait for FPKG readiness.** Allow patch installation to finish before launching an FPKG. The success notification begins with **`FPKG patch installed successfully`** and can include the successful attempt numbers.

The welcome notification appears earlier in initialization. For FPKG use, wait for the separate FPKG success notification.

### Recommended payload order

The [v1.05 release notes](https://github.com/EchoStretch/kstuff-ng/releases/tag/v1.05) recommend this order for loading speed when using these payloads:

```text
kstuff-ng  ->  shadowmountplus  ->  nanodns  ->  ftpsrv
```

This is a startup-order recommendation for that combination, not a list of build dependencies.

<details>
<summary><strong>Verify your download on Windows</strong></summary>

Open PowerShell in the folder containing your download:

```powershell
(Get-FileHash .\kstuff.elf -Algorithm SHA256).Hash
```

Compare the calculated hash with the first field in the accompanying `kstuff.elf.sha256` file from the same release. Letter case does not matter.

</details>

## Compatibility

The **v1.05 release declares firmware support from 1.00 to 13.60**. DevKit and TestKit support was added in v1.02. Compatibility still depends on the exact firmware, console type, and available exploit/loader. Consult the selected release's notes for build-specific changes and reported testing.

The full-shutdown guard in this repository was tested only on PS5 firmware 13.60 in two console tests (2026-12-26 and 2026-12-27). Other firmware versions have not been hardware-qualified for this change.

| Scope | Status |
| :--- | :--- |
| **Release firmware range** | 1.00 to 13.60, as stated in the release notes. |
| **Shutdown guard (this repository)** | Tested on PS5 13.60 only. Repeated cycles, rest mode / Connected Standby resume and controller power-on remain unverified. |
| **Console types** | Retail, DevKit, and TestKit paths are present. |
| **Retail 1.05, 1.10, 1.11, 1.13** | The current source disables the FPKG/resume manager on these versions because their retail ShellCore hook sites are absent. Core firmware recognition alone does not imply FPKG availability. |
| **14.xx** | Outside the declared release range. Standard builds cap FPKG support at 13.60 even though newer core offsets exist. |

<details>
<summary><strong>Developer note: the optional 14.xx build switch</strong></summary>

The Makefile exposes `FPKG_FW_14_PLUS=1`. This raises the FPKG policy ceiling to **14.10**, rather than enabling every 14.xx version. It is disabled by default and is not a claim of released or console-tested compatibility. See the [firmware policy](include/fpkg-firmware-policy.h) and [firmware profiles](include/fpkg-firmware-profile.h).

</details>

## v1.05 highlights

The [v1.05 release notes](https://github.com/EchoStretch/kstuff-ng/releases/tag/v1.05) report:

- Reduced background CPU overhead during normal system use and game launches through ShellCore NPDRM ioctl pre-filtering and per-CPU firmware profile caching (verified on FW 4.03 and 13.60).
- A fix for a rare CPU hang that could occur when a thread entered UELF with a pending floating-point exception.
- Rest-mode improvements for standby resume handling and rollback of suspend hooks if sleep preparation fails.
- Hardening across PS5 FPKG patching, plaintext mounting, fake-key handling, and FSELF verification.
- ShellUI hook safety fixes and reduced idle background polling when ShellUI is already patched.
- Fixes for internal syscall lookup, debug-register cleanup, diagnostic snapshot bounds checks, and incremental build dependencies.

See the [release history](https://github.com/EchoStretch/kstuff-ng/releases) for earlier changes and downloads.

## Building from source

The repository's [build workflow](.github/workflows/build.yml) is the reference build recipe. It uses **Ubuntu 24.04**, the **PS5 Payload SDK**, **SQLite 3.46.1 compiled for PS5**, and the pinned crypto submodules.

### Prepare the toolchain

Install the tools used by CI in an Ubuntu environment with Git available:

```sh
sudo apt-get update
sudo apt-get install -y --no-install-recommends \
  build-essential binutils clang-18 lld-18 llvm-18 nasm yasm unzip
```

Download and extract `ps5-payload-sdk.zip` from the [PS5 Payload SDK releases](https://github.com/ps5-payload-dev/sdk/releases). Set `PS5_PAYLOAD_SDK` to the extracted SDK directory. Follow the workflow's **Build SQLite 3.46.1 for PS5** step to install `sqlite3.h` and the PS5 `libsqlite3.a` into that SDK before building.

### Clone and build

With the SDK and SQLite prepared:

```sh
git clone --recurse-submodules https://github.com/niakw/kstuff-ng-13.60.git
cd kstuff-ng-13.60
make -j"$(nproc)"
```

The output is **`kstuff.elf`** in the repository root. To reproduce a specific published release, check out its tag (such as `v1.05-fw13.60-shutdown.2`) and run `git submodule update --init --recursive` before `make`.

<details>
<summary><strong>Build options and maintenance</strong></summary>

| Option | Default / setup | Purpose |
| :--- | :--- | :--- |
| `PS5_PAYLOAD_SDK` | Set to your SDK installation | Selects the PS5 toolchain and target headers/libraries. |
| `KSTUFF_OBS` | `0` | Set to `1` to compile additional observation counters. |
| `FPKG_FW_14_PLUS` | `0` | Enables the optional FPKG policy described above. |
| `FPKG_RESUME_TIMEOUT_US` | `60000000` | Sets the compiled FPKG resume timeout in microseconds. |

```sh
# Initialize missing crypto submodules.
make modules

# Build with observation counters.
make -j"$(nproc)" KSTUFF_OBS=1

# Remove generated build outputs.
make clean
```

The NG build uses the root Makefile. The older kstuff-lite build script and debug-reader instructions do not apply to this repository.

</details>

## Troubleshooting

| Message or symptom | What to check |
| :--- | :--- |
| **`ps5-kstuff is already loaded`** | The payload detected an existing kstuff instance and refused to initialize again. Check whether your startup workflow already loads it. |
| **`your firmware is not supported`** | Check the release range and exact firmware/console combination. The message can identify the core or ShellCore stage. |
| **`FPKG patch installation failed. FPKG is disabled.`** | FPKG readiness was not established. Save the accompanying `kstuff-ng: fpkg:` logs and report the installation stage and result. |
| **`app.db patch failed`** | Capture the SQLite error text along with the payload version and the preceding initialization logs. |
| **Problems after rest mode** | Include whether the failure occurred during suspend, resume, or the next app launch, and attach the `kstuff-ng: fpkg-resume:` logs if available. |

Issues are disabled in this repository. For [bug reports](https://github.com/EchoStretch/kstuff-ng/issues) or feedback on the shutdown guard, use [EchoStretch/kstuff-ng PR #95](https://github.com/EchoStretch/kstuff-ng/pull/95). Include the **release tag or commit**, **firmware**, **console type**, **exploit/loader**, **payload order**, reproducible steps, and relevant logs. Identify whether you used a prebuilt release or a custom build, and list any changed build options.

## Credits

**[sleirsgoevy](https://github.com/sleirsgoevy)** created the original kstuff work. The project points to [ps4jb-payloads, bd-jb branch](https://github.com/sleirsgoevy/ps4jb-payloads/tree/bd-jb) as its original source.

The NG release credits **[EchoStretch](https://github.com/EchoStretch)** for the new design, **[AsakuraFuuko](https://github.com/AsakuraFuuko)** for the FPKG method for firmware 12.00 to 13.60, and **[drakmor](https://github.com/drakmor)** for its integration and code cleanup.

Thanks also to **[ArkSama](https://github.com/ArkSama)**, **[zecoxao](https://github.com/zecoxao)**, **[flatz](https://github.com/flatz)**, **[idlesauce](https://github.com/idlesauce)**, **[buzzer-re](https://github.com/buzzer-re)**, **[Al-Azif](https://github.com/Al-Azif)**, **[Pharaoh2k](https://github.com/Pharaoh2k)**, and everyone who has contributed code, testing, and fixes. See the [release history](https://github.com/EchoStretch/kstuff-ng/releases) for contribution details.

Related work: [kstuff-lite](https://github.com/EchoStretch/kstuff-lite). Crypto dependencies: [BearSSL](https://www.bearssl.org/) and [Intel ISA-L Crypto](https://github.com/intel/isa-l_crypto).

## License

kstuff-ng is licensed under the [GNU General Public License v3.0](LICENSE). Third-party components retain their respective licenses and notices.

---

<p align="center">
  <a href="https://github.com/niakw/kstuff-ng-13.60/releases/latest">Download latest</a> &nbsp; / &nbsp;
  <a href="https://github.com/niakw/kstuff-ng-13.60/releases">Release history</a> &nbsp; / &nbsp;
  <a href="https://github.com/EchoStretch/kstuff-ng/pull/95">Upstream PR #95</a> &nbsp; / &nbsp;
  <a href="https://github.com/EchoStretch/kstuff-ng">Official kstuff-ng</a> &nbsp; / &nbsp;
  <a href="https://github.com/sleirsgoevy/ps4jb-payloads/tree/bd-jb">Original kstuff</a>
</p>
