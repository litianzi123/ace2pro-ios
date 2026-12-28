# UniXNU-pja110 — OnePlus Ace 2 Pro (PJA110) iOS route skeleton

Board skeleton for the **iOS route**, derived on the PC from `repos/xigua`
(UniXNU-xigua, the PJA110 WIP), referenced against `repos/UniXNU-sheng` and
`repos/UniXNU-aston`. This is a **minimal reviewable bring-up skeleton**: no
board object here has run on PJA110 hardware. Nothing in `repos/` was modified;
all changes live under this directory.

- Target: OnePlus Ace 2 Pro **PJA110**, Qualcomm **SM8550-AB** (kalama), **Adreno 740**, **24 GiB** RAM, **UFS 4.0 1 TiB**.
- OS profile: iOS 27.0.1 (24A446). CPU 16 KiB pages + 4 KiB GPU hybrid.
- Source tags: **[06a]** live on-phone probe / bring-up fact; **[06d]** extracted from the stock oplus dtsi in `repos/oneplus-oss-pja110/mirror/`; **[06g]** stock kalama common dtsi / vendor data, pending real-device recheck; **[ref]** inherited from sheng/aston and not yet verified on PJA110; **[U]** placeholder, pending real device.

## Directory layout

```
UniXNU-pja110/
├── board.toml                      # board config, hardware facts, source tags
├── feeds.toml                      # SM8550 common source pin (inherited from xigua)
├── porting.toml                    # porting status / evidence record
├── proprietary-files.txt           # vendor firmware placeholders (no digests yet)
├── .gitignore
├── configs/
│   └── pja110_ios27_defconfig     # 16K pages, inherited xigua/sheng options
├── dts/
│   └── pja110.dts                  # ADT device-tree skeleton + touch/periph placeholders
├── package/
│   └── unixnu.toml                 # UEFI boot entries
├── docs/
│   └── ram-24gb-target.md         # 24 GiB RAM target: files to touch, UEFI note
├── oneios/
│   ├── host-pja110.toml            # OneiOS host profile draft
│   ├── host_device.rs.patch-note.md  # bridges TABLE row draft (not merged)
│   └── host.rs.patch-note.md       # tool mirror TABLE row draft
├── patches/                        # board patch series (empty until staged)
└── scripts/
    └── check-board.py              # host-side consistency check
```

## What was derived from xigua (change list)

The skeleton keeps the xigua/aston structure and component/archive lists; the
following fields are new or changed for PJA110:

| Path | Derived from | Change vs xigua |
| --- | --- | --- |
| `board.toml` | `repos/xigua/board.toml` | `name` pja110 (was aston), `description` PJA110 24 GiB/UFS4.0 1 TiB; `payload.dram_size` = `0x600000000` (24 GiB); touch/panel/WCN7850/PMIC/charger/gauge/audio/hall/haptics/NFC/IR/camera facts in the header comment; `device_tree` → `dts/pja110.dts`; defconfig `pja110_ios27_defconfig`; `[package.defconfig]` remapped. Component list and `archives` kept as inherited. |
| `configs/pja110_ios27_defconfig` | `sheng/sheng_ipados27_defconfig` + `xigua/aston_ios27_defconfig` | Renamed; `CONFIG_XNU_ARM64_16K_PAGES=y` kept; Data-volume UUID kept as reference placeholder. |
| `dts/pja110.dts` | `xigua/dts/aston.dts` + `sheng/dts/sheng.dts` | model/compatible `oneplus,pja110`; WCN7850 wlan/bt; S3910 touch parameters from the 06d dtsi as commented placeholder; peripheral placeholders listed; RAM node marked 24 GiB live-FDT placeholder. |
| `feeds.toml` | `xigua/feeds.toml` | Same SM8550 commit pin, comment re-tagged for PJA110. |
| `package/unixnu.toml` | `xigua/package/unixnu.toml` | Entry title → pja110 diagnostics; preflight path unchanged. |
| `porting.toml` | `xigua/porting.toml` | Fresh skeleton area: configuration status `skeleton`, evidence pointers to the two stock dtsi files. |
| `proprietary-files.txt` | `xigua/proprietary-files.txt` | No digests recorded; listed expected touch/GPU/WCN firmware pending on-phone pull. |
| `oneios/host-pja110.toml` | `profiles/host-galaxy-s23-sm8550.toml` | New SM8550/kalama profile: 24 GiB, 1240x2772@120, Adreno 740, PJA110 model; unused/peripheral fields marked [U]. |
| `oneios/host_device.rs.patch-note.md`, `oneios/host.rs.patch-note.md` | bridges `TABLE` / tool mirror | Draft rows only; not merged into the OneiOS checkout. |
| `docs/ram-24gb-target.md` | sheng `package.sh`/`package.yml` RAM scheme | 24 GiB target change list across workflow, package script, UEFI MemoryMapLib and board config. |

## Hardware facts filled in (with source)

