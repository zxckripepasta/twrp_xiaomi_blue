# TWRP 3.7.1_12 for Xiaomi Redmi A3 (`blue` / `blue_global`) — Android 15

> [!WARNING]
> **DISCLAIMER / ОТКАЗ ОТ ОТВЕТСТВЕННОСТИ**
>
> **EN:** This project is an **unofficial, experimental** TWRP port provided **"AS IS" without warranty of any kind**. Flashing custom recovery images carries a risk of bootloops, data loss, soft-bricks, or hard-bricks. The authors and contributors are **not responsible** for any damage to your device, lost data, voided warranty, or any other consequences. **Make backups of your data and stock `vendor_boot.img` before flashing. Proceed strictly at your own risk.**
>
> **RU:** Это **неофициальный, экспериментальный** порт TWRP, который предоставляется **«КАК ЕСТЬ», без каких-либо гарантий**. Прошивка сторонних образов recovery связана с риском бутлупа, потери данных и превращения устройства в «кирпич». Авторы и участники проекта **не несут никакой ответственности** за повреждение устройства, потерю данных, утрату гарантии или любые другие последствия. **Перед прошивкой обязательно сохраните свои данные и стоковый `vendor_boot.img`. Всё делается исключительно на ваш страх и риск.**

---

## Compatibility / Совместимость

| Parameter | Tested Value |
| --- | --- |
| **Device** | Xiaomi Redmi A3 (`blue` / `blue_global`) |
| **SoC** | MediaTek MT6765 (Helio G36) |
| **Base Firmware** | Android 15 `V816.0.10.0.VGRMIXM_15.0` (GKI 2.0 `6.6.58-android15-8`) |
| **Userspace ABI** | `arm32_binder64` (`armeabi-v7a`, 64-bit binder) |
| **Display** | `720x1650`, 320 dpi, DRM (`/dev/dri/card0`, no fbdev) |
| **Touchscreen (tested)** | FocalTech FT8057P (`ft8057p_spi.ko` + `focaltech_ts_fw_BOE.bin`, `spi3.0`) |
| **Other panel batches** | Untested — `nt36525_spi.ko` and `icnl9916_spi.ko` + firmware are included in this repo |
| **Install Target** | `vendor_boot_a` / `vendor_boot_b` (`header v4`, **Fragment[1] `recovery`**) |
| **Magisk compatibility** | Verified with **Magisk 31.1** in `vendor_boot` `Fragment[2]` (`init_boot`) |

> [!IMPORTANT]
> - **Android 15 (`V816.0.10.0.VGRMIXM`) only** — do **not** flash a prebuilt `vendor_boot` image from a different firmware version / Android 14 / Android 16 without repacking `Fragment[1]` onto **your own** matching `vendor_boot.img`.
> - **Never flash or modify `lk`, `preloader`, `seccfg`, or `proinfo`.** They are intentionally excluded from `twrp.flags`.
> - Unlocked bootloader (and disabled verification in `vbmeta`, if using modified images) is required.

---

## Status / Что работает (v0.1-MVP)

### Works / Работает
- Automatic boot into TWRP 3.7.1_12 UI (`reboot recovery`)
- Display (`720x1650`, DRM, correct colors, brightness control, scaling)
- Touchscreen (`ft8057p_spi` + `lct_tp` + `mt6357-accdet`, firmware ECC OK)
- Dynamic / logical partitions in `super` (`system`, `system_ext`, `vendor`, `product`, `vendor_dlkm`, `odm_dlkm`, `system_dlkm`)
- Correct `/metadata` mapping (`/dev/block/by-name/md_udc`, `mmcblk0p9`)
- Backup & image flashing partitions (`boot`, `vendor_boot`, `dtbo`, `vbmeta*`, `super`, `nvram`, `nvdata`, `persist`, `proinfo`, etc.)
- Root ADB (`recovery`, `u:r:su:s0`), `toolbox` (`getprop`, `setprop`, etc.)
- Coexistence with **Magisk 31.1** in `Fragment[2]` (`magiskinit` aborts cleanly in recovery mode and hands off to TWRP; normal Android boot retains root and user data)

### Known Issues / Пока не работает
- **No Android 15 FBE `/data` decryption yet** (`aes-256-xts:aes-256-cts:v2`, `mitee` KeyMint SDK 35). Internal storage stays unmounted/encrypted — **do NOT format `/data` unless you intend to wipe everything**. Use **microSD**, **USB OTG**, or **ADB** (`adb push`/`pull`/`sideload`).
- **MTP** is not wired up yet (use ADB).
- **v0.1-MVP binary trims:** `fastbootd`, `e2fsck`/`mke2fs`/`fsck.f2fs`/`make_f2fs`, `bash`, `nano`, `ntfs-3g`, `exfat` tools were temporarily trimmed to stay near stock ramdisk size (`24.02 MB` vs stock `23.80 MB`).
- **Cosmetic (v0.1-MVP binary, fixed in source commit `2110f4b` for next CI rebuild):**
  - Top status bar slightly overlapped by the waterdrop notch (`TW_Y_OFFSET := 64`, `TW_H_OFFSET := -64` added in source).
  - `CPU: 429484029 °C` (`thermal_zone0` reports `-127000`; `TW_CUSTOM_CPU_TEMP_PATH` updated to `/sys/class/thermal/thermal_zone6/temp` in source).
  - `Battery: 100%+` (`health-hal` is not started in MVP).
