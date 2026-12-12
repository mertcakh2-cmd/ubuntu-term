import sys, zlib, struct, math
BG = (44, 0, 30)
FG = (233, 84, 32)

def read_size(p):
    with open(p, 'rb') as f:
        d = f.read(24)
    return struct.unpack('>II', d[16:24])

def seg(px, py, ax, ay, bx, by):
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)

def render(mode, w, h):
    s = min(w, h)
    gs = {'icon': 0.86, 'fg': 0.60, 'splash': 0.34}[mode]
    P = lambda a, b: (w / 2 + s * (a - 0.5) * gs, h / 2 + s * (b - 0.5) * gs)
    A, B, C, D, E = P(.28, .30), P(.52, .50), P(.28, .70), P(.58, .70), P(.76, .70)
    rad = 0.06 * s * gs
    x0, x1 = max(0, int(A[0] - rad - 2)), min(w - 1, int(E[0] + rad + 2))
    y0, y1 = max(0, int(A[1] - rad - 2)), min(h - 1, int(C[1] + rad + 2))
    rr = s * 0.22
    fast = mode != 'icon'
    bgpix = b'\x00\x00\x00\x00' if mode == 'fg' else bytes(BG) + b'\xff'
    rows = []
    for y in range(h):
        if fast and not (y0 <= y <= y1):
            rows.append(bgpix * w)
            continue
        row = bytearray()
        if fast:
            row += bgpix * x0
        for x in (range(x0, x1 + 1) if fast else range(w)):
            px, py = x + .5, y + .5
            if mode == 'icon':
                qx, qy = abs(px - w / 2) - (s / 2 - rr), abs(py - h / 2) - (s / 2 - rr)
                d = math.hypot(max(qx, 0), max(qy, 0)) + min(max(qx, qy), 0) - rr
                ba = max(0.0, min(1.0, .5 - d))
            else:
                ba = 0.0 if mode == 'fg' else 1.0
            ga = 0.0
            if x0 <= x <= x1 and y0 <= y <= y1:
                d = min(seg(px, py, *A, *B), seg(px, py, *B, *C), seg(px, py, *D, *E)) - rad
                ga = max(0.0, min(1.0, .5 - d))
            a = ga + ba * (1 - ga)
            if a <= 0:
                row += b'\x00\x00\x00\x00'
            else:
                row += bytes([int(round((FG[i] * ga + BG[i] * ba * (1 - ga)) / a)) for i in range(3)]) + bytes([int(round(a * 255))])
        if fast:
            row += bgpix * (w - 1 - x1)
        rows.append(bytes(row))
    return rows

def write_png(path, w, h, rows):
    raw = b''.join(b'\x00' + r for r in rows)
    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    with open(path, 'wb') as f:
        f.write(b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) + chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))

if __name__ == '__main__':
    mode, path = sys.argv[1], sys.argv[2]
    w, h = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) >= 5 else read_size(path)
    write_png(path, w, h, render(mode, w, h))
