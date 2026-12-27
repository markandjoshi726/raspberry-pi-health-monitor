"""Optional desktop plot. Run with matplotlib installed."""
from pathlib import Path

import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np

from demo import optical_inputs, run_demo


def render():
    mpl.rcParams.update({'svg.fonttype': 'none', 'svg.hashsalt': 'pi-demo',
                         'font.family': 'DejaVu Sans', 'font.size': 11})
    signals = optical_inputs()
    results = run_demo()['optical']
    fig, axes = plt.subplots(3, 1, figsize=(10, 5.3), sharex=True, sharey=True)
    fig.subplots_adjust(left=.09, right=.70, top=.80, bottom=.14, hspace=.35)
    fig.text(.035, .91, 'Synthetic optical signals', fontsize=18, weight='bold', color='#142d43')
    fig.text(.035, .845, 'First 4 seconds shown   /   12 seconds analysed at 100 Hz', color='#405969')
    for ax, key, title in zip(axes, ('steady', 'flat', 'mismatch'),
                              ('Aligned channels', 'Flat signal', 'Opposite phase')):
        data = signals[key][:401]
        t = np.arange(len(data)) / 100
        for series, base, label, colour in zip(data.T, (20000, 15000),
                                                ('Infrared', 'Red'), ('#036c83', '#be442f')):
            ax.plot(t, series - base, lw=2, label=label, color=colour)
        ax.set(xlim=(0, 4), ylim=(-1250, 1250), yticks=[-1000, 0, 1000])
        ax.set_facecolor('#f3f7fa')
        ax.grid(axis='x', color='#dbe4eb')
        ax.set_axisbelow(True)
        ax.spines[:].set_visible(False)
        ax.tick_params(length=0, pad=5, colors='#405969', labelsize=9)
        bpm = results[key]['pulse_bpm']
        outcome = f'{bpm:.1f} bpm' if bpm is not None else 'Estimate withheld'
        ax.text(1.04, .6, title, transform=ax.transAxes, weight='bold', color='#142d43')
        ax.text(1.04, .25, outcome, transform=ax.transAxes, color='#405969')
    axes[0].legend(loc='lower right', bbox_to_anchor=(1.44, 1.24), frameon=False, ncol=2)
    axes[-1].set_xlabel('Time (seconds)', color='#405969')
    fig.text(.74, .044, 'Counts relative to baseline', fontsize=10, color='#405969')
    fig.savefig(Path(__file__).with_name('demo.svg'), metadata={'Date': None})
    plt.close(fig)


if __name__ == '__main__':
    render()
