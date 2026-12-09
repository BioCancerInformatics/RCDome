# -*- coding: utf-8 -*-
# Figure 4 — death core composite (2x2) — regenerated with V028 22-rule (v22) numbers.
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Wedge
import math

NAVY='#0b1020'; GOLD='#FFD700'; ORANGE='#FF9800'; BLUE='#00B0FF'; GREEN='#00E676'; PURPLE='#E040FB'; ORANGE5='#FF6D00'; GREY='#c8c4bf'; TEAL='#14b8a6'

# ── Read the truth matrix (unique pairs) so Figure 3 always matches the frozen data ──
import csv as _csv
_UNIQ = set(); _ROLE = {'MARKER':0,'EXECUTOR':0,'REGULATOR':0,'UNCERTAIN':0,'UNCLASSIFIED':0}; _DIR = {'PROMOTES':0,'PROTECTS':0,'UNCLEAR':0}
_ENTS = {}  # entity -> ontological level (for the dome rim)
_MAT = 'D:/Pré-artigo 5-optosis model/Cellular_Spatial_RCD_manuscript/RCDome_manuscript/RCDome_distribution/data/unified_gene_rcd_matrix_V028.csv'
with open(_MAT, encoding='utf-8-sig', newline='') as _f:
    for _r in _csv.DictReader(_f):
        _k = (_r['gene_symbol'], _r['rcd_form_canonical'])
        _ENTS.setdefault(_k[1], _r.get('rcdome_level',''))
        if _k in _UNIQ: continue
        _UNIQ.add(_k)
        _r_role = _r.get('final_role_v22','')
        _r_dir = _r.get('final_direction_v22','')
        if _r_role in _ROLE: _ROLE[_r_role] += 1
        else: _ROLE['UNCLASSIFIED'] += 1
        if _r_dir in _DIR: _DIR[_r_dir] += 1
_ROLE_VALS = [_ROLE['UNCLASSIFIED'], _ROLE['MARKER'], _ROLE['EXECUTOR'], _ROLE['REGULATOR'], _ROLE['UNCERTAIN']]
_DIR_VALS = [_DIR['PROTECTS'], _DIR['PROMOTES']]
_LVL = {'L1':'#FCBB18','L2':'#5DADE2','L3':'#58D68D','L4':'#AF7AC5','L5':'#F1948A'}
_LVL_NAMES = {'L1':'L1 modalities','L2':'L2 subtypes','L3':'L3 triggers','L4':'L4 Functional/contextual','L5':'L5 Generic/umbrella/taxon'}

fig, axes = plt.subplots(2, 2, figsize=(11.69, 8.27), dpi=600)
fig.patch.set_facecolor('white')

# (a) Role distribution
ax = axes[0,0]
roles=['Unclassified','Marker','Executor','Regulator','Uncertain']; vals=_ROLE_VALS
bars = ax.barh(roles, vals, color=['#e7e5e4', GOLD, ORANGE, BLUE, GREY])
for b,v in zip(bars, vals):
    ax.text(b.get_width()+250, b.get_y()+b.get_height()/2, f'{v:,}', va='center', fontsize=11, color=NAVY, fontweight='bold')
ax.set_xlim(0,18000); ax.set_title('Role distribution (21,568 pairs)', fontsize=13, fontweight='bold', color=NAVY)
ax.spines[['top','right']].set_visible(False); ax.tick_params(colors=NAVY, labelsize=11)

# (b) Mechanistic by level
ax = axes[0,1]
levels=['L1','L2','L3','L4','L5']; pcts=[23.0,15.4,26.5,9.0,9.2]
lcolors=[GOLD,BLUE,GREEN,PURPLE,ORANGE5]
bars = ax.bar(levels, pcts, color=lcolors, width=0.62)
for b,v in zip(bars,pcts):
    ax.text(b.get_x()+b.get_width()/2, v+1.2, f'{v}%', ha='center', fontsize=11, color=NAVY, fontweight='bold')
ax.set_ylim(0,70); ax.set_title('Mechanistically involved, by level (%)', fontsize=13, fontweight='bold', color=NAVY)
ax.spines[['top','right']].set_visible(False); ax.tick_params(colors=NAVY, labelsize=11)

# (c) Direction
ax = axes[1,0]
dirs=['Protects','Promotes']; dvals=_DIR_VALS
bars = ax.barh(dirs, dvals, color=[TEAL, ORANGE])
for b,v in zip(bars,dvals):
    ax.text(b.get_width()+110, b.get_y()+b.get_height()/2, f'{v:,}', va='center', fontsize=11, color=NAVY, fontweight='bold')
ax.set_xlim(0,6800); ax.set_title('Direction among the 3,381 displayed pairs', fontsize=13, fontweight='bold', color=NAVY)
ax.spines[['top','right']].set_visible(False); ax.tick_params(colors=NAVY, labelsize=11)

# (d) The RCDome — role clouds inside a dome, 53 entities at the rim
ax = axes[1,1]
import numpy as _np
import matplotlib.lines as _mlines
_np.random.seed(21)
def _cluster(n, seed, centers):
    rs = _np.random.RandomState(seed); out=[]
    for _ in range(n):
        cx,cy,sx,sy = centers[rs.randint(len(centers))]
        out.append((cx + rs.normal(0,sx), cy + rs.normal(0,sy)))
    return _np.array(out)
