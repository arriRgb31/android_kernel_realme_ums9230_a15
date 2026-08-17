import struct, sys

def page_align(size, page):
    return (size + page - 1) // page * page

def inspect(path):
    f = open(path, 'rb').read()
    magic = f[:8]
    print('magic:', magic)
    kernel_size, ramdisk_size, os_version, header_size = struct.unpack_from('<IIII', f, 8)
    print('kernel_size:', kernel_size)
    print('ramdisk_size:', ramdisk_size)
    print('os_version_raw:', hex(os_version))
    print('header_size:', header_size)
    page_size = struct.unpack_from('<I', f, 36)[0]
    print('page_size:', page_size)
    hv = struct.unpack_from('<I', f, 40)[0]
    print('header_version:', hv)
    cmd = f[44:44+512].rstrip(b'\x00')
    print('cmdline:', cmd)
    o = 44 + 512
    if hv >= 1:
        rec_dtbo_size, rec_dtbo_offset, ht1 = struct.unpack_from('<IIQ', f, o)
        print('recovery_dtbo_size:', rec_dtbo_size, 'offset:', hex(rec_dtbo_offset), 'header_size_v1:', ht1)
        o += 16
    if hv >= 2:
        dtb_size, dtb_addr = struct.unpack_from('<IQ', f, o)
        print('dtb_size:', dtb_size, 'dtb_addr:', hex(dtb_addr))
        o += 12
    if hv >= 4:
        osv4, ospatch = struct.unpack_from('<II', f, o)
        print('os_version_v4:', hex(osv4), 'os_patch:', hex(ospatch))
        sig_size = struct.unpack_from('<I', f, o + 8)[0]
        print('signature_size:', sig_size)
        o += 12
    # layout
    print('--- layout (page_size=%d) ---' % page_size)
    off = page_align(header_size, page_size)
    print('kernel at page-offset %d' % off)
    off += page_align(kernel_size, page_size)
    print('ramdisk at page-offset %d' % off)
    off += page_align(ramdisk_size, page_size)
    if hv >= 2 and dtb_size:
        print('dtb at page-offset %d' % off)
        off += page_align(dtb_size, page_size)
    if hv >= 4 and sig_size:
        print('signature at page-offset %d (size %d)' % (off, sig_size))

if __name__ == '__main__':
    inspect(sys.argv[1])
