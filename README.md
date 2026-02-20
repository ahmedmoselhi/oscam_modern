# OSCam: Open Source Conditional Access Module

[![GitLab Last Commit](https://img.shields.io/gitlab/last-commit/11?gitlab_url=https%3A%2F%2Fgit.streamboard.tv&style=for-the-badge)](https://git.streamboard.tv/common/oscam/-/commits/master)
[![GitLab Tag](https://img.shields.io/gitlab/v/tag/11?gitlab_url=https%3A%2F%2Fgit.streamboard.tv&style=for-the-badge)](https://git.streamboard.tv/common/oscam/-/tags)
[![GitLab License](https://img.shields.io/gitlab/license/11?gitlab_url=https%3A%2F%2Fgit.streamboard.tv&style=for-the-badge)](https://git.streamboard.tv/common/oscam/-/blob/master/COPYING)

## Quick links

- [Releases](https://git.streamboard.tv/common/oscam/-/commits/master)
- [GitLab repository](https://git.streamboard.tv/common/oscam)
- [Wiki](https://git.streamboard.tv/common/oscam/-/wikis/home)
- [Issue tracker](https://git.streamboard.tv/common/oscam/-/issues)
- [Support forum](https://board.streamboard.tv/forum/)

## Releases

For the latest changes and release history, see the
[OSCam commits](https://git.streamboard.tv/common/oscam/-/commits/master) page.

## GitLab repository

Project page: [git.streamboard.tv/common/oscam](https://git.streamboard.tv/common/oscam)

## Building & Dependencies

For detailed information about building OSCam, cross-compilation for
different CPUs, required and optional dependencies, SSL support, hardware
modules, and platform-specific or distribution-specific notes, please
refer to the OSCam wiki:

- [Wiki Home](https://git.streamboard.tv/common/oscam/-/wikis/home)

## License

OSCam: Open Source CAM

Copyright (C) 2009-2026 OSCam developers

OSCam is based on the Streamboard mp-cardserver 0.9d by dukat and has been
extended and worked on by many more since then.

This program is free software: you can redistribute it and/or modify it under
the terms of the GNU General Public License as published by the Free Software
Foundation, either version 3 of the License, or (at your option) any later
version.

This program is distributed in the hope that it will be useful, but WITHOUT
ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS
FOR A PARTICULAR PURPOSE. See the GNU General Public License for more
details.

You should have received a copy of the GNU General Public License along with
this program. If not, see <https://www.gnu.org/licenses/>.

For the full text of the license, please see the
[COPYING](https://git.streamboard.tv/common/oscam/-/blob/master/COPYING)
file in the OSCam repository.

## Contributing

Contributions are welcome. If you want to help improve OSCam:

- Browse the existing [issues](https://git.streamboard.tv/common/oscam/-/issues)
  and open a new issue if you find a bug or have a feature request.
- Fork the [GitLab repository](https://git.streamboard.tv/common/oscam),
  create a topic branch, and submit a merge request.
- Check the [OSCam wiki](https://git.streamboard.tv/common/oscam/-/wikis/home)
  for additional project information and guidelines.

## Help and Support

- Man pages and configuration examples are available in the
  `Distribution/doc` directory of the source tree.
- For bug reports and feature requests, please use the
  [GitLab issue tracker](https://git.streamboard.tv/common/oscam/-/issues).
- For community help and general discussion (mainly German and English),
  visit the [support forum](https://board.streamboard.tv/forum/).
- For configuration guides, FAQs, and detailed documentation, see the
  [OSCam wiki](https://git.streamboard.tv/common/oscam/-/wikis/home).


Dependencies
============

OSCam-Emu by default do not depend on external libraries except when compilation
with SSL is requested. In that case openssl (libcrypto) library must be
installed.

OSCam-Emu supports building with the following external dependencies:
  - libcrypto (libssl) - 'make USE_LIBCRYPTO=1'
  - libusb             - 'make USE_LIBUSB=1'
  - PCSC               - 'make USE_PCSC=1'
  - SH4 STAPI support  - 'make USE_STAPI=1'
  - SH4 STAPI5 support - 'make USE_STAPI5=1'
  - Coolapi support    - 'make USE_COOLAPI=1'
  - AZBOX support      - 'make USE_AZBOX=1'

For STAPI support you need to download liboscam_stapi.a library and place
it in stapi directory under oscam/ root dir.

For STAPI5 support you need to download liboscam_stapi5.a library and place
it in stapi directory under oscam/ root dir.

For more information and examples on using the build system, run `make help`.


Help and Support
================

man pages and configuration examples are in Distribution/doc directory.

You may visit our GitHub system for tracking and filling bug reports.
   https://github.com/oscam-mirror/oscam-emu/issues/new

If you experience any problems with OSCam, feel free to post in our support
forum under (mainly German and English language) at:
   https://github.com/oscam-mirror/oscam-emu/discussions

Configuration wiki:
   https://wiki.streamboard.tv/wiki/OSCam/de/Config/oscam.conf

WebIf script integration example
================================

This repository now includes an example helper script at:

`Distribution/scripts/cccam_import_to_oscam.sh`

It can be used from OSCam WebIf Script page (`/script.html`) by setting
`httpscript` in `oscam.conf` to the directory where this script is deployed,
then running it from the dropdown.

The script fetches CCcam/Newcamd lines from several public pages, converts
those lines to OSCam `[reader]` entries, and writes the resulting server list
to common `oscam.server` target paths used by embedded images.

>>>>>>> 451c8cc1 (Add free cccam server generation script (enhanced from zoom panel))
