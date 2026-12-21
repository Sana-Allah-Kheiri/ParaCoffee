#!/usr/bin/env python3
"""Render the standalone GitHub Pages edition with Django's shared templates."""
import argparse
import os
from pathlib import Path
import shutil
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'paracoffee.settings')


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=ROOT / 'site')
    parser.add_argument('--character-art', action='store_true', help='Include user-supplied images only if cleared for public use.')
    args = parser.parse_args()
    import django
    django.setup()
    from django.template.loader import render_to_string
    from lab.views import page_context

    output = args.output.resolve()
    if output.exists() and (not output.is_dir() or any(output.iterdir())):
        parser.error(f'use an empty or new output directory: {output}')
    source = ROOT / 'lab/static/lab'
    portraits = ('rick.webp', 'morty.webp')
    if args.character_art and not all((source / 'art' / name).is_file() for name in portraits):
        parser.error('character art requires rick.webp and morty.webp in lab/static/lab/art/')
    output.mkdir(parents=True, exist_ok=True)
    assets = output / 'assets/lab'
    assets.mkdir(parents=True)
    for name in ('engine.js', 'ui.js', 'style.css', 'animations.css', 'hero-bg.webp', 'icon.svg'):
        shutil.copy2(source / name, assets / name)
    art_assets = assets / 'art'
    art_assets.mkdir()
    shutil.copy2(source / 'art' / 'right_hero_bg.webp', art_assets)
    if args.character_art:
        for name in portraits:
            shutil.copy2(source / 'art' / name, art_assets)
    html = render_to_string('lab/index.html', page_context(static=True, art=args.character_art))
    (output / 'index.html').write_text(html, encoding='utf-8')
    (output / '.nojekyll').touch()
    print(f'Built standalone site → {output}')


if __name__ == '__main__':
    main()
