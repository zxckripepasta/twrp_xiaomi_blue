DEVICE_PATH := device/xiaomi/blue

# Architecture (stock vendor & recovery are 100% 32-bit ARM ELF32 with 64-bit binder = arm32_binder64;
# GKI 2.0 kernel 6.6.58 runs 64-bit EL1 with 32-bit EL0 userspace)
TARGET_ARCH := arm
TARGET_ARCH_VARIANT := armv7-a-neon
TARGET_CPU_ABI := armeabi-v7a
TARGET_CPU_ABI2 := armeabi
TARGET_CPU_VARIANT := generic
TARGET_USES_64_BIT_BINDER := true

# Bootloader / Platform
TARGET_BOOTLOADER_BOARD_NAME := blue
TARGET_NO_BOOTLOADER := true
TARGET_BOARD_PLATFORM := mt6765

# Kernel / Boot image header v4 (ramdisk-only build; kernel & DTB stay untouched
# in boot_a and stock vendor_boot_a Fragment[0] + Fragment[2]!)
BOARD_KERNEL_IMAGE_NAME := Image.gz
TARGET_FORCE_PREBUILT_KERNEL := true
TARGET_PREBUILT_KERNEL := $(DEVICE_PATH)/prebuilt/kernel
BOARD_BOOT_HEADER_VERSION := 4
BOARD_VENDOR_BOOT_HEADER_VERSION := 4
BOARD_PAGE_SIZE := 4096
BOARD_KERNEL_BASE := 0x40078000
BOARD_KERNEL_OFFSET := 0x00008000
BOARD_RAMDISK_OFFSET := 0x11a88000
BOARD_KERNEL_TAGS_OFFSET := 0x07808000
BOARD_DTB_OFFSET := 0x07808000
BOARD_KERNEL_CMDLINE := bootopt=64S3,32N2,64N2
BOARD_RAMDISK_USE_LZ4 := true

# Partitions (exact values from /proc/partitions on Redmi A3 blue)
BOARD_FLASH_BLOCK_SIZE := 262144
BOARD_BOOTIMAGE_PARTITION_SIZE := 67108864
BOARD_VENDOR_BOOTIMAGE_PARTITION_SIZE := 67108864
BOARD_RECOVERYIMAGE_PARTITION_SIZE := 67108864
BOARD_DTBOIMG_PARTITION_SIZE := 8388608

# Dynamic / Super partitions (super = 4456448 * 1024 bytes)
BOARD_SUPER_PARTITION_SIZE := 4563402752
BOARD_SUPER_PARTITION_GROUPS := main
BOARD_MAIN_SIZE := 4559208448
BOARD_MAIN_PARTITION_LIST := system system_ext vendor product vendor_dlkm odm_dlkm system_dlkm

# Filesystems & partition output paths (required by AOSP 12.1 board_config.mk)
TARGET_COPY_OUT_VENDOR := vendor
TARGET_COPY_OUT_PRODUCT := product
TARGET_COPY_OUT_SYSTEM_EXT := system_ext
TARGET_COPY_OUT_VENDOR_DLKM := vendor_dlkm
TARGET_COPY_OUT_ODM_DLKM := odm_dlkm

TARGET_USERIMAGES_USE_EXT4 := true
TARGET_USERIMAGES_USE_F2FS := true
BOARD_SYSTEMIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_VENDORIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_PRODUCTIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_SYSTEM_EXTIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_VENDOR_DLKMIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_ODM_DLKMIMAGE_FILE_SYSTEM_TYPE := erofs
BOARD_USES_METADATA_PARTITION := true

# Recovery
BOARD_HAS_LARGE_FILESYSTEM := true
TARGET_RECOVERY_PIXEL_FORMAT := RGBX_8888
TARGET_RECOVERY_FSTAB := $(DEVICE_PATH)/recovery.fstab
TARGET_USES_MKE2FS := true
BOARD_EXCLUDE_KERNEL_FROM_RECOVERY_IMAGE := true

# A/B / Virtual A/B
AB_OTA_UPDATER := true
BOARD_USES_RECOVERY_AS_BOOT := false

# AVB (stock vbmeta already flashed with --disable-verity --disable-verification)
BOARD_AVB_ENABLE := true

# Verified Boot / Anti-rollback
PLATFORM_SECURITY_PATCH := 2099-12-31
VENDOR_SECURITY_PATCH := 2099-12-31
PLATFORM_VERSION := 12

# TWRP Configuration (v0.2: full utilities, DRM mmap64, touch, MTP, health HAL, ADB)
TW_THEME := portrait_hdpi
TW_DEVICE_VERSION := RedmiA3-A15-v0.2
TW_INPUT_BLACKLIST := "hbtp_vm"
TW_USE_TOOLBOX := true
TW_INCLUDE_FASTBOOTD := true
TW_INCLUDE_LPTOOLS := true
TW_INCLUDE_RESETPROP := true
TW_INCLUDE_LIBRESETPROP := true
TW_INCLUDE_REPACKTOOLS := true
TW_EXCLUDE_DEFAULT_USB_INIT := true
TW_EXCLUDE_APEX := true
TW_INCLUDE_NTFS_3G := true
TW_USE_SERIALNO_PROPERTY_FOR_DEVICE_ID := true
TW_NO_SCREEN_BLANK := true

# Display & Backlight (verified from device: 720x1650, max_brightness=2047)
TW_BRIGHTNESS_PATH := "/sys/class/leds/lcd-backlight/brightness"
TW_MAX_BRIGHTNESS := 2047
TW_DEFAULT_BRIGHTNESS := 1024
TW_Y_OFFSET := 64
TW_H_OFFSET := -64
TW_CUSTOM_CPU_TEMP_PATH := "/sys/class/thermal/thermal_zone6/temp"

# Logging for easy bringup debugging
TWRP_INCLUDE_LOGCAT := true
TARGET_USES_LOGD := true

# Stage 2 (TODO after MVP boots cleanly):
# Android 15 FBE (aes-256-xts:aes-256-cts:v2) with 32-bit mitee KeyMint SDK 35
TW_INCLUDE_CRYPTO := false
TW_INCLUDE_CRYPTO_FBE := false
TW_INCLUDE_FBE_METADATA_DECRYPT := false

# Allow missing vendor/prebuilt dependencies and prebuilt .ko modules in recovery/root
ALLOW_MISSING_DEPENDENCIES := true
BUILD_BROKEN_ELF_PREBUILT_PRODUCT_COPY_FILES := true
