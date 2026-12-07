# Kestrel-7 Station Notes

A short field log for the *ridge* station. Sample text for **theme** testing.

## Setup

Install the receiver driver, then run `kestrel init --band VHF`.
Configuration lives in `station.yaml`.

```bash
kestrel start --receiver vhf-north --log-level debug
```

### Calibration

1. Point the array north.
2. Run the sweep for about ten minutes.
3. Record the offset.

Checklist:

- Check the antenna cable
- Verify *gain* setting
- Confirm **threshold** is -70 dBm

## Alarms

> **Note:** Readings below the noise floor (-97.5 dBm) are discarded.
> See the [calibration guide](https://example.com/docs/calibration) for details.

Alarms escalate after `escalate_after_s` seconds. The pager channel is used
only outside quiet hours, which are set in the station config.

![Antenna array photo](https://example.com/img/antenna.png)

| Band | Frequency (MHz) | Threshold (dBm) |
|:-----|----------------:|----------------:|
| VHF  | 145.500         | -70.0           |
| UHF  | 433.920         | -88.0           |

---

Last reviewed by the ops team on 2026-12-01.
Next review is scheduled after the summer field trial.
