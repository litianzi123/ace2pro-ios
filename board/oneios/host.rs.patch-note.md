# OneiOS host.rs mirror row — PJA110 (draft)

`repos/OneiOS/tools/oneios-tool/crates/oneios-phone/src/host.rs` `TABLE` mirrors
the bridges row (`runtime/bridges/hw/host_device.rs`) field-for-field; the test
`table_matches_the_bridges` fails if the two differ. When the bridges row lands
(see host_device.rs.patch-note.md), add the same entry here in the same commit.

The mirror uses the same `HostDevice { name, label, models, devices, socs,
platforms, config, env, takeover }` shape. Draft mirror entry:

```rust
HostDevice {
    name: "oneplus-ace2-pro",
    label: "OnePlus Ace 2 Pro (PJA110, SM8550)",
    models: &["PJA110"],
    devices: &[],
    socs: &["SM8550"],
    platforms: &["kalama"],
    config: &[
        "panel-fallback=1240x2772@120",
        "hw-backend-fallback=1",
    ],
    env: &[],
    takeover: false,
},
```

Run the OneiOS tool's mirror test after adding both rows so
`table_matches_the_bridges` stays green.
