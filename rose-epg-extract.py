#!/usr/bin/env python3
"""Alternative to the worker: run this from a GitHub Action (hourly) and commit the
result. Apps Script then reads the small file from raw.githubusercontent.com.
No 211 MB fetch, no Worker CPU limit, free, and it keeps a history in git.
"""
import gzip, sys, urllib.request, xml.etree.ElementTree as ET

SOURCE = 'https://epgshare01.online/epgshare01/epg_ripper_ALL_SOURCES1.xml.gz'
CHANNELS = ['CN.Arabic.ae']
OUT = 'cn_arabic.xml'

def main():
    req = urllib.request.Request(SOURCE, headers={'User-Agent': 'rose-epg-extract/1.0'})
    kept, channels = [], {}
    with urllib.request.urlopen(req, timeout=300) as resp, gzip.GzipFile(fileobj=resp) as gz:
        for event, elem in ET.iterparse(gz, events=('end',)):
            # Only the parent elements are cleared: clearing a child (title, desc) before
            # its <programme> is serialised would write out empty tags.
            if elem.tag == 'channel':
                if elem.get('id') in CHANNELS:
                    channels[elem.get('id')] = ET.tostring(elem, encoding='unicode').strip()
                elem.clear()
            elif elem.tag == 'programme':
                if elem.get('channel') in CHANNELS:
                    kept.append(ET.tostring(elem, encoding='unicode').strip())
                elem.clear()
    if not kept:
        print('no programmes for', CHANNELS, '— nothing written', file=sys.stderr)
        return 1
    body = '<?xml version="1.0" encoding="UTF-8"?>\n<tv>\n'
    body += '\n'.join(channels.values()) + '\n'
    body += '\n'.join(kept) + '\n</tv>\n'
    with open(OUT, 'w', encoding='utf-8') as f:
        f.write(body)
    print('wrote', OUT, len(kept), 'programmes')
    return 0

if __name__ == '__main__':
    sys.exit(main())
