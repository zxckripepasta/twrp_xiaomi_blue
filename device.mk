LOCAL_PATH := device/xiaomi/blue

# A/B & Dynamic Partitions
AB_OTA_UPDATER := true
AB_OTA_PARTITIONS += \
    boot \
    product \
    system \
    vendor

ENABLE_VIRTUAL_AB := true

# Fastbootd & dynamic partition tools
PRODUCT_PACKAGES += \
    fastbootd \
    update_engine_sideload \
    android.hardware.health@2.1-impl \
    android.hardware.health@2.1-service

# Copy recovery root overlay (init.recovery.mt6765.rc, twrp.flags,
# touchscreen kernel modules from stock A15 V816.0.10.0.VGRMIXM and firmware)
PRODUCT_COPY_FILES += \
    $(call find-copy-subdir-files,*,$(LOCAL_PATH)/recovery/root,$(TARGET_COPY_OUT_RECOVERY)/root)

# Soong namespaces
PRODUCT_SOONG_NAMESPACES += \
    $(LOCAL_PATH)

# Shipping / VNDK API levels (capped to 32 for twrp-12.1; stock ro.board.api_level=30)
PRODUCT_SHIPPING_API_LEVEL := 30
PRODUCT_TARGET_VNDK_VERSION := 30
