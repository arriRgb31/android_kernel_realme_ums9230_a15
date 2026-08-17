import struct, sys

def hexdump(b, off=0, n=64):
    for i in range(0, min(len(b), n), 16):
        chunk = b[i:i+16]
        print('%08x  %s  %s' % (off + i,
              ' '.join('%02x' % x for x in chunk),
              ''.join(chr(x) if 32 <= x < 127 else '.' for x in chunk)))

def main(path):
    f = open(path, 'rb')
    data = f.read(8192)
    print('=== first 4096 bytes ===')
    hexdump(data[:256])
    print('...')
    print('=== offset 4096 (geometry?) ===')
    geo = data[4096:4096+64]
    hexdump(geo, off=4096, n=64)
    magic = struct.unpack_from('<I', geo, 0)[0]
    print('geometry magic: %#x (LP_GEOM_MAGIC=0x616c4467)' % magic)
    if magic == 0x616c4467:
        struct_size = struct.unpack_from('<I', geo, 4)[0]
        metadata_max_size = struct.unpack_from('<I', geo, 8)[0]
        max_slots = struct.unpack_from('<I', geo, 12)[0]
        alignment = struct.unpack_from('<I', geo, 16)[0]
        alignment_offset = struct.unpack_from('<I', geo, 20)[0]
        block_device_table_size = struct.unpack_from('<I', geo, 24)[0]
        print('struct_size:', struct_size)
        print('metadata_max_size:', metadata_max_size)
        print('max_slots:', max_slots)
        print('alignment:', alignment, 'alignment_offset:', alignment_offset)
        print('block_device_table_size:', block_device_table_size)
        # metadata location = 4096 + struct_size (geometry rounded up)
        for base in (4096 + struct_size, 4096 + metadata_max_size, 4096 + 4096):
            f.seek(base)
            h = f.read(64)
            m = struct.unpack_from('<Q', h, 0)[0]
            print('at base %d: magic %#x (LP_META=0x%x)' % (base, m, 0x414c50304d455441))

if __name__ == '__main__':
    main(sys.argv[1])
