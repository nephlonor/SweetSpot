# SentryWorld (copied from the Eisenhower build; ground and canopy from the USGS 3DEP point cloud WI Portage 2016, ept.py/chm.py/gnd.py/mkgrids.py): writes rd_head.js (the RD_<KEY> header for index.html) and data-<key>.js
import json, math, struct, base64, collections
import numpy as np
from scipy import ndimage as ndi
from scipy.spatial import cKDTree
from PIL import Image, ImageDraw
from cfg import *
ME0, MN0 = E0, N0
F = json.load(open('feat.json')); O = F['out']; FT = json.load(open('features.json'))
GND = np.load('mnt.npy').astype(float); CHM = np.load('mnh.npy').astype(float); MH_, MW_ = GND.shape
SEAM = np.zeros(GND.shape, bool); ROCKM = np.zeros(GND.shape, bool)   # (no sea here)
def i16(a):
    b = bytearray()
    for v in a:
        v = int(round(v)); assert -32768 <= v <= 32767, v; b += struct.pack('<h', v)
    return base64.b64encode(bytes(b)).decode()
def ring_pts(p):
    q = [tuple(x) for x in p]
    if len(q) > 1 and math.dist(q[0], q[-1]) < 0.01: q = q[:-1]
    return q
def enc_polys(polys):
    a = [len(polys)]
    for rings in polys:
        a.append(len(rings))
        for r in rings:
            r = ring_pts(r); a.append(len(r)); x = y = 0
            for (e, n) in r:
                dx = round(e*10) - x; dy = round(n*10) - y; x += dx; y += dy; a += [dx, dy]
    return i16(a)
def enc_lines(lines):
    a = [len(lines)]
    for r in lines:
        a.append(len(r)); x = y = 0
        for (e, n) in r:
            dx = round(e*10) - x; dy = round(n*10) - y; x += dx; y += dy; a += [dx, dy]
    return i16(a)
def centroid(p):
    q = ring_pts(p); A = Cx = Cy = 0
    for i in range(len(q)):
        x0, y0 = q[i]; x1, y1 = q[(i+1) % len(q)]; c = x0*y1 - x1*y0; A += c; Cx += (x0+x1)*c; Cy += (y0+y1)*c
    if abs(A) < 1e-6: return (sum(x for x, _ in q)/len(q), sum(y for _, y in q)/len(q))
    return (Cx/(3*A), Cy/(3*A))
def buffer_line(p, w):
    L = []; R = []
    for i, (x, y) in enumerate(p):
        a = p[max(0, i-1)]; b = p[min(len(p)-1, i+1)]; dx = b[0]-a[0]; dy = b[1]-a[1]; l = math.hypot(dx, dy) or 1; nx, ny = -dy/l*w/2, dx/l*w/2
        L.append((x+nx, y+ny)); R.append((x-nx, y-ny))
    return L + R[::-1]
def inside_box(p, m=0): return all(ME0 + 20 - m < q[0] < ME0 + MW_ - 20 + m and MN0 + 20 - m < q[1] < MN0 + MH_ - 20 + m for q in p)
def raster(polys_, grow=0):
    m = Image.new('L', (MW_, MH_), 0); d = ImageDraw.Draw(m)
    for pts in polys_:
        if len(pts) > 2: d.polygon([(x-ME0, MH_-(y-MN0)) for x, y in pts], fill=255)
    a = np.array(m)[::-1, :] > 0
    return ndi.binary_dilation(a, iterations=grow) if grow else a
Z0 = int(round(float(np.median(GND)) / 10) * 10)   # heights in the data are stored relative to this
def gz(e, n):
    fx = e - ME0 - .5; fy = n - MN0 - .5; i = int(fx); j = int(fy); tx = fx-i; ty = fy-j
    return (GND[j, i]*(1-tx)+GND[j, i+1]*tx)*(1-ty) + (GND[j+1, i]*(1-tx)+GND[j+1, i+1]*tx)*ty
