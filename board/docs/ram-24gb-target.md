# 24 GiB RAM target for PJA110

## 2026-12-29 00:55 CST 更新（24GB SKU 已确认）

- 用户确认本机为 **24GB RAM 版**。手机只读 adb 实测（ColorOS 16.0.5.1301）：
  - `getprop ro.oplus.memory.size` = `24`
  - `/proc/meminfo` MemTotal = `23645824 kB`（22.55 GiB 可用，24 GB 公称）
  - `/proc/zoneinfo` Node 0 / zone Normal：`start_pfn = 0x80000`（0x80000000）、
    `spanned = 14155776` 页（54 GiB 跨度，含空洞）、`present = 6189984` 页（23.61 GiB）
- UniXNU 上游核心 **没有** `ram=` 参数；`ram=all/8gb/12gb/16gb` 是 sheng 板级
  `package.yml`/`package.sh` 的 UEFI 内存图分档（`SHENG_RAM_GB` → EDK2 `-D`），
  内存规格由三处决定：UEFI memory map + `[payload] dram_size` + `[payload.adt] owned_memory_size`
  （+ DT `/memory/reg`）。24 GiB 档上游没有现成实现。
- 本轮已改：
  - `dts/pja110.dts` `memory@80000000` reg 由 2 GiB 占位 `<0 0x80000000 0 0x80000000>`
    改为 24 GiB：`<0x0 0x80000000 0x6 0x00000000>`（0x80000000 起 24 GiB；仍标 [U]，
    以 live ABL FDT `/memory/reg` 为准）。
  - `board.toml` 的 `dram_size = 0x600000000` 已对上 24 GiB；
    `owned_memory_size = 0x180000000`（6 GiB）仍是占位，等 UEFI 内存图出来后重定。
- 仍缺：PJA110 Mu-Silicium UEFI 的 24 GiB memory map（`pja110Pkg` 未建，上游
  `astonPkg` 只有 8/12/16 GiB 档且 `SHENG_RAM_GB` 是 sheng 专名）；`kern.maxvnodes`
  需按最终 owned window 重算。详见 `D:\Ace2Pro_iOS\docs\15-引导安装包与验收目标-20261229.md`。

PJA110 ships 24 GiB RAM (measured [06a]). The reference kalama boards (sheng,
aston) only define 8/12/16 GiB UEFI memory-map targets. This note lists every
place the 24 GiB target has to be wired, mirroring the sheng scheme, and marks
what is local-only placeholder versus what needs the UEFI tree / real device.

> Local tree has **no UEFI / Mu-Silicium source checkout** for pja110 (the
> sheng UEFI under `repos/UniXNU-sheng/firmware/` is empty here). File paths
> below that live in the UEFI tree are given by role and upstream sheng path;
> line numbers are NOT claimed until that tree is checked out.

## How the reference RAM target works (sheng)

Traced in this checkout:

1. **Workflow input** — `repos/UniXNU-sheng/.github/workflows/package.yml`
   (and `macos-lab.yml`): `ram` choice, `options: ["all", "8gb", "12gb", "16gb"]`,
   default `all`; passed to the package step as `RAM_TARGET`.
2. **Package script** — `repos/UniXNU-sheng/scripts/package.sh`:
   - `case "$RAM_RAW"` maps the label to `RAM_TARGETS=(8 12 16)` (all) or one
     of `(8)` / `(12)` / `(16)`; `PRIMARY_RAM_GB` is the first target.
   - `export SHENG_RAM_GB="$PRIMARY_RAM_GB"` and
     `export UNIXNU_FIRMWARE_DEFINES="...SHENG_RAM_GB=${RAM_GB}"`, which reach
     the EDK2 build as a `-D SHENG_RAM_GB=N` define.
   - For every target after the first it rebuilds the UEFI image and writes
     `boot-<N>gb.img`.
3. **UEFI memory map** — in the uefi-sheng checkout:
   `Platforms/Xiaomi/shengPkg/Library/MemoryMapLib/MemoryMapLib.c`
   (`gMemoryDescriptor[]` static region table), `MemoryMapLib.inf`, and
   `ShengMemoryMap.h`. The 12/16 GiB splits live on the `local/sheng-12g-memory-map`
   branch; the UEFI selects the descriptor table by `SHENG_RAM_GB`.
4. **Live ABL FDT** — on the 12/16 GiB units the physical memory ranges are
   taken from the live ABL hand-off FDT (`/memory/reg`), not a hard-coded UEFI
   table; the UEFI maps the holes/reservations and hands DarwinBoot the free
   ranges (`owned_memory_size`, `owned_memory_excluded_ranges` in `[payload.adt]`).

