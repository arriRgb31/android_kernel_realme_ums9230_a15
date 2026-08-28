# android_kernel_realme_ums9230_a15

Kernel GKI untuk **Realme C53 (RMX3760)** — Unisoc **UMS9230** / **qogirl6**, **Android 15**.

Base source: **realme-kernel-opensource / android_kernel_realme_ums9230** (tag `RMX3830export_15.F.98`).

- Kernel versi: **5.15.178** (android13-common)
- Defconfig: `gki_defconfig` + fragment `sprd_gki_sharkl6.fragment`
- BSP family: `qogirl6`

## Status

- Image hasil build: **BELUM DICOBA / belum dites flash di device** (harus diuji boot dulu).
- Vermagic target (match modul stock vendor_dlkm):
  `5.15.178-android13-8-g0c749b198e8d-ab40`
- Catatan config vs stock:
  - `CONFIG_DEBUG_INFO_BTF` / `MODULE_SIG` / `WERROR` di-disable supaya build bisa di PC
    (stock memakainya, tetapi BTF butuh `pahole` dan SIG hanya untuk modul terpisah).
  - `CONFIG_OPLUS_CHARGER` di-disable karena driver-nya adalah **modul terpisah**
    (repo modules `vendor/oplus/kernel/charger`), bukan in-tree `drivers/power/oplus/`.
    Modul stock `oplus_chg.ko` tetap termuat (simbol di-export `sprd_tcpm.ko` + `sc27xx_typec.ko`).

## Cara Build (di Linux / WSL)

Requirement: `clang` (LLVM), `aarch64-linux-gnu-` cross tools.

```bash
# jalankan dari dalam folder repo ini (script akan otomatis menuju ke sini)
./build_kernel_ums9230.sh
```

Output:
- `out/arch/arm64/boot/Image` — kernel
- `out/arch/arm64/boot/dts/sprd/ums9230-base.dtb`
- `out/arch/arm64/boot/dts/sprd/ums9230-1h10-overlay.dtbo`

Build Image adalah **Android Boot Image v4** (GKI split): ramdisk & dtb berada di
`vendor_boot`, sehingga `boot.img` hanya berisi kernel `Image`.
Gunakan `build_tools/` untuk menyusun/verifikasi boot image.

## Verifikasi hasil vs stock

- `ums9230-1h10-overlay.dtbo` hasil build **byte-identik** dengan yang ada di
  `dtbo_a.img` / `dtbo_b.img` firmware stock gitlab.
- Vermagic `-ab40` match semua 153 modul stock vendor_dlkm.

## Halaman release

Image kernel & file build tersedia di **GitHub Release** (bukan commit git tree;
folder `out/` tidak di-track).
