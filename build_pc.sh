#!/bin/bash

LOG_FILE="build.log"

build_kernel() {
    OUT_DIR="out"
    export ARCH=arm64
    export SUBARCH=arm64
    export CROSS_COMPILE=aarch64-linux-gnu-

    echo "[+] Applying Android 15 Extracted Defconfig..."
    make O=$OUT_DIR rmx3760_a15_defconfig

    echo "[+] Safety Patching Configs for PC Compilation..."
    scripts/config --file $OUT_DIR/.config --disable CONFIG_DEBUG_INFO_BTF
    scripts/config --file $OUT_DIR/.config --disable CONFIG_DEBUG_INFO_BTF_MODULES
    scripts/config --file $OUT_DIR/.config --disable CONFIG_MODULE_SIG
    scripts/config --file $OUT_DIR/.config --disable CONFIG_MODULE_SIG_ALL
    scripts/config --file $OUT_DIR/.config --disable CONFIG_SYSTEM_TRUSTED_KEYRING
    scripts/config --file $OUT_DIR/.config --set-str CONFIG_SYSTEM_TRUSTED_KEYS ""
    scripts/config --file $OUT_DIR/.config --disable CONFIG_WERROR

    make O=$OUT_DIR ARCH=arm64 CC=clang CLANG_TRIPLE=aarch64-linux-gnu- CROSS_COMPILE=aarch64-linux-gnu- LLVM=1 LLVM_IAS=1 olddefconfig

    mkdir -p $OUT_DIR/certs
    touch $OUT_DIR/certs/x509_certificate_list

    # Menghitung setengah dari total thread CPU agar hemat RAM & koneksi SSH stabil
    JOBS=$(($(nproc) / 2))
    if [ $JOBS -lt 1 ]; then JOBS=1; fi

    echo "[+] Compiling Native Android 15 Kernel 5.15.178 Image (Jobs: $JOBS)..."
    make -j$JOBS O=$OUT_DIR \
                    ARCH=arm64 \
                    SUBARCH=arm64 \
                    CC=clang \
                    CLANG_TRIPLE=aarch64-linux-gnu- \
                    CROSS_COMPILE=aarch64-linux-gnu- \
                    LD=ld.lld \
                    AR=llvm-ar \
                    NM=llvm-nm \
                    OBJCOPY=llvm-objcopy \
                    OBJDUMP=llvm-objdump \
                    STRIP=llvm-strip \
                    LLVM=1 \
                    LLVM_IAS=1 \
                    KCFLAGS="-Wno-error" \
                    Image
}

build_kernel 2>&1 | tee $LOG_FILE

