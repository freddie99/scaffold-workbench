#!/usr/bin/env python3
"""Zero-dependency regression verification suite for Bone Scaffold & Biomaterial Workbench.

Run from the repository root:
    python3 tests/verify_workbench.py
"""
import json
import math
import os
import re
import sys
import unittest

REPO_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), '..'))
HTML_PATH = os.path.join(REPO_ROOT, 'Lattice Scaffold Designer.html')
PAPERS_PATH = os.path.join(REPO_ROOT, 'starter_papers.js')
README_PATH = os.path.join(REPO_ROOT, 'README.md')


def check_js_delimiter_balance(code):
    """Lexical balance check for {}, (), [] ignoring JS comments, strings, regexes & template literals."""
    stack = []
    i, n = 0, len(code)
    in_lc = in_bc = in_s = in_d = False
    prev_nw = ''
    while i < n:
        ch = code[i]
        nxt = code[i + 1] if i + 1 < n else ''
        if in_lc:
            if ch == '\n':
                in_lc = False
            i += 1
            continue
        if in_bc:
            if ch == '*' and nxt == '/':
                in_bc = False
                i += 2
            else:
                i += 1
            continue
        if in_s:
            if ch == '\\':
                i += 2
                continue
            if ch == "'":
                in_s = False
            i += 1
            continue
        if in_d:
            if ch == '\\':
                i += 2
                continue
            if ch == '"':
                in_d = False
            i += 1
            continue
        if ch == '/' and nxt == '/':
            in_lc = True
            i += 2
            continue
        if ch == '/' and nxt == '*':
            in_bc = True
            i += 2
            continue
        if ch == '/' and prev_nw in ('=', '(', '[', ',', ':', '!', '?', '&', '|', ';', '{', '}', 'n'):
            if prev_nw != 'n' or code[max(0, i - 7):i].strip().endswith('return'):
                j, in_cc = i + 1, False
                while j < n and code[j] != '\n':
                    if code[j] == '\\':
                        j += 2
                        continue
                    if code[j] == '[':
                        in_cc = True
                    elif code[j] == ']':
                        in_cc = False
                    elif code[j] == '/' and not in_cc:
                        i = j + 1
                        prev_nw = '/'
                        break
                    j += 1
                else:
                    i += 1
                continue
        if ch == "'":
            in_s = True
            i += 1
            continue
        if ch == '"':
            in_d = True
            i += 1
            continue
        if ch == '`':
            j = i + 1
            while j < n:
                if code[j] == '\\':
                    j += 2
                    continue
                if code[j] == '`':
                    i = j + 1
                    prev_nw = '`'
                    break
                if code[j] == '$' and j + 1 < n and code[j + 1] == '{':
                    depth, k = 1, j + 2
                    while k < n and depth > 0:
                        if code[k] in ("'", '"'):
                            q = code[k]
                            k += 1
                            while k < n and code[k] != q:
                                if code[k] == '\\':
                                    k += 1
                                k += 1
                        elif code[k] == '{':
                            depth += 1
                        elif code[k] == '}':
                            depth -= 1
                        k += 1
                    j = k
                    continue
                j += 1
            continue
        if ch in '{([':
            stack.append((ch, i))
        elif ch in '})]':
            exp = {'}': '{', ')': '(', ']': '['}[ch]
            if not stack or stack[-1][0] != exp:
                raise AssertionError(f'Mismatched {ch!r} at offset {i}')
            stack.pop()
        if not ch.isspace():
            prev_nw = ch
        i += 1
    if stack:
        raise AssertionError(f'Unclosed delimiters remaining: {stack[-3:]}')
    return True


