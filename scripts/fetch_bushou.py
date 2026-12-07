# -*- coding: utf-8 -*-
"""把 shuowen5 抓到的 001-540 部首歌诀原文解析为 book/540.json（拼音清洗、篇界校验）。"""
import re, json, sys

RAW = open(sys.argv[1], encoding='utf-8').read()

# OCR 噪声清洗（逐字显见，非猜测）
NOISE = {'dò;u': 'dòu', 'xi462;ng': 'xiàng', 'm62;o': 'mǎo', 'ni462;ng': 'niàng'}

parts = re.split(r'〔第([一二三四五六七八九十]+)〕', RAW)
items = []
for i in range(1, len(parts), 2):
    pian, body = parts[i], parts[i + 1]
    for m in re.finditer(r'(\d{3})[  ]*([^\s(（]{1,3})\(([^)]*)\)', body):
        no, ch, py = int(m.group(1)), m.group(2).strip(), m.group(3).strip()
        for k, v in NOISE.items():
            py = py.replace(k, v)
        items.append({'no': no, 'pian': pian, 'char': ch, 'py': py})

items.sort(key=lambda x: x['no'])
assert len(items) == 540, f'条数 {len(items)}'
assert [x['no'] for x in items] == list(range(1, 541)), '编号不连续'

# 篇界
bounds, seen = [], {}
for x in items:
    seen.setdefault(x['pian'], []).append(x['no'])
for p in ['一','二','三','四','五','六','七','八','九','十','十一','十二','十三','十四']:
    r = seen.get(p)
    assert r, f'缺篇 {p}'
    bounds.append((p, r[0], r[-1], len(r)))

json.dump({'source': 'https://www.shuowen5.com/bushougejue/',
           'fetched': '2026-12-07', 'total': 540, 'items': items},
          open('book/540.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

print('条数 %d，编号 1-540 连续' % len(items))
for b in bounds:
    print('弟%s篇  %03d-%03d  %d部' % b)
