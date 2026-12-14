# Third-party notices

Kiffa itself is **proprietary software**, licensed to you under the End
User Licence Agreement in `EULA.md` — not under an open-source licence, and
this file grants nothing in Kiffa's own code. It uses, and in some builds
redistributes, other people's work under their own licences; those are listed
below, and each entry covers only that component.

## Shipped in this repository

### xterm.js (`web/vendor/xterm.js`, `addon-fit.js`, `xterm.css`) — MIT

```
Copyright (c) 2017-2019, The xterm.js authors (https://github.com/xtermjs/xterm.js)
Copyright (c) 2014-2016, SourceLair Private Company (https://www.sourcelair.com)
Copyright (c) 2012-2013, Christopher Jeffrey (https://github.com/chjj/)

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
THE SOFTWARE.
```

## Redistributed in the Windows installer (`scripts/export.sh`)

### Podman CLI (Windows remote client, `podman\`) — Apache-2.0

The Windows installer ships `podman.exe`, `gvproxy.exe` and
`win-sshproxy.exe` from Podman's `podman-remote-release-windows_amd64.zip`
(v6.2.0), plus Podman's `LICENSE` beside them. Podman is a separate program,
not linked into Kiffa; its source is at https://github.com/containers/podman.
The full Apache License 2.0 text is installed as `podman\LICENSE`.

### llama.cpp (Windows Vulkan build, `llama\`) — MIT

```
MIT License

Copyright (c) 2023-2026 The ggml authors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

The llama.cpp archive also carries `LICENSE-LLVM-OpenMP` for the OpenMP
runtime it includes; that file is installed alongside it.

### Python (embeddable distribution, `python\`) — PSF License

Its license is installed as `python\LICENSE.txt`.

### Python packages (`python\Lib\site-packages\`)

Each package's license is installed in its own `*.dist-info` folder. The
licenses, as declared by each package:

| Package | License |
|---|---|
| **sherpa-onnx** (+ `sherpa-onnx-core`, its native libraries) | **Apache-2.0** — replaced `piper-tts` (GPL-3.0) in 0.11.9; carries no espeak-ng |
| fastapi, pydantic, pydantic-core, anyio, h11, annotated-types, annotated-doc, typing-inspection, filelock, pathvalidate, pyyaml, ctranslate2, faster-whisper, onnxruntime | MIT |
| starlette, uvicorn, websockets, httpx, httpcore, idna, click, fsspec, pypdf, protobuf, av | BSD-3-Clause |
| numpy | BSD-3-Clause and others (see its dist-info) |
| python-multipart, huggingface-hub, hf-xet, opentelemetry-api, flatbuffers, tokenizers | Apache-2.0 |
| packaging | Apache-2.0 OR BSD-2-Clause |
| certifi | MPL-2.0 |
| tqdm | MPL-2.0 AND MIT |
| typing-extensions | PSF-2.0 |

`scripts/windows/requirements-windows.lock` lists the exact versions.

## Built into the Docker image (`Dockerfile`, stage `sd-build`)

### stable-diffusion.cpp (`/app/sd-cli`) — MIT

The local image engine behind the `generate_image` tool, built from source at
the revision pinned by `SD_CPP_REV`, with its bundled ggml (MIT, the ggml
authors). It is a separate program the app starts as a child process. Both
licence files are installed beside it as `/app/LICENSE-stable-diffusion.cpp`
and `/app/LICENSE-ggml-sd`. Source: https://github.com/leejet/stable-diffusion.cpp

```
MIT License

Copyright (c) 2023 leejet

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

### ffmpeg — GPL-2.0-or-later / LGPL build (separate program)

`Dockerfile` installs the distribution's `ffmpeg` package. The app runs it as
a child process to sample video frames and decode audio (`server/media.py`);
it is not linked into Kiffa. The build's own copyright and licence text is
in the image at `/usr/share/doc/ffmpeg/`. Source: https://ffmpeg.org/

### iptables — GPL-2.0 (separate program)

`Dockerfile` installs `iptables`. The container's network guard
(`server/netguard.py`) runs `iptables`/`ip6tables` as commands; it is not
linked into Kiffa. The package's copyright and licence text is in the
image at `/usr/share/doc/iptables/`. Source:
https://www.netfilter.org/projects/iptables/

### pciutils (`lspci`) — GPL-2.0 (separate program)

`Dockerfile` installs `pciutils`. `server/hardware.py` runs `lspci` to identify
the GPU, and `setup.sh` installs the host package when it is missing; it is
not linked into Kiffa. The package's copyright and licence text is in the
image at `/usr/share/doc/pciutils/`. Source:
https://mj.ucw.cz/sw/pciutils/

## Separate programs the app talks to over HTTP (not included)

### kiwix-serve (`ghcr.io/kiwix/kiwix-serve`, compose service `kiwix`) — GPL-3.0

The reader behind the `kiwix_search` tool and the *Kiwix Offline Knowledge*
plugin. It is a separate program, not linked into Kiffa: the app calls its
`/search` endpoint over HTTP with the standard library, and no part of it is
redistributed here or built into the image. It is GPL-3.0, which is why it
runs apart from this proprietary app. The
Docker stack runs the official image pinned by tag in `docker-compose.yml`; a
bare Windows, macOS or Linux install needs it installed separately. Source:
https://github.com/kiwix/kiwix-tools

### SearXNG (`searxng/searxng`, compose service `searxng`) — AGPL-3.0

The self-hosted metasearch behind the research role's web search. It is a
separate program in its own container, not linked into Kiffa: the app calls
its search API over HTTP on the internal compose network, and no part of it is
redistributed here or built into the app image. The compose file pins the
image tag so a release cannot silently change the API; SearXNG's own licence
and source are at https://github.com/searxng/searxng.

## Not included: AI models

No model weights are in this repository or in any build. Models are
downloaded by the person, from their publishers, and each comes with its own
license (for example the Qwen, Llama and Gemma licenses). Read the model's
own card before using it commercially.

The read-aloud voice is one of these downloads: Piper's
`en_US-libritts_r-medium` VITS voice, whose dataset is **LibriTTS-R (CC BY
4.0, OpenSLR 141)**, run by sherpa-onnx. The earlier `lessac`
voice was trained on Blizzard-2013 data licensed for research only, which is
why it is not the default.
