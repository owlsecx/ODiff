<h1 align="center">🦉 ODiff</h1>

<p align="center"><b>Crypto Diff &amp; Comparison Tool</b><br/>
hashes · keys · certs · binary files · encoded data · byte/bit/char diff · entropy · timing-safe compare</p>

<p align="center">
  <img src="https://img.shields.io/badge/Platform-Linux-0a0a0a?style=flat-square&labelColor=b30000" alt="Platform Linux"/>
  <img src="https://img.shields.io/badge/Category-OForensics-0a0a0a?style=flat-square&labelColor=b30000" alt="Category OForensics"/>
  <img src="https://img.shields.io/badge/License-GPL--3.0--only-0a0a0a?style=flat-square&labelColor=b30000" alt="License GPL-3.0-only"/>
  <img src="https://img.shields.io/badge/Python-3.8%2B-0a0a0a?style=flat-square&labelColor=b30000" alt="Python 3.8+"/>
  <img src="https://img.shields.io/badge/OwlSec-Toolkit-0a0a0a?style=flat-square&labelColor=b30000" alt="OwlSec Toolkit"/>
  <img src="https://img.shields.io/badge/Version-1.0-0a0a0a?style=flat-square&labelColor=b30000" alt="Version 1.0"/>
</p>

<p align="center">
  <a href="https://github.com/owlsecx/ODiff/releases/tag/v1.0"><b>⬇️ Download v1.0</b></a> ·
  <a href="https://owlsec.org"><b>owlsec.org</b></a>
</p>

---

> ⚠️ **AUTHORISED USE ONLY** — For verification and forensic comparison. Unauthorised use is illegal.

## 📌 Overview

> 🔓 Fully open source (GNU GPL-3.0) · pure Python standard library · zero external dependencies.

ODiff compares hashes, keys, certificates, binary files and encoded data and
highlights how they differ — at the byte, bit and character level. It does a
timing-safe equality check, computes Hamming and Levenshtein distance, Shannon
entropy and a similarity score, and renders hex dumps, a byte-diff table, a bit
heatmap and a multi-hash comparison table. Input is auto-detected (hex / base64 /
raw / file), and results export to a structured JSON report.

## 💭 Why I built this

"Are these two the same?" is a surprisingly deep question for crypto material — a
naive `==` leaks timing, and "different" isn't useful without *how* different.
I wanted one tool that answers it properly: constant-time equality, a bit-level
diff with a heatmap, entropy and distance metrics, and a hash table across
algorithms — so I can eyeball a tampered cert or a flipped bit and export the
evidence.

## ✨ Features

- **Compare** hashes, files, text / keys, directories (recursive)
- **Byte / bit / char diff** with a diff table and a **bit heatmap**
- **Timing-safe equality** (`hmac.compare_digest`)
- **Metrics** — Hamming distance, Levenshtein distance, similarity score
- **Entropy** (Shannon) and byte-frequency analysis, with an entropy bar
- **Multi-hash** table (MD5 / SHA family / BLAKE2 / …) side by side
- **Single-value inspect** — type detection, hex dump, hashes
- **Auto-detect** input encoding (hex / base64 / raw / file path)
- **JSON report** export, CLI diff mode (`--cli a b [--json] [--save]`)
- Interactive menu-driven TUI and a non-interactive CLI

## ⚙️ Requirements

- **Linux**
- Prebuilt binary: nothing else needed
- From source: Python 3.8+, standard library only

## 📥 Install

```bash
git clone https://github.com/owlsecx/ODiff.git
cd ODiff
pip install .          # installs the `ODiff` command
# or: python3 -m odiff
```

## 🚀 Usage

```bash
ODiff                                   # interactive menu
ODiff --cli fileA fileB                 # compare two files
ODiff --cli fileA fileB --json          # JSON report to stdout
ODiff --cli fileA fileB --save          # write a JSON report
ODiff --no-color | --version
```

## 🗂️ Project layout

A Python package (`odiff/`): `identity_constants`, `colour_design_system`,
`config`, `banner`, `spinner`, `input_helpers`, `crypto_engine`,
`render_engine`, `report_writer`, the action modules (`action_hashes`,
`action_files`, `action_text`, `action_multi_hash`, `action_byte_analysis`,
`action_inspect`, `action_diff_cli`, `action_dirs`), `help_screen`, `main_menu`,
`arg_parser` and `entry_point`.

## 🤝 Feedback and security

Report suspected vulnerabilities privately to **team@owlsec.org**. See the [security policy](https://github.com/owlsecx/owl-os/blob/main/SECURITY.md).

For non-security bugs and suggestions, [open an issue](https://github.com/owlsecx/ODiff/issues).

See [TRUST.md](https://github.com/owlsecx/owl-os/blob/main/TRUST.md) for release verification and licensing information.

## 📦 Part of OwlSec Toolkit

This tool is part of the [OwlSec collection](https://github.com/owlsecx/owl-os#tools) of 313 open-source tools. [Owl OS 1.0 Security Core](https://owlsec.org) includes 275+ original tools and 100+ industry-standard tools.

## ©️ License

© 2026 Khaled.s.Haddad / Owlsec LLC — [GNU General Public License v3.0 only](LICENSE) (SPDX: `GPL-3.0-only`).
