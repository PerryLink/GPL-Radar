# NOTICE — bundled GPL-Radar fingerprint database

The files under `src/gpl_radar/data/` are a fingerprint database generated from
the Linux Kernel v5.4 source tree, restricted to the files listed in
`scripts/kernel_files.txt`.

- Upstream source: https://github.com/torvalds/linux/tree/v5.4
- Upstream licence: GNU General Public License version 2 (GPL-2.0); see
  `src/gpl_radar/data/COPYING`.
- Generation recipe: `scripts/generate_db.py` (included in this repository).
- Contents: structural token hashes and source file/line metadata only. No
  Linux Kernel source code is included.

The Python tooling and documentation in this repository are licensed under the
Apache License 2.0 (see `LICENSE`). The database is accompanied by GPL-2.0 terms
because it is derived from the GPL-2.0 Linux Kernel source. Review the GPL-2.0
obligations before redistributing this repository or a built package as a whole.
