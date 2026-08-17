import mmap, sys

def main(path):
    f = open(path, 'rb')
    m = mmap.mmap(f.fileno(), 0, access=mmap.ACCESS_READ)
    pats = [b'ATEM0PLA', b'LPA0META', b'gDla']
    for pat in pats:
        idx = 0
        count = 0
        print('=== pattern', pat, '===')
        while True:
            i = m.find(pat, idx)
            if i < 0:
                break
            print('found at', hex(i))
            idx = i + 1
            count += 1
            if count > 15:
                break
        print('count:', count)

if __name__ == '__main__':
    main(sys.argv[1])
