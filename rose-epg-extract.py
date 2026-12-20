#!/usr/bin/env python3
"""Runs from a GitHub Action (hourly) and commits one small XMLTV file per channel.
Apps Script then reads the small files from raw.githubusercontent.com.
No 211 MB fetch in Apps Script, free, and it keeps a history in git.
"""
import gzip, sys, urllib.request, xml.etree.ElementTree as ET

SOURCE = 'https://epgshare01.online/epgshare01/epg_ripper_ALL_SOURCES1.xml.gz'
CHANNELS = [
    {'id': 'CN.Arabic.ae', 'out': 'cn_arabic.xml'},
    {'id': 'Nat.Geo.Abu.Dhabi.HD.ae', 'out': 'nat_geo.xml'},
]


def main():
    req = urllib.request.Request(SOURCE, headers={'User-Agent': 'rose-epg-extract/1.0'})
    kept = {c['id']: [] for c in CHANNELS}
    channels = {}
    with urllib.request.urlopen(req, timeout=600) as resp, gzip.GzipFile(fileobj=resp) as gz:
        for event, elem in ET.iterparse(gz, events=('end',)):
            # Only the parent elements are cleared: clearing a child (title, desc) before
            # its <programme> is serialised would write out empty tags.
            if elem.tag == 'channel':
                cid = elem.get('id')
                if cid in kept:
                    channels[cid] = ET.tostring(elem, encoding='unicode').strip()
                elem.clear()
            elif elem.tag == 'programme':
                cid = elem.get('channel')
                if cid in kept:
                    kept[cid].append(ET.tostring(elem, encoding='unicode').strip())
                elem.clear()

    wrote = 0
    for chan in CHANNELS:
        cid, out = chan['id'], chan['out']
        items = kept.get(cid) or []
        if not items:
            print('no programmes for', cid, '- skipped', file=sys.stderr)
            continue
        body = '<?xml version="1.0" encoding="UTF-8"?>\n<tv>\n'
        body += (channels.get(cid, '') + '\n')
        body += '\n'.join(items) + '\n</tv>\n'
        with open(out, 'w', encoding='utf-8') as f:
            f.write(body)
        print('wrote', out, len(items), 'programmes')
        wrote += 1
    return 0 if wrote else 1


if __name__ == '__main__':
    sys.exit(main())
