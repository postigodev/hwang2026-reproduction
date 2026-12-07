#!/usr/bin/env python3
"""Render two paper-style figures from the public aggregate audit CSVs."""
import argparse
import csv
import os
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.ticker import PercentFormatter, MaxNLocator
from matplotlib.lines import Line2D

BLUE = '#87cde5'
NAVY = '#25258c'
GRAY = '#bcbcbc'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'font.size': 12,
                     'axes.spines.top': False, 'axes.spines.right': False,
                     'axes.linewidth': 0.8, 'axes.labelcolor': 'black',
                     'xtick.color': 'black', 'ytick.color': 'black',
                     'figure.facecolor': 'white', 'axes.facecolor': 'white',
                     'svg.hashsalt': 'hwang-audit', 'pdf.fonttype': 42})


def rows(path):
    with path.open(newline='', encoding='utf-8') as f:
        return list(csv.DictReader(f))


def export(fig, out, name):
    for ext in ('png', 'svg', 'pdf'):
        metadata = {'Date': None} if ext == 'svg' else ({'CreationDate': None, 'ModDate': None} if ext == 'pdf' else {})
        fig.savefig(out / f'{name}.{ext}', dpi=320, facecolor='white', metadata=metadata)
    plt.close(fig)


def alignment(evidence, out):
    data = rows(evidence / 'alignment-statistics.csv')
    layers = [('cash', 'Financial'), ('material', 'Material'), ('help', 'Labor')]
    values = {}
    for row in data:
        values[row['layer'], row['covariate']] = int(row['wrong_tie_values']), int(row['ties'])
    fig, axes = plt.subplots(2, 1, figsize=(8, 10))
    fig.subplots_adjust(left=.19, right=.94, top=.84, bottom=.15, hspace=.56)
    fig.text(.08, .95, 'Covariate alignment discrepancies', fontsize=20, weight='bold', va='top')
    fig.text(.08, .897, 'Observed directed support ties with changed covariate values', fontsize=11.8, va='top')
    for ax, cov, label in zip(axes, ('distance', 'kinship'), ('Distance', 'Kinship')):
        pairs = [values[k, cov] for k, _ in layers]
        assert all(0 <= n <= d and d > 0 for n, d in pairs)
        total = sum(n for n, d in pairs), sum(d for n, d in pairs)
        names = [label for _, label in layers] + ['All layers']
        pairs.append(total)
        y = list(range(len(pairs)))
        ax.barh(y, [1]*len(y), color='#eeeeee', height=.48)
        ax.barh(y, [n/d for n,d in pairs], color=[BLUE]*3+[NAVY], height=.48)
        for i, (n, d) in enumerate(pairs):
            ax.text(1.025, i, f'{n/d:.1%}  ({n}/{d})', va='center', fontsize=10.5)
        ax.set(yticks=y, yticklabels=names, xlim=(0, 1.39), ylim=(3.6, -.6))
        ax.set_xticks([0,.25,.5,.75,1]); ax.xaxis.set_major_formatter(PercentFormatter(1))
        ax.spines[['left','bottom']].set_visible(False)
        ax.tick_params(axis='both', length=0)
        ax.set_title(label, loc='left', weight='bold', pad=12)
    fig.text(.08, .075, 'Denominator: observed tie incidences across the three layers (N = 546).\nA tie may be counted in both covariates; the categories are not additive.', fontsize=10, va='top', linespacing=1.5)
    export(fig, out, 'alignment-social')


def covariates(evidence, out):
    data = rows(evidence / 'coefficient-comparison.csv')
    fig, axes = plt.subplots(2, 1, figsize=(8, 10))
    fig.subplots_adjust(left=.14, right=.91, top=.80, bottom=.19, hspace=.58)
    fig.text(.08, .95, 'Conditional model sensitivity', fontsize=21, weight='bold', va='top')
    fig.text(.08, .897, 'Multilayer ERGM estimates before and after household-ID alignment', fontsize=11.5, va='top')
    fig.legend(handles=[Line2D([0],[0],color=GRAY,marker='o',label='Released positional fit'),
                        Line2D([0],[0],color=NAVY,marker='s',label='ID-aligned fit')],
               loc='upper left', bbox_to_anchor=(.068,.866), frameon=False, ncol=2, fontsize=11)
    for ax, suffix, label, scale in zip(axes, ('distance','kin_network'), ('Distance','Kinship'), (1,1)):
        matches = [r for r in data if r['term'].endswith('edgecov.'+suffix)]
        assert len(matches) == 1
        row = matches[0]
        ax.axvline(0, color='#999999', linestyle='--', linewidth=.9)
        for y, prefix, color, marker in [(1,'released',GRAY,'o'),(0,'aligned',NAVY,'s')]:
            est, lo, hi = (float(row[prefix+'_'+k])*scale for k in ('estimate','lower','upper'))
            assert lo <= est <= hi
            ax.errorbar(est,y,xerr=[[est-lo],[hi-est]],fmt=marker,color=color,markersize=8,capsize=4,lw=2)
            fmt = '.5f' if suffix == 'distance' else '.2f'
            ax.annotate(f'{est:{fmt}}  [{lo:{fmt}}, {hi:{fmt}}]', (est,y), xytext=(0,13), textcoords='offset points', ha='center', fontsize=10, color='black')
        ax.margins(x=.20); ax.set_ylim(-.45,1.65); ax.set_yticks([])
        ax.spines['left'].set_visible(False)
        ax.set_title(label, loc='left', weight='bold', pad=8)
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.set_xlabel('ERGM coefficient (log-odds scale)')
    fig.text(.08,.105,'Points are fitted coefficients; horizontal lines show 95% Wald intervals.\nSaved chain diagnostics leave global mixing uncertain.\nThe comparison does not establish which ordering was used in the published analysis.', fontsize=10, va='top', linespacing=1.45)
    export(fig, out, 'covariates-social')


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--evidence', type=Path, default=Path('audit/evidence'))
    p.add_argument('--out', type=Path, default=Path('figures'))
    args = p.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    alignment(args.evidence, args.out)
    covariates(args.evidence, args.out)


if __name__ == '__main__':
    main()