bnd = FT['boundary']
GREEN = {int(k): v for k, v in FT['greens'].items()}; OTHERG = FT['othergreens']
FAIR = FT['fair']; SAND = FT['sand']; TEES = FT['tees']; BEACH = []; SEA = []; PONDS = FT['ponds']
# practice green and the like inside the boundary also drawn
ALLG = list(GREEN.values()) + OTHERG
_inb = raster([bnd], 0)
def _inside(p): return all(0 <= int(q[0]-ME0) < MW_ and 0 <= int(q[1]-MN0) < MH_ and _inb[int(q[1]-MN0), int(q[0]-ME0)] for q in p[::max(1, len(p)//6)])
paths = [buffer_line(w['pts'], 3.0 if w['tags'].get('highway') == 'service' else 2.0) for w in O['pathline'] if len(w['pts']) > 1 and (w['tags'].get('highway') in ('service', 'footway', 'track', 'path') or w['tags'].get('golf') in ('cartpath', 'path')) and inside_box(w['pts'], 0) and _inside(w['pts'])]
print('paths', len(paths))
# bunker rims on the cliffs: the waste areas are large; the sea wins where they meet
SANDP = [s for s in SAND]
creek_polys = []
_bm = raster([bnd], 0)
for s_ in FT.get('streams', []):
    cur = []; run = 0
    for k_, p in enumerate(s_):
        i_, j_ = int(p[0]-ME0), int(p[1]-MN0)
        ok = 0 <= i_ < MW_ and 0 <= j_ < MH_ and _bm[j_, i_]
        if not ok:
            if len(cur) > 1: creek_polys.append([buffer_line(cur, 4.0)])
            cur = []; run = 0; continue
        if cur: run += math.dist(cur[-1], p)
        cur.append(p)
        if run >= 12: creek_polys.append([buffer_line(cur, 4.0)]); cur = [p]; run = 0
    if len(cur) > 1: creek_polys.append([buffer_line(cur, 4.0)])
print('creek pieces', len(creek_polys))
# ---------------- footbridges where the holes and the cart paths cross the brooks: [e, n, walkway width, span, bearing of the water (degrees, east = 0)]
def _xseg(a, b, c, d):
    r = (b[0]-a[0], b[1]-a[1]); s_ = (d[0]-c[0], d[1]-c[1]); den = r[0]*s_[1] - r[1]*s_[0]
    if abs(den) < 1e-9: return None
    t = ((c[0]-a[0])*s_[1] - (c[1]-a[1])*s_[0])/den; u = ((c[0]-a[0])*r[1] - (c[1]-a[1])*r[0])/den
    return (a[0]+t*r[0], a[1]+t*r[1]) if 0 <= t <= 1 and 0 <= u <= 1 else None
BRIDGES = []
_walk = [(w['pts'], 2.4) for w in O['pathline'] if w['tags'].get('golf') == 'cartpath' and len(w['pts']) > 1] + [(L, 2.0) for L in FT['lines'].values()]
for s_ in FT.get('streams', []):
    for k_ in range(len(s_)-1):
        for wl, ww in _walk:
            for m_ in range(len(wl)-1):
                x = _xseg(s_[k_], s_[k_+1], wl[m_], wl[m_+1])
                if not x or not _bm[int(x[1]-MN0), int(x[0]-ME0)] or any(math.dist(x, b[:2]) < 25 for b in BRIDGES): continue
                BRIDGES.append([round(x[0], 1), round(x[1], 1), ww, 6.0, round(math.degrees(math.atan2(s_[k_+1][1]-s_[k_][1], s_[k_+1][0]-s_[k_][0])))])
print('bridges', BRIDGES)
feat = {'fair': enc_polys([[p] for p in FAIR]), 'green': enc_polys([[g] for g in ALLG]), 'sand': enc_polys([[b] for b in SANDP] + [[b] for b in BEACH]),
        'water': enc_polys([[w] for w in PONDS] + [[w] for w in SEA]), 'creek': enc_polys(creek_polys), 'path': enc_polys([[p] for p in paths]), 'range': enc_polys([])}
# ---------------- coarse terrain lattice (15 m) and relief (2 m)
de = 15.0; e0, n0 = ME0 + 30, MN0 + 30; nx = int((MW_-60)/de)+1; ny = int((MH_-60)/de)+1
Gs = ndi.gaussian_filter(GND, 6)
zdem = [float(Gs[int(n0 + j*de - MN0), int(e0 + i*de - ME0)]) for j in range(ny) for i in range(nx)]
Z = np.array(zdem).reshape(ny, nx)
FX, FY = np.meshgrid((np.arange(MW_)+ME0+.5-e0)/de, (np.arange(MH_)+MN0+.5-n0)/de)
def catrom(Z, FX, FY):
    ny_, nx_ = Z.shape; fx = np.clip(FX, 0, nx_-1.0001); fy = np.clip(FY, 0, ny_-1.0001); ix = fx.astype(int); iy = fy.astype(int); tx = fx-ix; ty = fy-iy
    def w(t): t2 = t*t; t3 = t2*t; return [(-t3+2*t2-t)*.5, (3*t3-5*t2+2)*.5, (-3*t3+4*t2+t)*.5, (t3-t2)*.5]
    wx = w(tx); wy = w(ty); out = 0
    for j in range(4):
        yy = np.clip(iy+j-1, 0, ny_-1); row = 0
        for i in range(4): row = row + wx[i]*Z[yy, np.clip(ix+i-1, 0, nx_-1)]
        out = out + wy[j]*row
    return out
rel = GND - catrom(Z, FX, FY)
rel = ndi.gaussian_filter(rel, 0.8)
play = raster(ALLG + TEES + SAND, 2) | raster(PONDS, 3) | raster(SEA, 2) | raster([c[0] for c in creek_polys], 3)
wt = 1 - np.clip(ndi.gaussian_filter(play.astype(float), 1.5)*1.6, 0, 1)
wt *= np.clip((ndi.distance_transform_edt(~raster(ALLG, 0)) - 2) / 8, 0, 1)
edge = np.ones(rel.shape); edge[:40] = edge[-40:] = 0; edge[:, :40] = edge[:, -40:] = 0; edge = ndi.gaussian_filter(edge, 10)
rel = np.clip(rel*wt*edge*ndi.gaussian_filter(raster([bnd], 60).astype(float), 8), -6.3, 6.3)
rel[np.abs(rel) < 0.08] = 0
c2 = rel[:MH_//2*2, :MW_//2*2].reshape(MH_//2, 2, MW_//2, 2).mean(axis=(1, 3))
qq = np.clip(np.round(c2*20), -127, 127).astype(int)
out = []; zr = 0
for v in qq.ravel():
    if v == 0: zr += 1; continue
    while zr: n_ = min(zr, 255); out += [0, n_]; zr -= n_
    out.append(int(v) & 255)
while zr: n_ = min(zr, 255); out += [0, n_]; zr -= n_
D_RELIEF = {'e0': ME0, 'n0': MN0, 'res': 2, 'w': int(qq.shape[1]), 'h': int(qq.shape[0]), 'b8': 1, 'd': base64.b64encode(bytes(out)).decode()}
print('relief', c2.min(), c2.max(), 'words', len(out))
# ---------------- holes: the Blue tees (scorecard yards -> m); the line is OSM's own, ending at the traced green's centre
# the card (cfg.py): par, stroke index, then the yards from each tee, back to front. The game plays the back tees
HLINES = {int(k): v for k, v in FT['lines'].items()}
tee_polys = [t for t in TEES]
holes = []; alti = {}
for ref in range(1, 19):
    par, hcp, yb, *yfwd = CARD[ref]
    g = GREEN[ref]; gc = centroid(g); line = [list(p) for p in HLINES[ref]]; line[-1] = list(gc)
    tgt = yb*.9144
    nxp = line[1]
    def hlen(p_): return math.dist(p_, nxp) + sum(math.dist(line[k], line[k+1]) for k in range(1, len(line)-1))
    b0 = math.atan2(nxp[1]-line[0][1], nxp[0]-line[0][0])
    opts = [tuple(line[0])]
    for t in []:  # (the tee was placed by prep.py)
        p = centroid(t)
        if math.dist(p, line[0]) > 90: continue
        if abs((math.degrees(math.atan2(nxp[1]-p[1], nxp[0]-p[0]) - b0) + 180) % 360 - 180) > 25: continue
        ux, uy = p[0]-nxp[0], p[1]-nxp[1]; ul = math.hypot(ux, uy) or 1; ux /= ul; uy /= ul
        dd = [((q[0]-p[0])*ux + (q[1]-p[1])*uy, q) for q in t]; dm = max(d for d, _ in dd)
        ex = [q for d, q in dd if d >= dm-3]; back = (sum(q[0] for q in ex)/len(ex) - ux*2.5, sum(q[1] for q in ex)/len(ex) - uy*2.5)
        opts += [p, back]
    tee = min(opts, key=lambda p: abs(hlen(p)-tgt)); line[0] = list(tee)
    L = sum(math.dist(line[i], line[i+1]) for i in range(len(line)-1))
    ux, uy = line[1][0]-tee[0], line[1][1]-tee[1]; ul = math.hypot(ux, uy); ux /= ul; uy /= ul
    ds = [(yb-y)*.9144 for y in yfwd]
    cs = [(tee[0]+ux*d, tee[1]+uy*d) for d in ds]
    lens = [round(L)] + [max(40, round(L - d)) for d in ds]
    mk = {'w': [round(tee[0], 2), round(tee[1], 2)]}
    dz = gz(*gc) - gz(*tee); bits = []
    if abs(dz) >= 3: bits.append(f"plays {abs(round(dz))} m {'uphill' if dz > 0 else 'downhill'}")
    holes.append({'par': par, 'hcp': hcp, 'len': round(L), 'lens': lens, 'tee': [round(tee[0], 2), round(tee[1], 2)], 'green': [round(gc[0], 2), round(gc[1], 2)],
                  'line': [[round(p[0], 2), round(p[1], 2)] for p in line], 'mk': mk, 'desc': ' · '.join(bits)})
    xs = [p[0] for p in g]; ys_ = [p[1] for p in g]; a0 = min(xs)-7; b0_ = min(ys_)-7; s = 1.5
    gnx = int((max(xs)+7-a0)/s)+1; gny = int((max(ys_)+7-b0_)/s)+1
    alti[ref-1] = {'e0': round(a0, 2), 'n0': round(b0_, 2), 's': s, 'nx': gnx, 'ny': gny, 'z': [round((gz(a0+i*s, b0_+j*s) - Z0)*100) for j in range(gny) for i in range(gnx)]}
    print(ref, par, 'len', round(L), 'card', round(tgt), lens, holes[-1]['desc'])
print('total', sum(h['len'] for h in holes), 'card', round(sum(CARD[r][2] for r in CARD)*.9144))
feat['tee'] = enc_polys([[t] for t in tee_polys])
# ---------------- trees from the canopy height model: Monterey cypress (7), Monterey pine (8), coast live oak (0), scrub (1)
MH = CHM.copy()
BLD = [b for b in FT['buildings'] if len(b) > 3 and inside_box(b, -40)]
bm = raster(BLD, 3)
MH = np.where(bm, 0, np.clip(MH, 0, 45)); MH[SEAM | ROCKM] = 0
def _vn(wl, seed):
    r_ = np.random.default_rng(seed); g_ = r_.standard_normal((int(MH_/wl)+3, int(MW_/wl)+3))
    from scipy.ndimage import zoom as _z
    return _z(g_, (MH_/(g_.shape[0]-3), MW_/(g_.shape[1]-3)), order=3)[:MH_, :MW_]
_n = ndi.gaussian_filter(_vn(60, 5), 1.5); STAND = 1/(1+np.exp(-(_n/ _n.std() - .7)*4))   # conifer stands, patches 60-120 m across
Hs = ndi.gaussian_filter(MH, 1.2)
mx = ndi.maximum_filter(Hs, size=5); mn = ndi.minimum_filter(Hs, size=9)
pk = (Hs == mx) & (Hs >= 2.5) & (Hs - mn > 1.0)
js, is_ = np.nonzero(pk); trees = []
def kind_of(hgt, e_, n_, j, i, d=8.0):
    if KEY == 'eisenhower':
        # the Front Range foothills at the Air Force Academy: ponderosa pine on the ridges and through the course, tall with an open, rounded crown on a bare
        # orange trunk (4); Douglas fir in the cooler draws and Rocky Mountain juniper on the dry slopes (2); Gambel oak in dense thickets and small clumps (1, 0 when
        # it grows up as a tree); narrowleaf cottonwood by the ponds (0)
        if hgt < 4.0: return 1
        if hgt < 8 and d < hgt*.75: return 2 if STAND[j, i] > .5 else 0
        if hgt < 8: return 0
        if STAND[j, i] > .7 and d < hgt*.6: return 2
        return 4
    if KEY == 'sentryworld':
        # the central Wisconsin sand plain: red and white pine in planted stands and along the fairways (2: tall, a narrow crown for its height), paper birch
        # (the "native birches" of the club's own description; 6: slender, mid-height, white bark), northern pin oak, red oak, red and sugar maple (0), hazel and
        # dogwood in the understorey (1)
        if hgt < 4.0: return 1
        if 7 < hgt < 17 and d < 6.5 and STAND[j, i] < .25: return 6
        if hgt > 9 and (d < hgt*.7 or STAND[j, i] > .45): return 2
        return 0
    if KEY == 'sawgrass':
        # the coastal flatwoods of north-east Florida: slash and loblolly pine, tall with a high, open crown (4); cabbage palms (sabal palmetto, the state tree) on the
        # edges of the lagoons and in clumps along the fairways (9: a slim grey trunk, a round head of fan fronds); live oak and laurel oak, wide and dark, hung with
        # Spanish moss (0); saw palmetto, wax myrtle and yaupon in the understorey (1)
        if hgt < 4.0: return 1
        if hgt > 12 and d < hgt*.95: return 4
        if 5 < hgt < 14 and d < 8 and (STAND[j, i] < .4 or hgt < 9): return 9
        return 0
    if KEY == 'fieldsranch':
        # the Blackland Prairie meets the Cross Timbers along Panther Creek: post oak, cedar elm, hackberry, pecan and bois d'arc (0), eastern red cedar
        # spreading over the old pasture in dark cones (2), and mid-height cedar elms and black willows on the creek banks (6), roughleaf dogwood, sumac and yaupon thickets (1)
        if hgt < 4.0: return 1
        if hgt < 10 and (STAND[j, i] > .45 or d < hgt*.55): return 2
        if 6 < hgt < 12 and STAND[j, i] < .15 and d < 6: return 6
        return 0
    if KEY == 'ledgeview':
        # Fox River Valley parkland: planted Norway, white and Colorado spruce and white pine (2: tall, a narrow crown for its height), sugar and silver maple, green ash, basswood and bur oak (0),
        # quaking aspen and paper birch on the edges of the woods (6: slender, mid-height), lilac, dogwood and buckthorn (1)
        if hgt < 4.0: return 1
        if hgt > 9 and (d < hgt*.66 or (STAND[j, i] > .5 and d < hgt*.8)): return 2
        if 7 < hgt < 15 and d < 6.5 and STAND[j, i] < .2: return 6
        return 0
    if KEY == 'westminster':
        # Maryland Piedmont: tulip poplar, red and white oak, red maple, sweetgum, black walnut (0); eastern red cedar and Virginia pine in the old fence rows (2); hedges (1)
        if hgt < 4.5: return 1
        if hgt < 16 and STAND[j, i] > .55: return 2
        return 0
    # the Loess Hills: eastern red cedar spreading over the bluffs (2, short and narrow), bur oak on the ridges and cottonwood by the water (0), sumac and dogwood thickets (1)
    if hgt < 3.5: return 1
    if hgt < 11 and (STAND[j, i] > .35 or hgt < 7): return 2
    return 0
for j, i in zip(js, is_):
    hgt = float(MH[max(0, j-1):j+2, max(0, i-1):i+2].max()); half = .55*hgt; rs = []
    for k in range(8):
        a_ = k*math.pi/4; r = 1
        while r < 10:
            jj = int(round(j+math.sin(a_)*r)); ii = int(round(i+math.cos(a_)*r))
            if jj < 0 or ii < 0 or jj >= MH_ or ii >= MW_ or Hs[jj, ii] < max(2.0, half): break
            r += 1
        rs.append(r)
    d = max(3.0, min(16.0, (2*float(np.mean(rs))+0.6)*1.15)); e = ME0 + i + .5; n = MN0 + j + .5
    trees.append((e, n, d, kind_of(hgt, e, n, j, i, d), hgt))
rng = np.random.default_rng(7); tk = cKDTree(np.array([(t[0], t[1]) for t in trees])); fill = []
FILL = 11.0 if KEY == 'fieldsranch' else 9.0 if KEY == 'sawgrass' else 7.0   # (Fields Ranch: the creek woods are open bottomland, not closed forest)
for jn in np.arange(4, MH_-4, FILL):
    for ie in np.arange(4, MW_-4, FILL):
        j = int(jn + rng.uniform(-3, 3)); i = int(ie + rng.uniform(-3, 3)); hh = float(Hs[j, i])
        if hh < 7.0: continue
        e = ME0 + i + .5; n = MN0 + j + .5
        if tk.query((e, n))[0] < 4.0: continue
        fill.append((e, n, 6.5 + rng.uniform(0, 4), kind_of(hh, e, n, j, i, 14.0), min(38.0, hh)))   # (the woodland fill: the maple-basswood woods)
trees += fill
trees = [t for t in trees if ME0 + 30 < t[0] < ME0 + MW_ - 30 and MN0 + 30 < t[1] < MN0 + MH_ - 30]
mown_t = ndi.binary_erosion(raster(FAIR + ALLG + TEES, 0), iterations=1)
def chute(e, n):
    for h in holes:
        t = h['tee']; nx_ = h['line'][1]; dx, dy = nx_[0]-t[0], nx_[1]-t[1]; L_ = math.hypot(dx, dy) or 1; ux, uy = dx/L_, dy/L_
        a_ = (e-t[0])*ux + (n-t[1])*uy; b_ = abs(-(e-t[0])*uy + (n-t[1])*ux)
        if -12 < a_ < 75 and b_ < 9 + .1*max(0, a_): return True
    return False
wet = raster(PONDS + [c[0] for c in creek_polys], 1) | ndi.binary_dilation(SEAM, iterations=2)
n0_ = len(trees)
trees = [t for t in trees if not mown_t[int(t[1]-MN0), int(t[0]-ME0)] and not chute(t[0], t[1]) and not wet[int(t[1]-MN0), int(t[0]-ME0)]]
print('trees cleared off mown ground, tee chutes and water', n0_ - len(trees))
# ---------------- grandstands round the greens (Sawgrass: the stadium course; spectator mounds and grandstands at the 16th, 17th and 18th, a stand at every other green):
# [e, n, bearing the seats face (degrees, east = 0), length, rows, hole index]. A stand sits clear of the mown ground, the sand, the water and every hole's line of play
STANDS = []
if KEY == 'sawgrass':
    mownS = raster(FAIR + ALLG + TEES + SAND, 4) | raster(PONDS, 2)
    Hm = ndi.gaussian_filter(GND, 2)
    WANT = {16: 3, 17: 3, 15: 2, 12: 2, 13: 2, 9: 2}
    def _clear(e, n, br, L, D):
        ca, sa = math.cos(br), math.sin(br); zs = []
        for a_ in np.linspace(-L/2, L/2, int(L/2)+1):
            for b_ in np.linspace(0, -D, int(D/1.5)+2):       # (the seats face along br, the stand reaches back from its front edge)
                x = e + ca*b_ - sa*a_; y = n + sa*b_ + ca*a_; i_, j_ = int(x-ME0), int(y-MN0)
                if not (40 <= i_ < MW_-40 and 40 <= j_ < MH_-40) or mownS[j_, i_] or not _inb[j_, i_]: return None
                for hh in holes:
                    ln = hh['line']
                    for k in range(len(ln)-1):
                        if dseg((x, y), ln[k], ln[k+1]) < 16: return None
                zs.append(Hm[j_, i_])
        return float(np.ptp(zs))
    def dseg(p, a, b):
        dx, dy = b[0]-a[0], b[1]-a[1]; t = max(0, min(1, ((p[0]-a[0])*dx + (p[1]-a[1])*dy)/(dx*dx + dy*dy or 1))); return math.dist(p, (a[0]+t*dx, a[1]+t*dy))
    for hi, hh in enumerate(holes):
        gc = hh['green']; want = WANT.get(hi, 1); got = []
        cands = []
        for r_ in range(22, 56, 3):
            for ad in range(0, 360, 8):
                a = math.radians(ad); e = gc[0] + math.cos(a)*r_; n = gc[1] + math.sin(a)*r_; br = math.atan2(gc[1]-n, gc[0]-e)
                for L, rows in ((40, 10), (30, 8), (22, 7), (16, 6)):
                    if hi < 15 and L > 30: continue
                    D = rows*.9 + 1.5; sl = _clear(e, n, br, L, D)
                    if sl is None or sl > 2.5: continue
                    cands.append((r_ - L*.35 - rows*.5 + sl*3, e, n, br, L, rows)); break
        cands.sort()
        for c in cands:
            if len(got) >= want: break
            if any(math.dist(c[1:3], g[:2]) < (c[4] + g[3])/2 + 6 for g in got + STANDS): continue
            got.append([round(c[1], 1), round(c[2], 1), round(math.degrees(c[3])), c[4], c[5], hi])
        STANDS += got
        print('hole', hi+1, 'stands', [(g[3], g[4]) for g in got])
    def _under(t):
        for g in STANDS:
            br = math.radians(g[2]); dx, dy = t[0]-g[0], t[1]-g[1]; f = dx*math.cos(br) + dy*math.sin(br); s_ = -dx*math.sin(br) + dy*math.cos(br)
            if -g[4]*.9 - 5 < f < 6 and abs(s_) < g[3]/2 + 4: return True
        return False
    n1_ = len(trees); trees = [t for t in trees if not _under(t)]; print('trees cleared off the stands', n1_ - len(trees))
print('trees', len(trees), 'kinds', collections.Counter(t[3] for t in trees))
# ---------------- wildflowers (goldenrod, asters, Queen Anne's lace) in the rough along the edges of the mown ground, and in the old fields
GR = {'e0': e0 - 100, 'n0': n0 - 100, 'res': 2, 'W': math.ceil((nx*de + 200)/2), 'H': math.ceil((ny*de + 200)/2)}
mown = raster(FAIR + ALLG + TEES + SAND + paths, 3) | wet
inb = raster([bnd], 0)
dmown = ndi.distance_transform_edt(~mown)
band = (dmown > 10) & (dmown < 40) & ~mown & (MH < 2.5) & inb   # (Ledgeview, Fields Ranch: the meadows stand back from the mown ground, in patches)
rr_ = np.random.default_rng(11); jj, ii = np.nonzero(band); keep = []
_mead = 1/(1+np.exp(-(ndi.gaussian_filter(_vn(45, 9), 1.5)/ndi.gaussian_filter(_vn(45, 9), 1.5).std() - .4)*4))   # meadow patches 45-90 m across
for k in rr_.permutation(len(jj))[:80000]:
    if rr_.random() > .05: continue
    if KEY in ('ledgeview', 'fieldsranch') and (rr_.random() > .3 or _mead[jj[k], ii[k]] < .2): continue
    keep.append((ME0 + ii[k] + .5, MN0 + jj[k] + .5))
# SentryWorld: the flower beds round the 16th green (OSM landuse=flowerbed; the club plants some 33,000 annuals there each year): dense, on a 1.4 m lattice
FBED = [w['pts'][:-1] for w in O.get('flowerbed', [])]
fbm = raster(FBED, 0) & ~raster(ALLG + SAND, 1)
for jn in np.arange(0, MH_, 1.4):
    for ie in np.arange(0, MW_, 1.4):
        j = int(jn + rr_.uniform(-.4, .4)); i = int(ie + rr_.uniform(-.4, .4))
        if 0 <= j < MH_ and 0 <= i < MW_ and fbm[j, i]: keep.append((ME0 + i + .5, MN0 + j + .5, 1))
keep = [k_ if len(k_) == 3 else (k_[0], k_[1], 0) for k_ in keep]
print('flower bed plants', sum(1 for k_ in keep if k_[2]))
fk = cKDTree(np.array([k_[:2] for k_ in keep])); dead = set(); fl = []
for i, p in enumerate(keep):
    if i in dead: continue
    fl.append(p)
    if not p[2]: dead.update(fk.query_ball_point(p[:2], 2.6))
fl_out = []; COLS = [0, 0, 0, 1, 1, 2, 3]       # (index into the course's own late-flower table in index.html)
for (e, n, bed) in fl: fl_out += [e*10, n*10, (.9 + rr_.random()*1.1)*10 if not bed else (.8 + rr_.random()*.5)*10, COLS[int(rr_.integers(len(COLS)))] if not bed else 4 + int(((e//7) + (n//7)) % 4)]   # (bed: colours 4-7, in drifts 7 m across)
print('wildflower patches', len(fl))
tarr = []
for e, n, d, kind, h_ in trees: tarr += [e*10, n*10, d*10, kind*1000 + min(99.9, h_)*10]
forest = [[w['pts']] for w in O.get('forest_wood', []) if len(w['pts']) > 3 and inside_box(w['pts'], 300)]
zmin = math.floor(min(zdem))
HEAD = {'name': NAME, 'origin': [LAT0, LON0], 'mounds': [], 'bridges': BRIDGES, 'stands': STANDS, 'holes': holes, 'ntrees': len(trees), 'z0': Z0, 'gr': GR}
REST = {'relief': D_RELIEF, 'dem': {'e0': e0, 'n0': n0, 'de': de, 'dn': de, 'nx': nx, 'ny': ny, 'zb': float(zmin), 'data': i16([(z-zmin)*100 for z in zdem])},
  'feat': feat, 'trees': i16(tarr), 'forest': enc_polys(forest), 'orchard': enc_polys([]), 'boundary': enc_polys([[bnd]]),
  'ditch': enc_lines([]), 'rail': enc_lines([]), 'buildings': enc_polys([[b] for b in BLD]), 'cover': enc_polys([[[(ME0, MN0), (ME0+MW_//2, MN0), (ME0+MW_, MN0), (ME0+MW_, MN0+MH_), (ME0+MW_//2, MN0+MH_), (ME0, MN0+MH_)]]]),
  'streams': enc_lines([]), 'straw': i16([]), 'flowers': i16(fl_out), 'alti': alti}
open('rd_head.js', 'w').write('const RD_' + KEY.upper() + ' = ' + json.dumps(HEAD, separators=(',', ':')) + ';')
open('data-' + KEY + '.js', 'w').write('Object.assign(RD_' + KEY.upper() + ',' + json.dumps(REST, separators=(',', ':')) + ');RDS.' + KEY + '.alti=RD_' + KEY.upper() + '.alti;')
print({k: len(json.dumps(v)) for k, v in REST.items()}, 'head', len(json.dumps(HEAD)), 'buildings', len(BLD), 'zmin', zmin, max(zdem))