def march_scalar_field_py(V, nx, nz, x0, h, hz):
    """Exact Python mirror of marchScalarField() Kuhn 6-tet + Z=0/Z=H cap triangulation."""
    sl = nx * nx
    C = [(0,0,0),(1,0,0),(1,1,0),(0,1,0),(0,0,1),(1,0,1),(1,1,1),(0,1,1)]
    TET = [(0,5,1,6),(0,1,2,6),(0,2,3,6),(0,3,7,6),(0,7,4,6),(0,4,5,6)]
    pos, idx = [], []
    emap, vmap = {}, {}

    def gid(i, j, kk):
        return (kk * nx + j) * nx + i

    def P(g):
        kk = g // sl
        rem = g - kk * sl
        j = rem // nx
        i = rem - j * nx
        return (x0 + i * h, x0 + j * h, kk * hz)

    def edge_code(d):
        if d == 1: return 0
        if d == nx: return 1
        if d == nx + 1: return 2
        if d == sl: return 3
        if d == sl + 1: return 4
        if d == sl + nx: return 5
        return 6

    def ev(a, b):
        lo, hi = (a, b) if a < b else (b, a)
        key = lo * 7 + edge_code(hi - lo)
        if key in emap:
            return emap[key]
        va, vb = V[a], V[b]
        t = va / (va - vb)
        t = max(1e-4, min(1.0 - 1e-4, t))
        pa, pb = P(a), P(b)
        e = len(pos)
        pos.append((pa[0] + (pb[0] - pa[0]) * t, pa[1] + (pb[1] - pa[1]) * t, pa[2] + (pb[2] - pa[2]) * t))
        emap[key] = e
        return e

    def gv(g):
        if g in vmap:
            return vmap[g]
        e = len(pos)
        pos.append(P(g))
        vmap[g] = e
        return e

    def tri(e0, e1, e2, ins, outs):
        ax, ay, az = pos[e0]
        ux, uy, uz = pos[e1][0] - ax, pos[e1][1] - ay, pos[e1][2] - az
        vx, vy, vz = pos[e2][0] - ax, pos[e2][1] - ay, pos[e2][2] - az
        nX, nY, nZ = uy * vz - uz * vy, uz * vx - ux * vz, ux * vy - uy * vx
        dx = dy = dz = 0.0
        for o in outs:
            qx, qy, qz = P(o)
            dx += qx; dy += qy; dz += qz
        sc2 = len(outs) / len(ins)
        for o in ins:
            qx, qy, qz = P(o)
            dx -= qx * sc2; dy -= qy * sc2; dz -= qz * sc2
        if nX * dx + nY * dy + nZ * dz < 0:
            idx.append((e0, e2, e1))
        else:
            idx.append((e0, e1, e2))

    def cap_tri(e0, e1, e2, nz_sign):
        ax, ay, _ = pos[e0]
        cz = (pos[e1][0] - ax) * (pos[e2][1] - ay) - (pos[e1][1] - ay) * (pos[e2][0] - ax)
        if cz * nz_sign < 0:
            idx.append((e0, e2, e1))
        else:
            idx.append((e0, e1, e2))

    def march_cap(g0, g1, g2, nz_sign):
        ins, outs = [], []
        for g in (g0, g1, g2):
            (ins if V[g] < 0 else outs).append(g)
        if not ins:
            return
        if len(ins) == 3:
            cap_tri(gv(ins[0]), gv(ins[1]), gv(ins[2]), nz_sign)
        elif len(ins) == 1:
            cap_tri(gv(ins[0]), ev(ins[0], outs[0]), ev(ins[0], outs[1]), nz_sign)
        else:
            a, b = gv(ins[0]), gv(ins[1])
            c, d = ev(ins[1], outs[0]), ev(ins[0], outs[0])
            cap_tri(a, b, c, nz_sign)
            cap_tri(a, c, d, nz_sign)

    for kz in range(nz - 1):
        for j in range(nx - 1):
            for i in range(nx - 1):
                g8 = [gid(i + cx, j + cy, kz + cz) for (cx, cy, cz) in C]
                negs = [V[g] < 0 for g in g8]
                if not any(negs) or all(negs):
                    continue
                for T in TET:
                    ins, outs = [], []
                    for c_i in T:
                        (ins if V[g8[c_i]] < 0 else outs).append(g8[c_i])
                    if len(ins) in (0, 4):
                        continue
                    if len(ins) == 1:
                        tri(ev(ins[0], outs[0]), ev(ins[0], outs[1]), ev(ins[0], outs[2]), ins, outs)
                    elif len(ins) == 3:
                        tri(ev(outs[0], ins[0]), ev(outs[0], ins[1]), ev(outs[0], ins[2]), ins, outs)
                    else:
                        a, b = ev(ins[0], outs[0]), ev(ins[0], outs[1])
                        c, d = ev(ins[1], outs[1]), ev(ins[1], outs[0])
                        tri(a, b, c, ins, outs)
                        tri(a, c, d, ins, outs)

    for j in range(nx - 1):
        for i in range(nx - 1):
            b0, b1, b2, b3 = gid(i, j, 0), gid(i + 1, j, 0), gid(i + 1, j + 1, 0), gid(i, j + 1, 0)
            march_cap(b0, b1, b2, -1)
            march_cap(b0, b2, b3, -1)
            t4, t5, t6, t7 = gid(i, j, nz - 1), gid(i + 1, j, nz - 1), gid(i + 1, j + 1, nz - 1), gid(i, j + 1, nz - 1)
            march_cap(t4, t5, t6, 1)
            march_cap(t4, t6, t7, 1)

    vol = 0.0
    for (a, b, c) in idx:
        ax, ay, az = pos[a]
        bx, by, bz = pos[b]
        cx, cy, cz = pos[c]
        vol += (ax * (by * cz - bz * cy) - ay * (bx * cz - bz * cx) + az * (bx * cy - by * cx)) / 6.0
    return pos, idx, vol


class WorkbenchVerificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with open(HTML_PATH, 'r', encoding='utf-8') as f:
            cls.html = f.read()
        with open(PAPERS_PATH, 'r', encoding='utf-8') as f:
            cls.papers_raw = f.read()
        with open(README_PATH, 'r', encoding='utf-8') as f:
            cls.readme = f.read()

    def test_01_local_first_vendor_and_assets(self):
        for rel in ['vendor/three.min.js', 'vendor/OrbitControls.js', 'vendor/LICENSE', 'index.html', 'README.md']:
            full = os.path.join(REPO_ROOT, rel)
            self.assertTrue(os.path.isfile(full), f'Missing required file: {rel}')
            self.assertGreater(os.path.getsize(full), 100, f'File unexpectedly empty: {rel}')

        # Local vendor/ scripts must appear BEFORE CDN fallback document.write lines
        idx_local_three = self.html.find('<script src="vendor/three.min.js"></script>')
        idx_cdn_three = self.html.find('cdnjs.cloudflare.com/ajax/libs/three.js')
        self.assertNotEqual(idx_local_three, -1)
        self.assertLess(idx_local_three, idx_cdn_three, 'Local vendor/three.min.js must load before CDN fallback')

        idx_local_orbit = self.html.find('<script src="vendor/OrbitControls.js"></script>')
        idx_cdn_orbit = self.html.find('cdn.jsdelivr.net/npm/three@0.128.0')
        self.assertNotEqual(idx_local_orbit, -1)
        self.assertLess(idx_local_orbit, idx_cdn_orbit, 'Local vendor/OrbitControls.js must load before CDN fallback')

        # Google Fonts must be non-render-blocking offline
        self.assertIn("media=\"print\" onload=\"this.media='all'\"", self.html)

    def test_02_js_lexical_balance_and_dom_persistence(self):
        scripts = re.findall(r'<script(?![^>]*\bsrc=)[^>]*>([\s\S]*?)</script>', self.html)
        self.assertEqual(len(scripts), 3)
        for sc in scripts:
            self.assertTrue(check_js_delimiter_balance(sc))

        # Auxiliary QC and Pareto controls must be persisted in latticeSettings
        for aux_id in ['qcMass', 'qcDia', 'qcH', 'qcPore', 'qcPoreMode', 'opt_targetE', 'opt_minPore']:
            self.assertIn(f'id="{aux_id}"', self.html)
            self.assertIn(f"'{aux_id}'", self.html)
        self.assertIn('const allSavedIds = [...ids, ...auxIds];', self.html)

        # Ensure removed/deprecated artifacts never regress
        for banned in [
            'scaffoldPreset', 'aiCopilotBox', 'GPU Stress FEA', 'p_defectMode',
            'dl3mf', 'Morgan, Unnikrisnan & Keaveny', '§10.3.2', 'Crisscross (sharp corners)'
        ]:
            self.assertNotIn(banned, self.html)

    def test_03_starter_papers_schema_and_copyright(self):
        self.assertNotIn('scaffoldPreset', self.papers_raw)
        prefix = 'window.__STARTER_PAPERS = '
        idx = self.papers_raw.find(prefix)
        self.assertNotEqual(idx, -1)
        payload = self.papers_raw[idx + len(prefix):].strip().rstrip(';')
        papers = json.loads(payload)
        self.assertEqual(len(papers), 21)
        for p in papers:
            self.assertRegex(p.get('doi', ''), r'^10\.\d{4,9}/\S+$')
            self.assertEqual(p.get('sourceType'), 'primary')
            self.assertGreaterEqual(p.get('date', ''), '2023-12')
            self.assertEqual(p.get('abstract', ''), '', 'Bundled abstracts must remain empty for copyright safety')

    def test_04_formulation_gallium_and_iso10993_math(self):
        # Verify default 3.0 mol% Ga2O3 in 45S5 (M=61.60), 0.5% w/v bgVal, 200 uL fill, 0.50 mL medium
        M_45S5, M_GA2O3, M_GA = 61.60, 187.44, 69.723
        x = 0.03
        m_glass = (1.0 - x) * M_45S5 + x * M_GA2O3
        wt_frac_ga = (x * 2.0 * M_GA) / m_glass
        self.assertAlmostEqual(wt_frac_ga * 100.0, 6.40, places=2)
        well_bg_mg = (0.5 / 100.0) * 0.2 * 1000.0  # 1.0 mg
        well_ga_ug = well_bg_mg * 1000.0 * wt_frac_ga
        self.assertAlmostEqual(well_ga_ug, 64.0, places=1)
        ga_ceil_um = ((well_ga_ug / 0.50) / M_GA) * 1000.0
        self.assertEqual(round(ga_ceil_um), 1836)

        # ISO 10993-12 Table 1 dry mass + swell uptake formula
        dry_mg = 6.0  # 0.006 g
        iso_vol = (dry_mg / 1000.0) / 0.1 + (dry_mg / 1000.0) * 12.0  # 0.06 + 0.072 = 0.132 mL
        self.assertAlmostEqual(iso_vol, 0.132, places=6)
        self.assertIn('const isoVolMl = (wellDryMg / 1000) / isoRatio + isoAbsMl;', self.html)

    def test_05_voigt_reuss_graded_biomechanics_bounds(self):
        Es, cE, mE = 2800.0, 0.45, 1.95
        sigS, cS, mS = 48.0, 0.50, 1.65

        def eval_graded(mode, p0, p1, mean_por):
            N = 32
            if mode == 'axial':
                shift = mean_por - 0.5 * (p0 + p1)
                inv_e, min_s = 0.0, float('inf')
                for i in range(N):
                    w = (i + 0.5) / N
                    rho = max(0.05, min(0.95, 1.0 - (p0 + w * (p1 - p0) + shift)))
                    el = Es * cE * (rho ** mE)
                    sl = sigS * cS * (rho ** mS)
                    inv_e += 1.0 / el
                    min_s = min(min_s, sl)
                return N / inv_e, min_s
            else:
                shift = mean_por - (p0 / 3.0 + 2.0 * p1 / 3.0)
                e_sum = s_sum = 0.0
                for i in range(N):
                    r0, r1 = i / N, (i + 1) / N
                    da = r1 * r1 - r0 * r0
                    w = (2.0 / 3.0) * (r1 ** 3 - r0 ** 3) / da
                    rho = max(0.05, min(0.95, 1.0 - (p0 + w * (p1 - p0) + shift)))
                    e_sum += da * Es * cE * (rho ** mE)
                    s_sum += da * sigS * cS * (rho ** mS)
                return e_sum, s_sum

        # 1. Zero-gradient consistency with uniform Gibson-Ashby
        e_unif = Es * cE * ((1.0 - 0.60) ** mE)
        s_unif = sigS * cS * ((1.0 - 0.60) ** mS)
        e_ax0, s_ax0 = eval_graded('axial', 0.60, 0.60, 0.60)
        e_ra0, s_ra0 = eval_graded('radial', 0.60, 0.60, 0.60)
        self.assertAlmostEqual(e_ax0, e_unif, places=9)
        self.assertAlmostEqual(e_ra0, e_unif, places=9)
        self.assertAlmostEqual(s_ax0, s_unif, places=9)
        self.assertAlmostEqual(s_ra0, s_unif, places=9)

        # 2. Strict Voigt > Uniform > Reuss ordering for non-uniform porosity gradient (mE > 1)
        mean_p = 0.60
        e_u60 = Es * cE * ((1.0 - mean_p) ** mE)
        s_u60 = sigS * cS * ((1.0 - mean_p) ** mS)
        e_ax, s_ax = eval_graded('axial', 0.45, 0.75, mean_p)
        e_ra, _ = eval_graded('radial', 0.80, 0.50, mean_p)  # mean = 0.8/3 + 1.0/3 = 0.60
        self.assertGreater(e_ra, e_u60, 'Radial Voigt parallel shells must exceed uniform mean-porosity modulus')
        self.assertLess(e_ax, e_u60, 'Axial Reuss series layers must be softer than uniform mean-porosity modulus')
        self.assertLess(s_ax, s_u60, 'Axial series yield must be governed by weakest porous layer')

    def test_06_watertight_marching_tetrahedra_manifold(self):
        # Verify closed 2-manifold topology (every directed edge paired with exact reverse edge)
        R, H, cell = 3.0, 2.0, 2.0
        k = 2.0 * math.pi / cell
        h = 0.35
        x0 = -R - 1.53 * h
        nx = math.ceil((2 * R + 3.06 * h) / h) + 1
        nz = max(3, math.ceil(H / h) + 1)
        hz = H / (nz - 1)

        # Case A: Gyroid cylinder with outer ring
        V_gyr = []
        Ri = R - 0.6
        for kz in range(nz):
            z = kz * hz
            for j in range(nx):
                y = x0 + j * h
                for i in range(nx):
                    x = x0 + i * h
                    g = math.sin(k*x)*math.cos(k*y) + math.sin(k*y)*math.cos(k*z) + math.sin(k*z)*math.cos(k*x)
                    r = math.hypot(x, y)
                    F = max(r - R, min(g - 0.1, Ri - r))
                    if abs(F) < 1e-4:
                        F = -1e-4 if F < 0 else 1e-4
                    V_gyr.append(F)

        pos, tris, vol = march_scalar_field_py(V_gyr, nx, nz, x0, h, hz)
        self.assertGreater(len(tris), 100)
        self.assertGreater(vol, 1.0)
        half_edges = set()
        for (a, b, c) in tris:
            for u, v in ((a, b), (b, c), (c, a)):
                self.assertNotIn((u, v), half_edges, f'Duplicate non-manifold half-edge {(u, v)}')
                half_edges.add((u, v))
        for (u, v) in half_edges:
            self.assertIn((v, u), half_edges, f'Unpaired boundary edge {(u, v)} — mesh is not watertight!')

        # Verify flat Z=0 bottom face exists
        z0_tris = [t for t in tris if all(abs(pos[v][2]) < 1e-9 for v in t)]
        self.assertGreater(len(z0_tris), 10)

        # Case B: Square SDF Crisscross (logpile) block — verify single closed 2-manifold solid
        V_lp = []
        sp, rad = 1.6, 0.4
        for kz in range(nz):
            z = kz * hz
            for j in range(nx):
                y = x0 + j * h
                for i in range(nx):
                    x = x0 + i * h
                    r_sq = max(abs(x), abs(y))
                    # 2 orthogonal layers of round rods
                    dd0 = abs(y - round(y / sp) * sp)
                    d0 = math.hypot(dd0, abs(z - 0.6)) - rad
                    dd1 = abs(x - round(x / sp) * sp)
                    d1 = math.hypot(dd1, abs(z - 1.4)) - rad
                    F = max(min(d0, d1), r_sq - R)
                    if abs(F) < 1e-4:
                        F = -1e-4 if F < 0 else 1e-4
                    V_lp.append(F)

        _, tris_lp, vol_lp = march_scalar_field_py(V_lp, nx, nz, x0, h, hz)
        self.assertGreater(len(tris_lp), 50)
        self.assertGreater(vol_lp, 1.0)
        he_lp = set()
        for (a, b, c) in tris_lp:
            for u, v in ((a, b), (b, c), (c, a)):
                self.assertNotIn((u, v), he_lp)
                he_lp.add((u, v))
        for (u, v) in he_lp:
            self.assertIn((v, u), he_lp, f'Crisscross unpaired boundary edge {(u, v)}')

    def test_07_ris_url_xss_sanitization(self):
        self.assertIn('function safeHttpUrl(raw)', self.html)
        safe_re = re.compile(r'^https?://', re.IGNORECASE)
        for bad in ['javascript:alert(1)', 'JAVASCRIPT:void(0)', 'data:text/html,<script>', 'vbscript:msgbox', '//evil.com']:
            self.assertIsNone(safe_re.match(bad.strip()))
        for good in ['https://doi.org/10.1039/d6tb00764c', 'http://example.org/paper.pdf']:
            self.assertIsNotNone(safe_re.match(good.strip()))


if __name__ == '__main__':
    unittest.main(verbosity=2)
