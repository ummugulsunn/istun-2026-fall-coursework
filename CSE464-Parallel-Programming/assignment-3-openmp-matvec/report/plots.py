import json, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
d = json.load(open(sys.argv[1])); out = sys.argv[2]
ser = d['serial']; T = [1, 2, 4, 8, 16]
R = {int(k): v for k, v in d['rows'].items()}
plt.rcParams.update({'font.family': ['Helvetica Neue', 'DejaVu Sans'], 'font.size': 11,
  'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True, 'axes.grid.axis': 'y',
  'grid.color': '#D2D9E3', 'axes.axisbelow': True, 'savefig.dpi': 200})
S = [('basic', 'basic (no schedule)', '#9AA5B5'), ('static', 'static', '#1F6FB2'),
     ('dynamic', 'dynamic, 4', '#E2802F'), ('guided', 'guided', '#13233F')]
# time
fig, ax = plt.subplots(figsize=(7, 3.6)); w = 0.2
for i, (k, lab, c) in enumerate(S):
    xs = [j + (i - 1.5) * w for j in range(5)]
    ax.bar(xs, [R[t][k] for t in T], w * 0.92, color=c, label=lab)
ax.axhline(ser, color='#586378', ls='--', lw=1)
ax.text(4.45, ser + 0.12, f'serial {ser:.3f} ms', ha='right', fontsize=9, color='#586378')
ax.set_xticks(range(5)); ax.set_xticklabels([f'{t}' for t in T])
ax.set_xlabel('number of threads'); ax.set_ylabel('execution time (ms)'); ax.set_ylim(0, ser * 1.15)
ax.legend(frameon=False, ncol=4, fontsize=9, loc='upper center', bbox_to_anchor=(0.5, 1.13))
fig.tight_layout(); fig.savefig(f'{out}/fig_time.png'); plt.close(fig)
# speedup
fig, ax = plt.subplots(figsize=(7, 3.8))
ax.axvspan(4, 8, color='#F7E6D6', lw=0, zorder=0); ax.axvspan(8, 16, color='#ECEFF3', lw=0, zorder=0)
ax.text(5.66, 0.4, 'efficiency\ncores', ha='center', fontsize=8.5, color='#9A5418')
ax.text(11.3, 0.4, 'more threads\nthan cores', ha='center', fontsize=8.5, color='#586378')
ax.plot(T, T, color='#586378', ls='--', lw=1, label='ideal')
for k, lab, c in S:
    ax.plot(T, [ser / R[t][k] for t in T], 'o-', color=c, lw=2, ms=5, label=lab)
ax.set_xscale('log', base=2); ax.set_xticks(T); ax.set_xticklabels([str(t) for t in T])
ax.set_ylim(0, 9); ax.set_xlabel('number of threads'); ax.set_ylabel(r'speedup  $S = T_{serial}\,/\,T_{parallel}$')
ax.legend(frameon=False, fontsize=9, loc='upper left'); ax.grid(axis='x', visible=False)
fig.tight_layout(); fig.savefig(f'{out}/fig_speedup.png'); plt.close(fig)
print('ok')