| Block | Value | Source |
| --- | --- | --- |
| SoC / GPU | SM8550-AB (kalama), Adreno 740 | [06a] |
| RAM / storage | 24 GiB, UFS 4.0 1 TiB | [06a] |
| Panel | AA536-P-3-A0001, 1240×2772, 120 Hz, DSC 1.1, cmd mode | [06a] |
| Touch | Synaptics S3910 TouchComm v2, SPI QUP1 SE4 @19 MHz; IRQ gpio25, reset gpio24, AVDD gpio10; fw AA536, 16×36, panel coords 19840×44352 | [06d] |
| WLAN/BT | WCN7850 (kiwi), PCIe 0000:01:00.0 + UART | [06a] |
| PMIC | pm8550 / pm8550b / pm8550vs / pm8550ve_f / pmk8550 / pm8010 | [06g] |
| Charger | SC8517 master SE12 @0x69 irq gpio9; SC2201 UFCS SE5 @0x72; TPS6128xD hub i2c2 @0x75 | [06d] |
| Gauge | TI BQ27541, SE8 @0x55 | [06d] |
| Audio | WCD938x + 2× NXP tfa98xx @0x34/@0x35, I2C SE6, reset gpio50/173 | [06a] |
| Hall | dual MXM1120: up @0x0D irq gpio14, down @0x0C irq gpio17, I2C SE9 | [06d] |
| Haptics | luxun LRA on PM8550B hv-haptics (lra-period 7692 µs, vmax 1720 mV) | [06d] |
| NFC | STMicro SN110T | [06a] |
| IR | kookong, SPI SE11 | [06a] |
| Cameras | main csiphy2 / ultrawide csiphy4 / tele csiphy3 / front csiphy1; OIS bu63169 | [06a] |

## Pending real-device items (do not flash until confirmed)

1. **GPT / partition layout** — `[userdata]` `first_lba`/`last_lba` are aston placeholders; dump the live PJA110 GPT and confirm the `unixnu` tail before carving. No block write until then.
2. **Memory map (24 GiB)** — upper bank base/size and every no-map reservation (ADSP, modem, SLPI, GPU/GMU, splash) from the live ABL FDT `/memory/reg`; final `owned_memory_size`, excluded ranges and `kern.maxvnodes`. See `docs/ram-24gb-target.md`.
3. **Touch device-tree node** — S3910 parameters are commented placeholders; wire the real SE4 SPI node and pin group against the stock kalama dtsi.
4. **Peripheral nodes** — charger/gauge/audio/hall/haptics/NFC/IR/camera device-tree nodes still to be extracted from the stock kalama common dtsi and matched to on-phone probes.
5. **Firmware** — pull and pin S3910 fw AA536, Adreno 740 ZAP/GMU/SQE, WCN7850 Wi-Fi/BT firmware; record SHA-256 in `proprietary-files.txt`.
6. **OneiOS identity** — read `ro.product.model`, `ro.product.device`; fill the `host-pja110.toml` and the two draft TABLE rows; merge bridges row + tool mirror in one commit.
7. **UEFI** — stage `uefi-pja110Pkg` (or fork of uefi-sheng) and add the 24 GiB MemoryMapLib target; no UEFI source is present locally, so no line numbers are claimed.
8. **Data seed** — `XNU_OWNER_DATA_VOLUME_UUID` and the Data seed are reference placeholders; make the PJA110 Data seed on macOS and re-pin.

## Host-side checks (runs on Windows / Linux, no device)

Run from this directory:

```powershell
python scripts/check-board.py
```

What it does: parses every TOML, verifies `board.name/soc`, 24 GiB `dram_size`,
defconfig/dts existence, 16K-page defconfig, WCN7850 dts node, and the profile's
24 GiB / 1240×2772@120 / Adreno 740 / PJA110 fields, plus board↔profile soc match.

### Run 2026-12-28 (this skeleton)

Result: **21/21 checks passed, 0 red, 2 yellow.**

- GREEN: 5 TOML parses; `board.name=pja110`; `board.soc=SM8550`; `kit=sheng`; `dram_size=0x600000000` (24 GiB); defconfig file exists; dts source exists; 16K pages; dts WCN7850 node; profile mem 24 GiB; panel 1240×2772; 120 Hz; Adreno 740; models PJA110; board↔profile soc match.
- YELLOW: `owned_memory_size` 6 GiB placeholder pending live map; dts memory node marked 24 GiB live-FDT placeholder.
- RED: none.

Keyword presence (`Select-String` over board.toml / dts / profile / ram doc):
S3910, AA536, WCN7850, 24 GiB, BQ27541, SC8517, tfa98xx, SN110T, kookong,
bu63169, csiphy, MXM1120, luxun, 1240, 2772, 120 — all present (hits ≥3 each).

## Safety notes

- No `adb` write / flash / fastboot operation is performed or implied by this skeleton.
- Original checkouts under `repos/` are untouched; this directory is the only output.
- UEFI source, firmware blobs and macOS kernel compile are out of scope for this host-side pass.
