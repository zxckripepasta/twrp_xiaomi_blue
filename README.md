# TWRP Device Tree — Xiaomi Redmi A3 (`blue`) [A15 `V816.0.10.0.VGRMIXM`]

Порт **TWRP 12.1** (`arm` / `armeabi-v7a`) для **Xiaomi Redmi A3 (`blue`, MT6765 / Helio G36)** на базе стоковой прошивки Android 15 `V816.0.10.0.VGRMIXM_15.0`.

## Ключевые особенности конструкции
- **Архитектура:** `arm` (`armeabi-v7a`), 32-bit ELF (соответствует стоковому `vendor` и стоковому `recovery`). Ядро — GKI 2.0 `6.6.58-android15-8-4k` в `boot_a` (не трогается).
- **`vendor_boot` Header v4 (3 фрагмента):**
  - `Fragment[0]` (`PLATFORM`, `''`): 149 стоковых модулей `.ko` + `modules.load.recovery` — **не меняется**.
  - `Fragment[1]` (`RECOVERY`, `'recovery'`): **заменяется на наш TWRP ramdisk (LZ4 legacy)**.
  - `Fragment[2]` (`PLATFORM`, `'init_boot'`): **Magisk 31.1** — **не меняется** при пересборке из `magisk_vendor_a15_patched.img`!
- **Тачскрин и дисплей:**
  - Панель: `720x1650`, `320 dpi`, `lcd-backlight` (`max_brightness = 2047`).
  - Модули из стоковой A15-базы: `lct_tp.ko`, `mt6357-accdet.ko`, `ft8057p_spi.ko` (активный тач) + `nt36525_spi.ko`, `icnl9916_spi.ko` (запасные для других партий Redmi A3) и firmware в `/vendor/firmware/`.
- **Разметка:** реальный `/metadata` находится на `/dev/block/by-name/md_udc` (`mmcblk0p9`), а не на `by-name/metadata`.
- **Безопасность:** `lk`, `preloader`, `seccfg` намеренно исключены из `twrp.flags`.
- **Этап 1 (MVP):** загрузка, экран, тачскрин, ADB, MTP, бэкапы/прошивка. Расшифровка `/data` (Android 15 FBE + `mitee` KeyMint SDK 35) — отдельный этап 2.

## Как собрать через GitHub Actions
1. Создайте репозиторий на GitHub (например, `twrp_xiaomi_blue`, можно приватный или публичный).
2. Залейте содержимое этой папки в ветку `main`:
   ```powershell
   git init
   git branch -M main
   git add .
   git commit -m "Initial Redmi A3 (blue) TWRP 12.1 device tree"
   git remote add origin https://github.com/<USERNAME>/twrp_xiaomi_blue.git
   git push -u origin main
   ```
3. Откройте вкладку **Actions** → дождитесь завершения `Build TWRP for Xiaomi Redmi A3 (blue)` (обычно ~25–45 минут).
4. Скачайте артефакт **`twrp-blue-ramdisk-recovery`** и распакуйте `ramdisk-recovery.cpio.lz4`.

## Как безопасно пересобрать `vendor_boot_twrp_test.img` (сохраняя Magisk 31.1!)
```powershell
python tools/repack_vendor_boot.py `
  --base "C:\Папка\UnlockBootloader\magisk_vendor_a15_patched.img" `
  --recovery-lz4 "ramdisk-recovery.cpio.lz4" `
  --out "C:\Папка\UnlockBootloader\vendor_boot_twrp_test.img"
```
Скрипт проверит, что `Fragment[0]`, `Fragment[2]` (Magisk 31.1) и `DTB` остались **байт-в-байт идентичными**, и что итоговый образ уложился в 64 МБ.

## Тестирование и мгновенный откат
> **НИКОГДА не трогайте `lk`, `preloader`, `vbmeta` и не делайте Format Data на этапе 1!**

```powershell
# В fastboot:
fastboot flash vendor_boot_a C:\Папка\UnlockBootloader\vendor_boot_twrp_test.img
fastboot reboot recovery

# Если нужно мгновенно откатиться на рабочий Magisk 31.1 (данные не теряются):
fastboot flash vendor_boot_a C:\Папка\UnlockBootloader\magisk_vendor_a15_patched.img
fastboot reboot
```