_dome_roles = [
    ('UNCERTAIN', _ROLE['UNCERTAIN'], '#8b95a5', [(-0.5,0.5,0.22,0.18),(-0.1,0.35,0.2,0.2),(-0.8,0.4,0.2,0.18)]),
    ('REGULATOR', _ROLE['REGULATOR'], '#3b82f6', [(0.55,0.72,0.2,0.18),(0.68,0.55,0.19,0.2),(0.42,0.62,0.18,0.18)]),
    ('EXECUTOR', _ROLE['EXECUTOR'], '#f97316', [(-0.78,0.24,0.2,0.18),(-0.66,0.1,0.19,0.19),(-0.86,0.06,0.18,0.17)]),
    ('MARKER',   _ROLE['MARKER'],   '#FFD700', [(0.8,0.2,0.19,0.17),(0.9,0.08,0.17,0.18),(0.94,0.28,0.16,0.16)]),
]
for _name, _n, _c, _centers in _dome_roles:
    _pts = _cluster(_n, abs(hash(_name))%997, _centers)
    ax.scatter(_pts[:,0], _pts[:,1] - 0.4, s=4, c=_c, alpha=0.85, linewidths=0)
# dome arc (no baseline) — wide, endpoints touching the bottom
_Rd = 1.7
_th = _np.linspace(0, _np.pi, 300)
ax.plot(_Rd*_np.cos(_th), _Rd*_np.sin(_th) - 0.4, color='#94a3b8', lw=1.1)
# 53 entities on the rim, colored by ontology level (L1 larger)
_ent_items = list(_ENTS.items())
for i, (_e, _lv) in enumerate(_ent_items):
    _ang = _np.pi*(i+0.5)/len(_ent_items)
    _ex = _Rd*_np.cos(_ang); _ey = _Rd*_np.sin(_ang) - 0.4
    _rr = 0.045 if _lv == 'L1' else 0.03
    ax.add_patch(plt.Circle((_ex, _ey), _rr, color=_LVL.get(_lv,'#9ca3af'), ec='none', alpha=0.95))
# cloud labels (small, near each cloud)
for _name, _n, _c, _centers in _dome_roles:
    _cx = _np.mean([c[0] for c in _centers]); _cy = _np.mean([c[1] for c in _centers]) - 0.4
    ax.text(_cx, _cy, _name, ha='center', va='center', fontsize=5.5, color='black', fontweight='bold',
            bbox=dict(boxstyle='round,pad=0.08', fc='white', ec='#9ca3af', lw=0.3, alpha=0.85))
# two legends (small) — level (top-left) + role (top-right)
from collections import Counter as _Counter
_cnt = _Counter(_ENTS.values())
_lvl_handles = [_mlines.Line2D([], [], color=_LVL[L], marker='o', linestyle='None',
                               markersize=(8 if L=='L1' else 5.5), label=f'{_LVL_NAMES[L]} ({_cnt.get(L,0)})')
                for L in ['L1','L2','L3','L4','L5']]
_leg1 = ax.legend(handles=_lvl_handles, loc='upper left', fontsize=5, frameon=False, handlelength=0.4, borderaxespad=0.2)
ax.add_artist(_leg1)
_role_handles = [_mlines.Line2D([], [], color=_c, marker='o', linestyle='None', markersize=3,
                                label=f'{_name} ({_n:,})') for _name, _n, _c, _centers in _dome_roles]
ax.legend(handles=_role_handles, loc='upper right', fontsize=5, frameon=False, handlelength=0.4, borderaxespad=0.2)
ax.set_xlim(-1.85, 1.85); ax.set_ylim(-0.5, 1.55); ax.set_aspect('equal'); ax.axis('off')

plt.tight_layout()

# Panel labels in FIGURE coordinates so (A)/(C) and (B)/(D) align vertically
_posA = axes[0,0].get_position(); _posB = axes[0,1].get_position(); _posC = axes[1,0].get_position()
_labels = [('A', _posA.x0 - 0.02, _posA.y1), ('B', _posB.x0 - 0.02, _posB.y1),
           ('C', _posC.x0 - 0.02, _posC.y1), ('D', _posB.x0 - 0.02, _posC.y1)]
for _l, _x, _y in _labels:
    fig.text(_x - 0.015, _y + 0.008, f'({_l})', fontsize=15, fontweight='bold',
             color=NAVY, va='bottom', ha='left', transform=fig.transFigure)
# Panel D header title (separate, ~2 cm above the dome; aligned with (D); same font as A/B/C)
fig.text(_posB.x0 + _posB.width/2, _posC.y1 + 0.008,
         'RCDome: the core is small, the space is vast',
         fontsize=13, fontweight='bold', color=NAVY, ha='center', va='bottom', transform=fig.transFigure)
out = 'D:/Pré-artigo 5-optosis model/Cellular_Spatial_RCD_manuscript/RCDome_manuscript/Submission FAI/Round R1 reviews/R1 submission folder/Figures_A4/Figure_4_A4'
plt.savefig(out + '.pdf', facecolor='white')
plt.savefig(out + '.png', dpi=600, facecolor='white')
plt.savefig(out + '.tiff', dpi=600, facecolor='white', pil_kwargs={'compression': 'tiff_lzw'})
plt.close()

import os, sys
_ts = os.stat(out + '.pdf').st_mtime
for _e in ['.pdf', '.png', '.tiff']:
    os.utime(out + _e, (_ts, _ts))
if sys.platform == 'win32':
    try:
        import ctypes
        _EPOCH_1601 = 116444736000000000
        _ft = int(_ts * 10_000_000) + _EPOCH_1601
        _k32 = ctypes.windll.kernel32
        for _e in ['.pdf', '.png', '.tiff']:
            _h = _k32.CreateFileW(out + _e, 0x0100, 0, None, 3, 0, None)
            if _h != -1:
                _cft = ctypes.c_ulonglong(_ft)
                _k32.SetFileTime(_h, ctypes.byref(_cft), ctypes.byref(_cft), ctypes.byref(_cft))
                _k32.CloseHandle(_h)
    except Exception:
        pass
print('Figure 4 regenerated (V028 22-rule v22 numbers)')
