# OneiOS host_device.rs row — PJA110 (draft, do not merge yet)

Source of truth: `repos/OneiOS/runtime/bridges/hw/host_device.rs` (`TABLE`).
The row below is a **profile-only draft** kept here for review; it has NOT been
added to the OneiOS checkout. `takeover: false`, minimal config, pending a real
PJA110 bridge session. When a phone is booted against the bridge, copy the row
into `TABLE` (same position rule as the other SM8550/kalama rows), mirror it in
`tools/oneios-tool/crates/oneios-phone/src/host.rs` (see host.rs.patch-note.md),
and keep `profiles/host-pja110.toml` in lockstep.

## Facts to fill from the phone before merge

- `models`: confirm `ro.product.model` prefix (PJA110 vs PJA110xxx).
- `devices`: read `ro.product.device` (the kalama codename for Ace 2 Pro).
- `config`: drop the placeholder panel fallback once the real panel mode and
  input evdev node are read; enable takeover only after an iKernel takeover boot
  is verified on the unit.

## Draft row

```rust
// OnePlus Ace 2 Pro (PJA110, SM8550-AB / Adreno 740). Profile-only draft; not
// phone-booted, takeover: false. SM8550/kalama, 24 GiB, UFS4.0 1 TiB,
// panel AA536 1240x2772@120 DSC1.1, touch Synaptics S3910.
HostDevice {
    name: "oneplus-ace2-pro",
    label: "OnePlus Ace 2 Pro (PJA110, SM8550)",
    models: &["PJA110"],
    devices: &[],                       // [U] ro.product.device pending
    socs: &["SM8550"],
    platforms: &["kalama"],
    config: &[
        "panel-fallback=1240x2772@120",
        "hw-backend-fallback=1",
        // No takeover, no clock/thermal caps until a real boot is observed.
    ],
    env: &[],
    takeover: false,
},
```

## Match order note

`TABLE` matches model, then codename, then (for incomplete identities) SoC,
`soc0`, platform and device tree. The empty `devices` list is fine for a draft;
do not rely on a loose SoC-only match while the row is still unlisted.
