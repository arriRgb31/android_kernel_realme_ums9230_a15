import struct, sys

def verify(stock_path, new_kernel, new_boot):
    stock = open(stock_path, 'rb').read()
    newb = open(new_boot, 'rb').read()
    kern = open(new_kernel, 'rb').read()
    print('new_boot size:', len(newb), '== stock size:', len(newb) == len(stock))

    # header must be identical except kernel_size (bytes 8..12)
    same = True
    for i in range(1584):
        if i in range(8, 12):
            continue
        if stock[i] != newb[i]:
            same = False
            print('header diff at', i, hex(stock[i]), hex(newb[i]))
            break
    print('header identical (except kernel_size):', same)

    ks = struct.unpack_from('<I', newb, 8)[0]
    print('kernel_size field:', ks)
    assert ks == len(kern), 'kernel_size mismatch'

    # kernel starts at page-aligned header (4096)
    kern_start = 4096
    print('kernel region matches Image:', newb[kern_start:kern_start + len(kern)] == kern)

    # kernel magic checks
    print('kernel magic:', kern[:4])

if __name__ == '__main__':
    verify(sys.argv[1], sys.argv[2], sys.argv[3])
