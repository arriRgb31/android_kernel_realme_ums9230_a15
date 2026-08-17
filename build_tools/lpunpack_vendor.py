import struct, sys, os

GEOMETRY_MAGIC = 0x616c4467
METADATA_MAGIC = 0x414c50304d455441
TABLE_BLOCK_DEVICES = 0
TABLE_PARTITIONS = 1
TABLE_EXTS = 2
TABLE_GROUPS = 3

def parse_metadata(buf, base):
    tables = {}
    off = base + 36  # skip header fields magic(4) maj(2) min(2) hdr_size(4) metadata_size(4) metadata_max(4) slot_count(4) flags(4)
    for _ in range(7):
        ttype, nentries, entry_size, end_offset = struct.unpack_from('<HHII', buf, off)
        tables[ttype] = (off + 20, nentries, entry_size, end_offset)
        off += 20
    return tables

def main(super_path, outdir):
    f = open(super_path, 'rb')
    meta_base = 4096
    f.seek(meta_base)
    header = f.read(36)
    magic = struct.unpack_from('<Q', header, 0)[0]
    print('metadata magic: %#x' % magic)
    if magic != METADATA_MAGIC:
        print('not LP metadata at 4096, trying 4096+max_size')
        # read geometry
        f.seek(0)
        geo = f.read(32)
        geomagic = struct.unpack_from('<I', geo, 0)[0]
        print('geometry magic: %#x' % geomagic)
        metadata_max_size = struct.unpack_from('<I', geo, 8)[0]
        print('metadata_max_size:', metadata_max_size)
        meta_base = 4096 + metadata_max_size
        f.seek(meta_base)
        header = f.read(36)
        magic = struct.unpack_from('<Q', header, 0)[0]
        print('metadata magic (2nd): %#x' % magic)

    tables = parse_metadata(f.read(), 0)

    def read_table(t):
        off, n, esz, end = t
        f.seek(meta_base + off)
        return f.read(n * esz), n, esz

    ext_tbl, n_ext, ext_esz = read_table(tables[TABLE_EXTS])
    part_tbl, n_part, part_esz = read_table(tables[TABLE_PARTITIONS])

    parts = {}
    for i in range(n_part):
        rec = part_tbl[i * part_esz:(i + 1) * part_esz]
        name = rec[:36].rstrip(b'\x00').decode('latin1')
        attr, first_ext, num_ext, group = struct.unpack_from('<IIII', rec, 36)
        parts[name] = (first_ext, num_ext)
    print('partitions:', sorted(parts.keys()))

    target = 'vendor'
    if target not in parts:
        print('vendor not found; listing partitions with size')
        for name, (fe, ne) in parts.items():
            sz = 0
            for j in range(fe, fe + ne):
                e = ext_tbl[j * ext_esz:(j + 1) * ext_esz]
                num_sectors, ttype, tsrc, tdata = struct.unpack_from('<QIII', e, 0)
                sz += num_sectors * 512
            print('  %-20s %d bytes' % (name, sz))
        return

    first_ext, num_ext = parts[target]
    sectors = 0
    extents = []
    for j in range(first_ext, first_ext + num_ext):
        e = ext_tbl[j * ext_esz:(j + 1) * ext_esz]
        num_sectors, ttype, tsrc, tdata = struct.unpack_from('<QIII', e, 0)
        extents.append((tdata, num_sectors))
        sectors += num_sectors
    print('vendor extents:', extents, 'total', sectors, 'sectors =', sectors * 512, 'bytes')

    outpath = os.path.join(outdir, 'vendor.img')
    out = open(outpath, 'wb')
    for tdata, num_sectors in extents:
        f.seek(tdata * 512)
        remaining = num_sectors * 512
        while remaining > 0:
            chunk = min(remaining, 16 * 1024 * 1024)
            data = f.read(chunk)
            if not data:
                break
            out.write(data)
            remaining -= len(data)
    out.close()
    print('wrote', outpath)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
