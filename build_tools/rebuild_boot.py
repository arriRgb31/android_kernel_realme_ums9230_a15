import struct, sys

def page_align(size, page=4096):
    return (size + page - 1) // page * page

def build(stock_path, new_kernel, out_path):
    f = open(stock_path, 'rb').read()
    kernel_size = struct.unpack_from('<I', f, 8)[0]
    header_size = struct.unpack_from('<I', f, 20)[0]
    hv = struct.unpack_from('<I', f, 40)[0]
    assert f[:8] == b'ANDROID!', 'not a boot image'
    print('stock header_version:', hv, 'header_size:', header_size)
    print('stock kernel_size:', kernel_size)

    new = open(new_kernel, 'rb').read()
    print('new kernel size:', len(new))
    assert len(new) <= kernel_size, 'new kernel larger than stock region (%d > %d)' % (len(new), kernel_size)

    header = bytearray(f[:header_size])
    struct.pack_into('<I', header, 8, len(new))

    out = header
    out.extend(b'\x00' * (page_align(header_size) - header_size))
    out.extend(new)
    out.extend(b'\x00' * (page_align(len(new)) - len(new)))

    # keep the same total file size as stock (identical partition layout)
    if len(out) < len(f):
        out.extend(b'\x00' * (len(f) - len(out)))

    open(out_path, 'wb').write(out)
    print('wrote', out_path, len(out), 'bytes')

if __name__ == '__main__':
    build(sys.argv[1], sys.argv[2], sys.argv[3])
