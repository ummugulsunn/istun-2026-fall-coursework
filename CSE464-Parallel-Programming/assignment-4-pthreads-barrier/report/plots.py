import json, sys
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
d = json.load(open(sys.argv[1])); out = sys.argv[2]
T = d['T']; S = d['summary']
plt.rcParams.update({'font.family': ['Helvetica Neue', 'DejaVu Sans'], 'font.size': 11,
  'axes.spines.top': False, 'axes.spines.right': False, 'axes.grid': True,
  'grid.color': '#D2D9E3', 'axes.axisbelow': True, 'savefig.dpi': 200})
C = {'busy': ('#E2802F', 'busy-wait + mutex'), 'cond': ('#1F6FB2', 'condition variable')}
def base(ax, ylabel):
    ax.axvspan(8, 64, color='#ECEFF3', lw=0, zorder=0)
    ax.text(22.6, ax.get_ylim()[1]*0.93, 'more threads than cores (8)', ha='center', fontsize=8.5, color='#586378')
    ax.set_xscale('log', base=2); ax.set_xticks(T); ax.set_xticklabels([str(t) for t in T])
    ax.set_xlabel('number of threads'); ax.set_ylabel(ylabel); ax.grid(axis='x', visible=False)
    ax.legend(frameon=False, fontsize=9, loc='upper left')
for key, ylabel, fname, scale in [('wall', 'execution (wall) time (ms)', 'fig_time.png', 1000),
                                  ('cpu', 'CPU time, all threads (ms)', 'fig_cpu.png', 1000),
                                  ('wait_avg', 'average barrier wait (ms)', 'fig_wait.png', 1000)]:
    fig, ax = plt.subplots(figsize=(7, 3.5))
    top = max(S[a][str(t)][key] for a in C for t in T) * scale * 1.18
    ax.set_ylim(0, top)
    for a, (c, lab) in C.items():
        ax.plot(T, [S[a][str(t)][key] * scale for t in T], 'o-', color=c, lw=2, ms=5, label=lab)
    base(ax, ylabel)
    fig.tight_layout(); fig.savefig(f'{out}/{fname}'); plt.close(fig)
print('ok')
