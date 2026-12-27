
<div align="center">

<img src="./oscam-emu-banner.png" alt="OSCam-Emu | Speedy005" width="100%">

<br><br>

[![Patch](https://img.shields.io/github/actions/workflow/status/speedy005/Oscam-emu/create-patch.yml?branch=master&style=for-the-badge&logo=githubactions&logoColor=white&label=PATCH)](https://github.com/speedy005/Oscam-emu/actions/workflows/create-patch.yml)
[![License](https://img.shields.io/badge/License-GPL--3.0+-blue?style=for-the-badge&logo=gnu)](https://www.gnu.org/licenses/gpl-3.0.html)
[![Last Commit](https://img.shields.io/github/last-commit/speedy005/Oscam-emu?style=for-the-badge&logo=git)](https://github.com/speedy005/Oscam-emu/commits/master/)

[![Stars](https://img.shields.io/github/stars/speedy005/Oscam-emu?style=flat-square&color=gold)](https://github.com/speedy005/Oscam-emu/stargazers)
[![Forks](https://img.shields.io/github/forks/speedy005/Oscam-emu?style=flat-square&color=blue)](https://github.com/speedy005/Oscam-emu/forks)
[![Issues](https://img.shields.io/github/issues/speedy005/Oscam-emu?style=flat-square)](https://github.com/speedy005/Oscam-emu/issues)
[![Repo Size](https://img.shields.io/github/repo-size/speedy005/Oscam-emu?style=flat-square)](https://github.com/speedy005/Oscam-emu)

---

[📖 Documentation](https://git.streamboard.tv/common/oscam/-/wikis/home) •
[📦 Releases](https://github.com/speedy005/Oscam-emu/releases) •
[💬 Discussions](https://github.com/speedy005/Oscam-emu/discussions) •
[🐛 Report a Bug](https://github.com/speedy005/Oscam-emu/issues/new)

</div>

---

## 🚀 About this project

**OSCam-Emu by Speedy005** is an independently maintained
repository based on the original OSCam and OSCam-Emu projects.

This repository focuses on source code maintenance,
EMU patch integration, automated patch generation
and multi-platform compilation.

### ✨ Project highlights

- 🔄 OSCam and OSCam-Emu source integration
- 🧩 Automated EMU patch generation
- 🛡️ Git-based source integrity verification
- 📦 Multi-architecture build support
- 🔐 Optional OpenSSL integration
- 🌐 Integrated Web Interface
- ⚙️ Flexible build configuration
- 🐧 Linux and embedded system support
- 📜 Open source under the GNU GPL

---

## 🛠️ Speedy005 Project Ecosystem

<div align="center">

[![OSCam-Emu](https://img.shields.io/badge/OSCam-EMU-00BFFF?style=for-the-badge&logo=github&logoColor=white)](https://github.com/speedy005/Oscam-emu)
[![OSCam Git](https://img.shields.io/badge/OSCam-GIT-F05032?style=for-the-badge&logo=git&logoColor=white)](https://github.com/speedy005/oscam-git)
[![Patch Manager](https://img.shields.io/badge/Patch-Manager-0078D4?style=for-the-badge&logo=python&logoColor=white)](https://github.com/speedy005/oscam_patch_manager_new)
[![Speedy Build](https://img.shields.io/badge/Speedy-Build-8A2BE2?style=for-the-badge&logo=linux&logoColor=white)](https://github.com/speedy005/speedy_oscam_build)

</div>

| Project | Description |
| :--- | :--- |
| [⚡ OSCam-Emu](https://github.com/speedy005/Oscam-emu) | OSCam source code with EMU integration |
| [🔄 OSCam Git](https://github.com/speedy005/oscam-git) | OSCam base source repository |
| [🧩 OSCam Patch Manager New](https://github.com/speedy005/oscam_patch_manager_new) | Patch generation, management and GitHub integration |
| [🏗️ Speedy OSCam Build](https://github.com/speedy005/speedy_oscam_build) | OSCam build project and releases |

---

## 📥 Getting started

### Clone the repository

```bash
git clone https://github.com/speedy005/Oscam-emu.git
cd Oscam-emu
```

### Update an existing repository

```bash
git pull --ff-only origin master
```

### Display available build options

```bash
make help
```

### Build OSCam-Emu

```bash
make
```

---

## 🖥️ Target architectures

<div align="center">

![x86](https://img.shields.io/badge/x86-32bit-0071C5?style=flat-square)
![x86_64](https://img.shields.io/badge/x86__64-64bit-0071C5?style=flat-square)
![ARM](https://img.shields.io/badge/ARM-32bit-0091BD?style=flat-square)
![AArch64](https://img.shields.io/badge/AArch64-64bit-0091BD?style=flat-square)
![MIPS](https://img.shields.io/badge/MIPS-Supported-orange?style=flat-square)
![MIPSel](https://img.shields.io/badge/MIPSel-Supported-orange?style=flat-square)
![SH4](https://img.shields.io/badge/SH4-Embedded-purple?style=flat-square)
![PowerPC](https://img.shields.io/badge/PowerPC-Embedded-red?style=flat-square)

</div>

OSCam-Emu can be cross-compiled for different target
architectures using compatible toolchains.

| Architecture | Typical target platforms |
| :--- | :--- |
| x86 | 32-bit Linux systems |
| x86_64 | 64-bit Linux systems |
| ARM | ARM-based embedded devices |
| AArch64 | 64-bit ARM devices |
| MIPS | MIPS-based embedded systems |
| MIPSel | Little-endian MIPS devices |
| SH4 | SuperH-based embedded systems |
| PowerPC | PowerPC-based systems |

Actual compatibility depends on the selected toolchain,
target operating system and build configuration.

---

## 🔨 Building from source

For detailed build instructions, please refer to the
official OSCam documentation:

- [Building OSCam](https://git.streamboard.tv/common/oscam/-/wikis/BuildingOscam)
- [Cross-compilation](https://git.streamboard.tv/common/oscam/-/wikis/CrossCompiling)
- [README.build](README.build)
- [README.config](README.config)

### Cross-compilation

Install a suitable toolchain for your target architecture.

Prebuilt toolchains and further information are available
in the official OSCam cross-compilation documentation.

Example for SH4:

```bash
make CROSS=sh4-linux-
```

Using an absolute toolchain path:

```bash
make CROSS=/opt/STM/STLinux-2.3/devkit/sh4/bin/sh4-linux-
```

---

## 📚 Optional dependencies

<div align="center">

![OpenSSL](https://img.shields.io/badge/OpenSSL-Cryptography-721412?style=flat-square&logo=openssl)
![libusb](https://img.shields.io/badge/libusb-USB-0078D4?style=flat-square)
![PCSC](https://img.shields.io/badge/PCSC-Smartcard-228B22?style=flat-square)
![STAPI](https://img.shields.io/badge/STAPI-Hardware-orange?style=flat-square)

</div>

OSCam-Emu supports various optional external libraries
and hardware-specific integrations.

| Dependency | Build option |
| :--- | :--- |
| 🔐 OpenSSL / libcrypto | `make USE_LIBCRYPTO=1` |
| 🔌 libusb | `make USE_LIBUSB=1` |
| 💳 PCSC | `make USE_PCSC=1` |
| 📡 STAPI | `make USE_STAPI=1` |
| 📡 STAPI5 | `make USE_STAPI5=1` |
| ⚙️ CoolAPI | `make USE_COOLAPI=1` |
| 📺 AZBOX | `make USE_AZBOX=1` |

### Example build with optional libraries

```bash
make USE_LIBCRYPTO=1 USE_LIBUSB=1 USE_PCSC=1
```

The required libraries must be available for the
selected target architecture.

### STAPI / STAPI5

For STAPI support, place `liboscam_stapi.a` inside
the `stapi/` directory.

For STAPI5 support, place `liboscam_stapi5.a` inside
the `stapi/` directory.

For additional build options, run:

```bash
make help
```

---

## 🔄 Automated Patch Management

The Speedy005 project ecosystem provides tools for
creating and managing OSCam-Emu patches.

### Patch workflow

```mermaid
flowchart TD
    A["OSCam Base Source"] --> C["OSCam Patch Manager"]
    B["OSCam-Emu Source"] --> C
    C --> D["Patch Generation"]
    D --> E["Patch Validation"]
    E --> F["Patched OSCam-Emu"]
    F --> G["Git Integrity Verification"]
    G --> H["GitHub Repository"]
    G --> I["Multi-Architecture Builds"]

    style A fill:#102A43,stroke:#00BFFF,color:#FFFFFF
    style B fill:#102A43,stroke:#00BFFF,color:#FFFFFF
    style C fill:#005B96,stroke:#00D9FF,color:#FFFFFF
    style D fill:#102A43,stroke:#00BFFF,color:#FFFFFF
    style E fill:#102A43,stroke:#00BFFF,color:#FFFFFF
    style F fill:#005B96,stroke:#00D9FF,color:#FFFFFF
    style G fill:#14532D,stroke:#39FF14,color:#FFFFFF
    style H fill:#102A43,stroke:#00BFFF,color:#FFFFFF
    style I fill:#102A43,stroke:#00BFFF,color:#FFFFFF
```

### Patch Manager features

- OSCam base revision selection
- OSCam-Emu source selection
- Git-based patch generation
- Patch validation and application
- LF line-ending preservation
- Git object and file tree verification
- GitHub repository synchronization

<div align="center">

[![Patch Manager](https://img.shields.io/badge/OSCam-Patch_Manager_New-0078D4?style=for-the-badge&logo=github)](https://github.com/speedy005/oscam_patch_manager_new)

</div>

---

## 🛡️ Source Code Integrity

Source code integrity is an important part of the
Speedy005 development workflow.

The locally updated Patch Manager includes verification
of Git file trees, file modes and blob hashes.

| Verification | Purpose |
| :--- | :--- |
| Git Blob Hashes | Verify file content |
| Git Tree Hashes | Verify complete repository trees |
| File Modes | Preserve executable flags and file types |
| LF Line Endings | Avoid unintended CRLF conversion |
| Patch Validation | Verify patch applicability |
| Remote Verification | Verify uploaded Git commits |

These checks help prevent unintended source modifications
during patch creation and repository synchronization.

---

## 📖 Documentation & Configuration

| Resource | Link |
| :--- | :--- |
| Official OSCam Wiki | [Open Wiki](https://git.streamboard.tv/common/oscam/-/wikis/home) |
| Configuration Wiki | [oscam.conf](https://wiki.streamboard.tv/wiki/OSCam/de/Config/oscam.conf) |
| Build Documentation | [Building OSCam](https://git.streamboard.tv/common/oscam/-/wikis/BuildingOscam) |
| Cross-compilation | [Toolchains & CrossCompiling](https://git.streamboard.tv/common/oscam/-/wikis/CrossCompiling) |
| Manual Pages | [Distribution/doc](Distribution/doc) |
| Version History | [Git Commit History](https://github.com/speedy005/Oscam-emu/commits/master/) |

---

## 📜 Version History

The complete OSCam-Emu development history is available
through GitHub.

<div align="center">

[![Commit History](https://img.shields.io/badge/View-Commit_History-181717?style=for-the-badge&logo=git)](https://github.com/speedy005/Oscam-emu/commits/master/)
[![Activity](https://img.shields.io/github/commit-activity/m/speedy005/Oscam-emu?style=for-the-badge&logo=github)](https://github.com/speedy005/Oscam-emu/activity)

</div>

---

## 💬 Help & Support

Found a bug or have a suggestion?

<div align="center">

[![Issues](https://img.shields.io/badge/Report-Bug-DA3633?style=for-the-badge&logo=github)](https://github.com/speedy005/Oscam-emu/issues/new)
[![Discussions](https://img.shields.io/badge/Join-Discussions-238636?style=for-the-badge&logo=github)](https://github.com/speedy005/Oscam-emu/discussions)

</div>

When reporting an issue, please include:

- OSCam version and revision
- Target architecture
- Operating system
- Build configuration
- Relevant error messages or logs

Please remove passwords, keys and other sensitive
information before sharing configuration files or logs.

---

## 🧩 WebIf script integration example

This repository now includes an example helper script at:

`Distribution/scripts/cccam_import_to_oscam.sh`

It can be used from OSCam WebIf Script page (`/script.html`) by setting
`httpscript` in `oscam.conf` to the directory where this script is deployed,
then running it from the dropdown.

The script fetches CCcam/Newcamd lines from several public pages, converts
those lines to OSCam `[reader]` entries, and writes the resulting server list
to common `oscam.server` target paths used by embedded images.

---

## 🤝 Credits & Upstream Projects

This project would not be possible without the
work of the original OSCam and OSCam-Emu developers.

OSCam-Emu is based on the Streamboard mp-cardserver
0.9d by dukat and has been extended by numerous
contributors over the years.

### Upstream repositories

| Project | Repository |
| :--- | :--- |
| Original OSCam | [Streamboard GitLab](https://git.streamboard.tv/common/oscam) |
| OSCam-Emu Mirror | [GitHub](https://github.com/oscam-mirror/oscam-emu) |

Special thanks to all developers, contributors,
testers and members of the open-source community.

---

## ⚖️ License

<div align="center">

[![GPL](https://img.shields.io/badge/GNU-GPL_v3_or_later-blue?style=for-the-badge&logo=gnu)](https://www.gnu.org/licenses/gpl-3.0.html)

</div>

**OSCam-Emu: Open Source CAM with Emulator**

Copyright (C) 2009–2026 OSCam-Emu developers.

This program is free software: you can redistribute it
and/or modify it under the terms of the GNU General
Public License as published by the Free Software
Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will
be useful, but WITHOUT ANY WARRANTY; without even
the implied warranty of MERCHANTABILITY or FITNESS
FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General
Public License along with this program. If not, see
https://www.gnu.org/licenses/.

Full license: [COPYING](COPYING)

Use this software only in accordance with applicable
laws and for systems and services you are authorized
to access.

---

<div align="center">

# ⚡ SPEEDY005

### OSCAM DEVELOPMENT

**Open Source. Community Driven. Built with Passion.**

[![GitHub](https://img.shields.io/badge/GitHub-speedy005-181717?style=for-the-badge&logo=github)](https://github.com/speedy005)
[![Follow](https://img.shields.io/github/followers/speedy005?style=for-the-badge&logo=github&label=Follow)](https://github.com/speedy005)

---

⭐ **If you like this project, consider giving it a star!** ⭐

**Made for the OSCam community.**

![Footer](https://capsule-render.vercel.app/api?type=waving&color=0:001020,50:005B96,100:00D9FF&height=100&section=footer)

</div>
