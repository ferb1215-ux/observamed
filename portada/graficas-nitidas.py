#!/usr/bin/env python3
"""Recompone las graficas existentes como SVG con sus datos originales."""
import json
import pathlib
import re
import textwrap
from decimal import Decimal

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = pathlib.Path(__file__).resolve().parent.parent
BOL = ROOT / 'prototipo/boletines'
plt.rcParams.update({'font.family': 'DejaVu Sans', 'svg.fonttype': 'path'})
INK, TEAL, CORAL, GOLD = '#16292d', '#087d85', '#c8463c', '#bc870c'


def wrap(value, width):
    return '\n'.join(textwrap.wrap(value, width, break_long_words=False, break_on_hyphens=False))


def number(value):
    token = re.search(r'[\d.,]+', value)
    if not token:
        raise ValueError(f'Valor no numerico: {value}')
    return Decimal(token.group().replace('.', '').replace(',', '.'))


def label(ax, x, y, value, size=22, color=INK, width=None, **kwargs):
    return ax.text(x, y, wrap(value, width) if width else value,
                   fontsize=size, color=color, va='top', linespacing=1.3,
                   transform=ax.transAxes, **kwargs)


def make(g):
    kind, _, body = g['spec'].partition('|')
    kind = kind.strip()
    fig = plt.figure(figsize=(14, 8.5), facecolor='white')
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1)
    ax.set_ylim(0, 1)
    ax.axis('off')
    label(ax, .04, .975, g.get('antetitulo', 'Observamed STAR'), size=13, color=TEAL)
    label(ax, .04, .932, g['titular'], size=22, weight='bold', width=62)
    ax.plot([.04, .96], [.795, .795], color='#d8e3e4', lw=1)
    if kind == 'cifra':
        value, _, description = body.partition('::')
        label(ax, .50, .67, value.strip(), size=60, color=TEAL, weight='bold', ha='center')
        label(ax, .50, .48, description.strip(), size=23, width=64, ha='center')
    elif kind == 'contra':
        parts = [p.strip() for p in body.split('::')]
        for x, color, heading, value in [(.26, TEAL, parts[0], parts[1]), (.74, CORAL, parts[2], parts[3])]:
            label(ax, x, .70, heading, size=18, color=color, ha='center', width=30)
            label(ax, x, .57, value, size=34, weight='bold', color=color, ha='center', width=22)
        ax.plot([.50, .50], [.39, .74], color='#d8e3e4', lw=1)
        if len(parts) > 4:
            label(ax, .50, .32, parts[4], size=21, ha='center', width=70)
    elif kind == 'barras':
        parts = [p.strip().split('::', 1) for p in body.split('||') if p.strip()]
        values = [number(value.strip()) for _, value in parts]
        maximum = max(values)
        for i, ((heading, value), amount) in enumerate(zip(parts, values)):
            y = .71 - i * (.43 / max(len(parts) - 1, 1))
            label(ax, .305, y, heading.strip(), size=16, ha='right', width=28)
            ax.add_patch(Rectangle((.33, y - .033), .36 * float(amount / maximum), .033,
                                  color=[TEAL, CORAL, GOLD][i % 3]))
            label(ax, .715, y, value.strip(), size=17, weight='bold', width=25)
    elif kind == 'linea':
        parts = [p.strip().split('::', 1) for p in body.split('||') if p.strip()]
        step = .44 / max(len(parts) - 1, 1)
        for i, (date, value) in enumerate(parts):
            y = .73 - i * step
            label(ax, .055, y, date.strip(), size=17, color=TEAL, weight='bold', width=30)
            label(ax, .45, y, value.strip(), size=19, width=49)
            if i < len(parts) - 1:
                ax.plot([.45, .95], [y - step + .032, y - step + .032], color='#e4ebec', lw=1)
    else:
        raise ValueError(f'Formato no reconocido: {kind}')
    label(ax, .04, .175, g.get('que_significa', ''), size=14, width=117, color='#46565b')
    ax.plot([.04, .96], [.073, .073], color='#d8e3e4', lw=1)
    label(ax, .04, .058, g.get('fuente', ''), size=10, width=145, color='#46565b')
    label(ax, .96, .025, 'OBSERVAMED STAR', size=10, color=TEAL, weight='bold', ha='right')
    return fig


def main():
    count = 0
    for manifest in sorted((ROOT / 'agentes/graficos').glob('*.json')):
        for g in json.loads(manifest.read_text()).get('graficos', []):
            target = (BOL / g['archivo']).with_suffix('.svg')
            target.parent.mkdir(parents=True, exist_ok=True)
            fig = make(g)
            fig.savefig(target, format='svg', metadata={'Title': g['titular'], 'Description': g.get('que_significa', '')})
            plt.close(fig)
            count += 1
    print(f'{count} graficas SVG recompuestas con datos originales')


if __name__ == '__main__':
    main()