- **Note on the latest CI workflow:** commit `2110f4b`+ adds the `mmap64()` and `init.rc` patches directly into GitHub Actions, but a fresh CI rebuild after that commit has not been re-run yet.

---

## Key Technical Fix (Why TWRP 12.1 crashed on GKI 6.6)

On Xiaomi Redmi A3 Android 15:
- Userspace is **32-bit ARM (`armeabi-v7a`)**, while the GKI 2.0 kernel (`6.6.58`) is **64-bit**.
- `DRM_IOCTL_MODE_MAP_DUMB` returns a **64-bit `offset`**.
- Unpatched 32-bit `libminuitwrp.so` called `mmap()` (32-bit `off_t`), truncating the upper 32 bits and aborting with `mmap() failed`.
- Calling **`mmap64()`** with the full 64-bit `map_dumb.offset` fixes DRM rendering cleanly.

Additional `vendor_boot` v4 notes:
- `Fragment[0]` (`PLATFORM`, `''`): 149 stock A15 `.ko` modules + `modules.load.recovery` (**keep intact**)
- `Fragment[1]` (`RECOVERY`, `'recovery'`): TWRP ramdisk (LZ4 legacy `02214c18`) (**replace this fragment only**)
- `Fragment[2]` (`PLATFORM`, `'init_boot'`): stock `init_boot` or Magisk-patched `init_boot` (**keep intact**)
- On stock A15, `/dev/block/platform/bootdevice` does not exist — wait on `/dev/block/by-name/super`.
- Do not write `cmode 2` to `/sys/class/udc/musb-hdrc/device/cmode` during recovery bringup; stock works on `cable_mode=1`.

---

## Installation / Инструкция по установке

### Option A (Recommended / Рекомендуется): Repack onto **your own** `vendor_boot.img`
This preserves **your** exact firmware modules (`Fragment[0]`) and **your** root (`Fragment[2]`, stock or Magisk).

1. Download **`twrp-3.7.1_12-blue-a15-v0.1-mvp-ramdisk-recovery.cpio.lz4`** (from Releases) or build it via GitHub Actions.
2. Back up your current working `vendor_boot_a` (e.g., `vendor_boot_backup.img`).
3. Repack `Fragment[1]` using [`tools/repack_vendor_boot.py`](tools/repack_vendor_boot.py):
   ```powershell
   python tools/repack_vendor_boot.py `
     --base "path\to\your_vendor_boot_backup.img" `
     --recovery-lz4 "path\to\twrp-3.7.1_12-blue-a15-v0.1-mvp-ramdisk-recovery.cpio.lz4" `
     --out "path\to\vendor_boot_twrp.img"
   ```
   The script keeps `Fragment[0]`, `Fragment[2]`, and `DTB` byte-for-byte intact and verifies the 64 MiB limit.
4. Check your active slot (`a` or `b`) and flash to **that** slot:
   ```powershell
   adb reboot bootloader
   fastboot getvar current-slot
   # Replace _a with _b if your current-slot is b:
   fastboot flash vendor_boot_a "path\to\vendor_boot_twrp.img"
   fastboot reboot recovery
   ```

### Option B: Ready image for **stock** `V816.0.10.0.VGRMIXM` (no Magisk)
> **Warning:** Use `vendor_boot-twrp-3.7.1_12-blue-a15-V816.0.10.0-v0.1-mvp.img` **only** if you are on exact stock `V816.0.10.0.VGRMIXM_15.0` and do **not** need Magisk in `vendor_boot`. If you already have Magisk patched into `vendor_boot`, use **Option A** so you keep root!

*(Note: hardware testing was performed with the exact same `Fragment[1]` alongside Magisk 31.1 `Fragment[2]` as well as standalone 2-fragment mode. The stock-`init_boot` 3-fragment image uses byte-exact stock `V816.0.10.0.VGRMIXM` `Fragment[0]` + `Fragment[2]`.)*

```powershell
adb reboot bootloader
fastboot flash vendor_boot_a vendor_boot-twrp-3.7.1_12-blue-a15-V816.0.10.0-v0.1-mvp.img
fastboot reboot recovery
```

### Rollback / Откат на сток или Magisk
If anything goes wrong, flash your backed-up `vendor_boot_backup.img` (user data is not touched):
```powershell
fastboot flash vendor_boot_a "path\to\vendor_boot_backup.img"
fastboot reboot
```
*(If `fastboot` is unreachable while stuck on the boot logo, MediaTek MT6765 BROM restore of `vendor_boot_a` + erasing `misc` restores normal boot.)*

---

## Building via GitHub Actions / Сборка из исходников

1. Fork this repository on GitHub.
2. Open the **Actions** tab and run **`Build TWRP for Xiaomi Redmi A3 (blue)`** (~30–45 min on `ubuntu-22.04`).
3. Download artifact **`twrp-blue-ramdisk-recovery`** and extract `ramdisk-recovery.cpio.lz4`.
4. Repack with `tools/repack_vendor_boot.py` as shown in Option A above.

---

## Credits / Благодарности
- [TeamWin Recovery Project (TWRP)](https://twrp.me/) & `minimal-manifest-twrp`
- Magisk by topjohnwu (compatibility verified with v31.1)
