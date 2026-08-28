#!/bin/bash
# Build kernel Image + dtbs untuk Realme C53 (RMX3760) UMS9230 Android 15
# Mengikuti build.config release realme: gki_defconfig + sprd_gki_sharkl6.fragment
# Jalankan dari dalam repo ini (script menyesuaikan direktori script).
set -e
cd "$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

export ARCH=arm64
export SUBARCH=arm64
OUT=out

echo "[1/4] Merge defconfig (gki_defconfig + sprd_gki_sharkl6.fragment)"
KCONFIG_CONFIG=$PWD/arch/arm64/configs/ums9230_gki_defconfig \
  scripts/kconfig/merge_config.sh -m -r \
  arch/arm64/configs/gki_defconfig \
  arch/arm64/configs/sprd_gki_sharkl6.fragment

echo "[2/4] Generate .config dari defconfig"
make O=$OUT ARCH=arm64 ums9230_gki_defconfig
rm -f arch/arm64/configs/ums9230_gki_defconfig   # bersihkan agar setlocalversion tidak nambah '+'
rm -f $OUT/defconfig

echo "[3/4] Safety patch untuk build di PC"
scripts/config --file $OUT/.config --disable CONFIG_DEBUG_INFO_BTF
scripts/config --file $OUT/.config --disable CONFIG_DEBUG_INFO_BTF_MODULES
scripts/config --file $OUT/.config --disable CONFIG_MODULE_SIG
scripts/config --file $OUT/.config --disable CONFIG_MODULE_SIG_ALL
scripts/config --file $OUT/.config --disable CONFIG_SYSTEM_TRUSTED_KEYRING
scripts/config --file $OUT/.config --set-str CONFIG_SYSTEM_TRUSTED_KEYS ""
scripts/config --file $OUT/.config --disable CONFIG_SYSTEM_REVOCATION_KEYS
scripts/config --file $OUT/.config --disable CONFIG_WERROR
# oplus charger = module terpisah (vendor/oplus/kernel/charger di modules repo)
scripts/config --file $OUT/.config --disable CONFIG_OPLUS_CHARGER
scripts/config --file $OUT/.config --disable CONFIG_OPLUS_CHARGER_UNISOC
# Vermagic match stock GKI (RMX3760 A15): 5.15.178-android13-8-g0c749b198e8d-ab40
scripts/config --file $OUT/.config --set-str CONFIG_LOCALVERSION "-android13-8-g0c749b198e8d-ab40"
scripts/config --file $OUT/.config --disable CONFIG_LOCALVERSION_AUTO

make O=$OUT ARCH=arm64 olddefconfig

echo "[4/4] Build Image + dtbs (jobs=$(nproc))"
make -j$(nproc) O=$OUT ARCH=arm64 \
  CC=clang \
  CLANG_TRIPLE=aarch64-linux-gnu- \
  CROSS_COMPILE=aarch64-linux-gnu- \
  LLVM=1 LLVM_IAS=1 \
  KCFLAGS="-Wno-error" \
  LOCALVERSION= \
  DTC_FLAGS="-@" \
  BSP_BUILD_DT_OVERLAY=y \
  BSP_BUILD_ANDROID_OS=y \
  BSP_BUILD_FAMILY=qogirl6 \
  Image dtbs

echo ""
echo "=== BUILD SELESAI ==="
ls -lh $OUT/arch/arm64/boot/Image
echo "dtb:"
ls -lh $OUT/arch/arm64/boot/dts/sprd/ums9230-base.dtb $OUT/arch/arm64/boot/dts/sprd/ums9230-1h10-overlay.dtbo 2>/dev/null