## Changes for the 24 GiB PJA110 target

### A. Board config (this checkout — done as placeholder)

| File | Field | Value / note |
| --- | --- | --- |
| `board.toml` `[payload]` | `dram_size` | `0x600000000` (24 GiB = 24·1024³). Placeholder; runtime value follows the live ABL FDT `/memory/reg`. |
| `board.toml` `[payload.adt]` | `owned_memory_size` | `0x180000000` (6 GiB window) placeholder. Re-derive once the 24 GiB free-range table is measured. |
| `board.toml` `[payload.adt]` | `owned_memory_excluded_ranges` / `owned_memory_outside_ranges` | Not set yet; add once the UEFI reports the 24 GiB reservations (ADSP, modem, splash, GPU/GMU carve-outs). |
| `board.toml` `[device_tree]` → `dts/pja110.dts` | `memory@80000000` `reg` | Kept at the reference 2 GiB window so the ADT builds; the real 24 GiB ranges come from the live FDT at boot. |
| `board.toml` `[adt.defaults.u32]` | `kern.maxvnodes` | 78848 placeholder; re-tune to the 24 GiB owned window after measure. |

### B. Workflow `ram` choice (when the board workflow is copied)

In the pja110 `.github/workflows/package.yml` (mirror sheng `package.yml`):

- `ram` options: add `"24gb"`, and extend the `all` list to `(8 12 16 24)` once
  the other sizes are known to boot on this unit. PJA110 is a 24 GiB unit only;
  the 8/12/16 entries are inherited reference labels and are not expected to
  match this hardware.

### C. Package script (when `scripts/package.sh` is copied to this board)

Mirror the sheng `case` in `package.sh`:

- Add a `24|24gb|24GB)` arm: `RAM_LABEL="24gb"`, `RAM_TARGETS=(24)`.
- Add `"24"` to the `all|ALL)` list: `RAM_TARGETS=(8 12 16 24)` (or
  `(24)` only if the other tiers are dropped for this board).
- Keep `export SHENG_RAM_GB="$PRIMARY_RAM_GB"` and the
  `UNIXNU_FIRMWARE_DEFINES=...SHENG_RAM_GB=N` line; the per-target rebuild loop
  already names `boot-<N>gb.img`, so `boot-24gb.img` falls out for free.
- The board-local env var can be renamed `PJA110_RAM_GB` instead of
  `SHENG_RAM_GB` if the UEFI define is renamed; keep the package script and the
  UEFI define in lockstep.

### D. UEFI memory map (needs the UEFI checkout — not in this tree)

When `uefi-pja110Pkg` (or a fork of uefi-sheng) is staged:

1. **MemoryMapLib** (`Platforms/OnePlus/pja110Pkg/Library/MemoryMapLib/`, role
   matches sheng `MemoryMapLib.c`/`.inf`/`ShengMemoryMap.h`):
   - Add the 24 GiB descriptor split to the table selected by the RAM define,
     OR prefer the live ABL FDT path (read `/memory/reg`) so the UEFI does not
     hard-code physical banks. 24 GiB kalama may bank above the 16 GiB line;
     confirm the upper bank base/size from the live FDT rather than guessing.
   - List every no-map reservation that must stay out of the conventional pool:
     splash `0xb8000000 + 0x2b00000`, ADSP region, modem/SLPI, GPU/GMU and
     any secure carve-out. Cross-check against the stock PJA110 dtsi reserved
     memory nodes.
2. **FDT hand-off**: verify the UEFI forwards the ABL `/memory/reg` to
   DarwinBoot so XNU's ADT `dram-base`/`dram-size` and the free-range table
   match the 24 GiB unit.
3. **Owned window**: confirm the 6 GiB `owned_memory_size` window first-fits
   inside a reported free fragment on the 24 GiB map; on sheng the window must
   not be shrunk below ~925 MiB or it falls outside the ADT dram-base.

### E. Host-side sanity (no device needed)

- Parse `board.toml` and confirm `dram_size` is `0x600000000` and the defconfig
  still sets `CONFIG_XNU_ARM64_16K_PAGES=y`.
- Cross-check that no script still asserts the 8/12/16-only RAM label for this
  board; the 24gb label must be accepted by both the workflow choice and
  `package.sh`.

## Open questions for the real device

- Upper memory bank base/size for the 24 GiB part (live ABL FDT `/memory/reg`).
- Exact reserved/no-map regions on this PJA110 unit (stock dtsi + on-phone
  `/proc/meminfo`, reserved-memory).
- Whether the 8/12/16 labels are kept as reference-only or dropped to 24gb only.
- Final `owned_memory_size`, excluded ranges and `kern.maxvnodes` after the
  first real map is measured.
