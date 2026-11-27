#!/usr/bin/env python3
"""Split a transparent asset sheet using reviewed, explicit pixel regions."""
import argparse
import json
import re
from pathlib import Path
from PIL import Image


def split(sheet_path, regions_path, out_dir):
    image = Image.open(sheet_path)
    if 'A' not in image.getbands():
        raise ValueError('Input has no alpha channel; remove the background first.')
    image = image.convert('RGBA')
    width, height = image.size
    regions = json.loads(Path(regions_path).read_text(encoding='utf-8')).get('regions')
    if not isinstance(regions, list) or not regions:
        raise ValueError('regions must be a nonempty array')
    out = Path(out_dir)
    parsed, names = [], set()
    mask = Image.new('1', (width, height), 0)
    from PIL import ImageDraw
    draw = ImageDraw.Draw(mask)
    for item in regions:
        name, box = item.get('name'), item.get('box')
        if not isinstance(name, str) or not re.fullmatch(r'[\w\-]+', name, re.UNICODE) or name in names:
            raise ValueError(f'invalid or duplicate name: {name!r}')
        if not isinstance(box, list) or len(box) != 4 or any(type(v) is not int for v in box):
            raise ValueError(f'invalid box for {name}')
        x, y, w, h = box
        if w < 3 or h < 3 or x < 0 or y < 0 or x + w > width or y + h > height:
            raise ValueError(f'out-of-bounds or too-small box for {name}')
        for _, (a, b, c, d) in parsed:
            if x < a + c and a < x + w and y < b + d and b < y + h:
                raise ValueError(f'overlapping region: {name}')
        alpha = image.getchannel('A').crop((x, y, x+w, y+h))
        bounds = alpha.getbbox()
        if not bounds:
            raise ValueError(f'empty region: {name}')
        if bounds[0] == 0 or bounds[1] == 0 or bounds[2] == w or bounds[3] == h:
            raise ValueError(f'foreground touches region boundary: {name}')
        if (out / (name + '.png')).exists():
            raise FileExistsError(out / (name + '.png'))
        names.add(name)
        parsed.append((name, (x, y, w, h)))
        draw.rectangle((x, y, x+w-1, y+h-1), fill=1)
    alpha = image.getchannel('A')
    from PIL import ImageChops
    uncovered = ImageChops.multiply(alpha, Image.eval(mask.convert('L'), lambda v: 255-v))
    hist = uncovered.histogram()
    count = sum(hist[1:])
    max_alpha = max((i for i, n in enumerate(hist) if n), default=0)
    if count > 4 or max_alpha > 8:
        raise ValueError(f'uncovered alpha pixels: {count}, max alpha {max_alpha}; inspect regions')
    out.mkdir(parents=True, exist_ok=True)
    for name, (x, y, w, h) in parsed:
        image.crop((x, y, x+w, y+h)).save(out / (name + '.png'))
    report = {'sheet': str(sheet_path), 'size': [width, height], 'regions': [
        {'name': n, 'box': list(b), 'file': str(out / (n + '.png'))} for n, b in parsed],
        'ignored_faint_residue': {'count': count, 'max_alpha': max_alpha}}
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('sheet'); parser.add_argument('regions'); parser.add_argument('output_dir')
    args = parser.parse_args()
    split(args.sheet, args.regions, args.output_dir)
