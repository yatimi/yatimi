"""Regenerate local assets and version links from GitHub or an offline snapshot."""
import argparse
import json
from pathlib import Path
import re
from urllib.parse import quote

import carbon
import snapshot


def update(markdown, data):
    if len(data['days']) != 30:
        raise ValueError('Expected thirty days.')
    def replace(src, begin, end, value):
        if src.count(begin) != 1 or src.count(end) != 1:
            raise ValueError(f'Check README markers for {begin}')
        before, tail = src.split(begin)
        _, after = tail.split(end)
        return before + begin + value + end + after
    for name in ('UnveilKit', 'FinAI'):
        tag = data['latest'][name]['tag']
        if not re.fullmatch(r'[A-Za-z0-9.+_-]+',tag):
            raise ValueError('Unexpected tag format.')
        label = 'v' + tag if tag[0].isdigit() else tag
        link = f'[{label}](https://github.com/yatimi/{name}/releases/tag/{quote(tag,safe="")})'
        markdown = replace(markdown, f'<!-- version:{name} -->', f'<!-- /version:{name} -->', link)
    return markdown


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--snapshot',type=Path,help='Read local public data instead of querying GitHub.')
    args = parser.parse_args()
    data = json.loads(args.snapshot.read_text()) if args.snapshot else snapshot.collect()
    path = carbon.ROOT / 'README.md'
    result = update(path.read_text(), data)
    carbon.generate(data)
    path.write_text(result)
