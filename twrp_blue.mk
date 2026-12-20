# Inherit from common AOSP / Omni / TWRP configuration
$(call inherit-product, $(SRC_TARGET_DIR)/product/base.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/full_base_telephony.mk)
$(call inherit-product, $(SRC_TARGET_DIR)/product/emulated_storage.mk)

# Inherit device configuration
$(call inherit-product, device/xiaomi/blue/device.mk)

# Inherit TWRP configuration
$(call inherit-product, vendor/twrp/config/common.mk)

# Device identifier
PRODUCT_DEVICE := blue
PRODUCT_NAME := twrp_blue
PRODUCT_BRAND := Redmi
PRODUCT_MODEL := Redmi A3
PRODUCT_MANUFACTURER := Xiaomi

PRODUCT_GMS_CLIENTID_BASE := android-xiaomi

PRODUCT_BUILD_PROP_OVERRIDES += \
    PRIVATE_BUILD_DESC="vnd_blue-user 15 AP3A.240905.015.A2 V816.0.10.0.VGRMIXM release-keys"

BUILD_FINGERPRINT := Redmi/blue_global/blue:15/AP3A.240905.015.A2/V816.0.10.0.VGRMIXM:user/release-keys
