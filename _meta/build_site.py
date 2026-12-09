#!/usr/bin/env python3
from __future__ import annotations
import html, json, re
from datetime import datetime
from pathlib import Path
from urllib.parse import unquote
from zoneinfo import ZoneInfo

ROOT = Path('/workspace/warhammer-site')
META = ROOT / '_meta'
PAGES_DIR = ROOT / 'pages'
ASSETS_IMG = 'assets/images'
ASSETS_FILES = 'assets/files'
TODAY = datetime.now(ZoneInfo('Asia/Shanghai')).strftime('%Y-%m-%d')
BT = chr(96)

pages = json.loads((META / 'pages-full.json').read_text())
asset_map = json.loads((META / 'asset-map.json').read_text())
paint_rows = json.loads((META / 'paint-all.json').read_text())
works_rows = json.loads((META / 'works-rows.json').read_text())['results']
ref_to_local = {ref: meta['local'] for ref, meta in asset_map['notion'].items()}
https_to_local = {url: meta['local'] for url, meta in asset_map['https'].items()}

SITE = [
 dict(slug='space-wolves-2000', title='太空野狼 2000 分成军路线', section='army', source='space-wolves'),
 dict(slug='painting-guide', title='微缩模型涂装图鉴', section='paint-scheme', source='painting-guide'),
 dict(slug='wolves-04', title='04｜狼团 2026 圣诞包 × 狼侦查 Kill Team', section='paint-scheme', source='wolves-04'),
 dict(slug='wolves-04a', title='04A｜Codex 逐角色渲染提示词工作包', section='paint-scheme', source='wolves-04a'),
 dict(slug='wolves-04b', title='04B｜狼团五项专项施工卡', section='paint-scheme', source='wolves-04b'),
 dict(slug='codex-prompt', title='Codex 涂装生成 Prompt', section='paint-scheme', source='codex-prompt'),
 dict(slug='paint-library', title='战锤手涂颜料库', section='paints', source='paint-library'),
 dict(slug='krieg-v1', title='克里格军团｜V1 手涂色卡与 NMM 分步配方', section='paints', source='krieg-v1'),
 dict(slug='paint-ledger', title='颜料购买台账', section='paints', source=None, notion_url='https://app.notion.com/p/0917d80ae672497294f2e768ba49940c'),
 dict(slug='qingniaochuan', title='青鸟川漆表｜全系列目录与核实缺口', section='paints', source='qingniaochuan'),
 dict(slug='csm-ork-purchase', title='CSM 黑色军团＋兽人｜采购核对表', section='paints', source='csm-ork-purchase'),
 dict(slug='works-archive', title='模型作品档案', section='works', source=None, notion_url='https://app.notion.com/p/41adf2a9f0578101ad73f19f799faa9a'),
 dict(slug='krieg-flat', title='克里格｜平涂收官记录 · 2026-11-16', section='works', source='krieg-flat'),
 dict(slug='shadowspear', title='影矛（Shadowspear）完整组装说明书', section='works', source='shadowspear'),
]
SECTIONS = {'army':'军表与成军路线','paint-scheme':'涂装方案','paints':'颜料','works':'作品与说明书'}
EXTRA_HOME = {'426df2a9f0578115a99cd918c0832cec','412df2a9f05781479235d845c5fa2855'}
notion_url_to_slug = {}
for item in SITE:
    src = item.get('source')
    if src and src in pages:
        u = (pages[src].get('url') or '').split('?')[0]
        notion_url_to_slug[u] = item['slug']
        m = re.search(r'/p/([a-f0-9]+)', u)
        if m: notion_url_to_slug[m.group(1)] = item['slug']
    if item.get('notion_url'):
        u = item['notion_url'].split('?')[0]
        notion_url_to_slug[u] = item['slug']
        m = re.search(r'/p/([a-f0-9]+)', u)
        if m: notion_url_to_slug[m.group(1)] = item['slug']
def extract_content(raw: str) -> str:
    m = re.search(r'<content>\n?(.*?)\n?</content>', raw, re.S)
    return m.group(1).strip() if m else raw

def resolve_asset(ref_or_url: str):
    if ref_or_url in ref_to_local:
        name = ref_to_local[ref_or_url]
        folder = ASSETS_FILES if name.lower().endswith(('.pdf', '.html')) else ASSETS_IMG
        return f'../{folder}/{html.escape(name)}'
    if ref_or_url in https_to_local:
        return f'../{ASSETS_IMG}/{html.escape(https_to_local[ref_or_url])}'
    base = ref_or_url.split('?')[0]
    for u, local in https_to_local.items():
        if u.split('?')[0] == base:
            return f'../{ASSETS_IMG}/{html.escape(local)}'
    return None

def local_link_for_notion(url: str, text: str) -> str:
    clean = url.split('?')[0]
    slug = notion_url_to_slug.get(clean)
    if not slug:
        m = re.search(r'/p/([a-f0-9]+)', clean)
        if m:
            if m.group(1) in EXTRA_HOME:
                return '<a href="../index.html">' + html.escape(text or '首页') + '</a>'
            slug = notion_url_to_slug.get(m.group(1))
    if slug:
        return '<a href="' + slug + '.html">' + html.escape(text or slug) + '</a>'
    return '<a href="' + html.escape(url) + '" target="_blank" rel="noopener">' + html.escape(text or url) + '</a>'

def convert_inline(text: str) -> str:
    def img_md(m):
        alt, url = m.group(1), m.group(2)
        local = resolve_asset(url)
        if local:
            return '<figure class="img"><img src="' + local + '" alt="' + html.escape(alt) + '" loading="lazy"><figcaption>' + html.escape(alt) + '</figcaption></figure>'
        return '<p class="missing-img">[图片缺失: ' + html.escape(alt) + ']</p>'
    text = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', img_md, text)
    def link_md(m):
        label, url = m.group(1), m.group(2)
        if 'notion.com' in url or 'notion.so' in url:
            return local_link_for_notion(url, label)
        return '<a href="' + html.escape(url) + '" target="_blank" rel="noopener">' + html.escape(label) + '</a>'
    text = re.sub(r'\[([^\]]+)\]\(([^)]+)\)', link_md, text)
    def md_format(s: str) -> str:
        s = re.sub(BT + r'([^' + BT + r']+)' + BT, lambda m: '<code>' + html.escape(m.group(1)) + '</code>', s)
        s = re.sub(r'\*\*([^*]+)\*\*', r'<strong>\1</strong>', s)
        s = re.sub(r'(?<!\*)\*([^*]+)\*(?!\*)', r'<em>\1</em>', s)
        return s
    parts = re.split(r'(<[^>]+>)', text)
    out = []
    for i, part in enumerate(parts):
        out.append(part if i % 2 == 1 else md_format(part))
    return ''.join(out)
def convert_notion_xml(content: str) -> str:
    def img_tag(m):
        src = m.group(1)
        local = resolve_asset(src)
        name = ''
        nm = re.search(r'name=([^&]+)', src)
        if nm: name = html.escape(unquote(nm.group(1)))
        if local:
            return '<figure class="img"><img src="' + local + '" alt="' + name + '" loading="lazy"><figcaption>' + name + '</figcaption></figure>'
        return '<p class="missing-img">[图片缺失: ' + (name or src[:60]) + ']</p>'
    content = re.sub(r'<image\s+source="([^"]+)"\s*/?>', img_tag, content)
    def file_tag(m):
        src = m.group(1)
        local = resolve_asset(src)
        name = '文件'
        nm = re.search(r'name=([^&]+)', src)
        if nm: name = unquote(nm.group(1))
        if local:
            return '<p class="file-link">📄 <a href="' + local + '" download>' + html.escape(name) + '</a></p>'
        return '<p class="missing-img">[文件缺失: ' + html.escape(name) + ']</p>'
    content = re.sub(r'<pdf\s+source="([^"]+)"\s*/?>', file_tag, content)
    content = re.sub(r'<file\s+source="([^"]+)"\s*/?>', file_tag, content)
    def callout(m):
        icon = m.group(1) or ''
        color = m.group(2) or ''
        body = m.group(3)
        return '<aside class="callout callout-' + html.escape(color) + '"><span class="callout-icon">' + icon + '</span><div>' + body + '</div></aside>'
    content = re.sub(r'<callout(?:\s+icon="([^"]*)")?(?:\s+color="([^"]*)")?\s*>\s*(.*?)\s*</callout>', callout, content, flags=re.S)
    content = re.sub(r'<toggle>\s*(.*?)\s*</toggle>', lambda m: "<details class='toggle'><summary>展开</summary><div>" + m.group(1) + '</div></details>', content, flags=re.S)
    content = re.sub(r'<columns>\s*(.*?)\s*</columns>', lambda m: '<div class="columns">' + m.group(1) + '</div>', content, flags=re.S)
    content = re.sub(r'<column(?:\s+[^>]*)?>\s*(.*?)\s*</column>', lambda m: '<div class="column">' + m.group(1) + '</div>', content, flags=re.S)
    content = re.sub(r'<page\s+url="([^"]+)"[^>]*>\s*(.*?)\s*</page>', lambda m: local_link_for_notion(m.group(1), m.group(2).strip()), content, flags=re.S)
    def mention(m):
        label = re.sub(r'<[^>]+>', '', m.group(2)).strip() or '链接'
        return local_link_for_notion(m.group(1), label)
    content = re.sub(r'<mention\s+url="([^"]+)"[^>]*>\s*(.*?)\s*</mention>', mention, content, flags=re.S)
    content = re.sub(r'<date\s+start="([^"]+)"(?:\s+end="([^"]*)")?\s*/?>', lambda m: '<time datetime="' + m.group(1) + '">' + m.group(1) + ((' – ' + m.group(2)) if m.group(2) else '') + '</time>', content)
    content = re.sub(r'<synced-block[^>]*>\s*(.*?)\s*</synced-block>', r'\1', content, flags=re.S)
    content = re.sub(r'<database\s+url="([^"]+)"[^>]*>\s*(.*?)\s*</database>', lambda m: local_link_for_notion(m.group(1), re.sub(r'<[^>]+>', '', m.group(2)).strip() or '数据库'), content, flags=re.S)
    for tag in ['ancestor-path','parent-page','properties','iconMetadata','parent-data-source','parent-data-source-schema','sqlite-table','data-source-state','data-source']:
        content = re.sub(rf'<{tag}[^>]*>.*?</{tag}>', '', content, flags=re.S)
        content = re.sub(rf'<{tag}[^>]*/?>', '', content)
    content = re.sub(r'<ancestor-[^>]+>.*?</ancestor-[^>]+>', '', content, flags=re.S)
    content = re.sub(r'(<table\b[^>]*>.*?</table>)', r'<div class="table-wrap">\1</div>', content, flags=re.S)
    return content
def md_block_to_html(content: str) -> str:
    lines = content.split('\n')
    out = []
    i = 0
    in_code = False
    code_lang = ''
    code_buf = []
    in_ul = False
    in_ol = False
    def close_lists():
        nonlocal in_ul, in_ol
        if in_ul:
            out.append('</ul>'); in_ul = False
        if in_ol:
            out.append('</ol>'); in_ol = False
    fence = BT*3
    while i < len(lines):
        line = lines[i]
        if line.strip().startswith(fence):
            if not in_code:
                close_lists(); in_code = True; code_lang = line.strip()[3:].strip(); code_buf = []
            else:
                out.append('<pre><code class="lang-' + html.escape(code_lang) + '">' + html.escape('\n'.join(code_buf)) + '</code></pre>')
                in_code = False
            i += 1; continue
        if in_code:
            code_buf.append(line); i += 1; continue
        stripped = line.strip()
        if re.match(r'</?(?:div|aside|figure|details|summary|table|thead|tbody|tr|td|th|colgroup|col|pre|p|h[1-6]|ul|ol|li|hr|blockquote|section|nav)\b', stripped) or stripped.startswith('<figure') or stripped.startswith('<aside') or stripped.startswith('<div') or stripped.startswith('<details') or stripped.startswith('<p class="file'):
            close_lists(); out.append(line); i += 1; continue
        if '|' in line and i + 1 < len(lines) and re.match(r'^\s*\|?\s*[-:]+', lines[i + 1]):
            close_lists()
            rows = []
            while i < len(lines) and '|' in lines[i]:
                rows.append(lines[i]); i += 1
            def split_row(r):
                r = r.strip()
                if r.startswith('|'): r = r[1:]
                if r.endswith('|'): r = r[:-1]
                return [c.strip() for c in r.split('|')]
            header = split_row(rows[0])
            body_rows = [split_row(r) for r in rows[2:] if not re.match(r'^\s*\|?\s*[-:| ]+$', r)]
            html_t = ['<div class="table-wrap"><table>']
            html_t.append('<thead><tr>' + ''.join('<th>' + convert_inline(c) + '</th>' for c in header) + '</tr></thead><tbody>')
            for br in body_rows:
                while len(br) < len(header): br.append('')
                html_t.append('<tr>' + ''.join('<td>' + convert_inline(c) + '</td>' for c in br[:len(header)]) + '</tr>')
            html_t.append('</tbody></table></div>')
            out.append('\n'.join(html_t)); continue
        hm = re.match(r'^(#{1,6})\s+(.*)$', line)
        if hm:
            close_lists()
            level = len(hm.group(1))
            text = convert_inline(hm.group(2))
            hid = re.sub(r'[^\w\u4e00-\u9fff\-]+', '-', re.sub(r'<[^>]+>', '', hm.group(2))).strip('-').lower()
            out.append(f'<h{level} id="{html.escape(hid)}">{text}</h{level}>')
            i += 1; continue
        if re.match(r'^---+\s*$', line):
            close_lists(); out.append('<hr>'); i += 1; continue
        um = re.match(r'^(\s*)[-*]\s+(.*)$', line)
        if um:
            if in_ol: out.append('</ol>'); in_ol = False
            if not in_ul: out.append('<ul>'); in_ul = True
            out.append('<li>' + convert_inline(um.group(2)) + '</li>'); i += 1; continue
        om = re.match(r'^(\s*)\d+\.\s+(.*)$', line)
        if om:
            if in_ul: out.append('</ul>'); in_ul = False
            if not in_ol: out.append('<ol>'); in_ol = True
            out.append('<li>' + convert_inline(om.group(2)) + '</li>'); i += 1; continue
        if not stripped:
            close_lists(); out.append(''); i += 1; continue
        close_lists(); out.append('<p>' + convert_inline(line) + '</p>'); i += 1
    close_lists()
    if in_code:
        out.append('<pre><code>' + html.escape('\n'.join(code_buf)) + '</code></pre>')
    return '\n'.join(out)

def convert_page_body(raw: str) -> str:
    content = extract_content(raw)
    content = convert_notion_xml(content)
    content = md_block_to_html(content)
    content = re.sub(r'!\[([^\]]*)\]\(([^)]+)\)', lambda m: ('<img src="' + resolve_asset(m.group(2)) + '" alt="' + html.escape(m.group(1)) + '" loading="lazy">' if resolve_asset(m.group(2)) else '[图片缺失: ' + html.escape(m.group(1)) + ']'), content)
    return content

def build_toc(body_html: str) -> str:
    heads = re.findall(r'<h([23])\s+id="([^"]+)">(.*?)</h\1>', body_html)
    if len(heads) < 3: return ''
    items = []
    for level, hid, title in heads:
        plain = re.sub(r'<[^>]+>', '', title)
        cls = 'toc-h2' if level == '2' else 'toc-h3'
        items.append(f'<li class="{cls}"><a href="#{hid}">{plain}</a></li>')
    return '<nav class="toc"><h2>本页目录</h2><ol>' + ''.join(items) + '</ol></nav>'
def edit_label(iso):
    if not iso: return None
    try:
        dt = datetime.fromisoformat(iso.replace('Z', '+00:00')).astimezone(ZoneInfo('Asia/Shanghai'))
        return dt.strftime('%Y-%m-%d %H:%M（Asia/Shanghai）')
    except Exception:
        return iso

def page_shell(title, body, is_home=False, notion_url=None, edited=None):
    home = 'index.html' if is_home else '../index.html'
    nav = (
        f'<a href="{home}">首页</a>'
        f'<a href="{home}#sec-army">军表</a>'
        f'<a href="{home}#sec-paint-scheme">涂装</a>'
        f'<a href="{home}#sec-paints">颜料</a>'
        f'<a href="{home}#sec-works">作品</a>'
    )
    meta_bits = []
    if notion_url:
        meta_bits.append('来源：<a href="' + html.escape(notion_url) + '" target="_blank" rel="noopener">Notion 原文</a>')
    if edited:
        meta_bits.append('Notion 最后编辑：' + html.escape(edited))
    meta_bits.append('本站整理日期：' + TODAY + '（Asia/Shanghai）')
    meta = '<div class="meta">' + ' · '.join(meta_bits) + '</div>'
    prefix = '' if is_home else '../'
    script = "<script src='assets/site.js'></script>" if is_home else ''
    return (
        '<!DOCTYPE html>\n<html lang="zh-CN">\n<head>\n'
        '<meta charset="utf-8">\n'
        '<meta name="viewport" content="width=device-width, initial-scale=1">\n'
        '<title>' + html.escape(title) + ' · 战锤笔记</title>\n'
        '<link rel="stylesheet" href="' + prefix + 'assets/site.css">\n'
        '</head>\n<body>\n'
        '<header class="site"><div class="inner">'
        '<a class="brand" href="' + prefix + 'index.html">战锤笔记</a>'
        '<nav>' + nav + '</nav></div></header>\n'
        '<main class="wrap">\n'
        '<h1>' + html.escape(title) + '</h1>\n'
        + meta + '\n' + body + '\n'
        '<p class="footer-note">私有笔记站点 · 内容忠实于 Notion 原文，未改写数字/色号/结论。更新请告知助手推送。</p>\n'
        '</main>\n' + script + '\n</body>\n</html>\n'
    )

manifest = []
for item in SITE:
    slug = item['slug']
    title = item['title']
    src_key = item.get('source')
    notion_url = item.get('notion_url')
    edited = None
    if src_key:
        pdata = pages[src_key]
        notion_url = pdata.get('url') or notion_url
        edited = edit_label(pdata.get('page_last_edited_at'))
        body = convert_page_body(pdata['text'])
        body = build_toc(body) + body
    elif slug == 'paint-ledger':
        cols = ['颜料','色号','品牌／系列','漆种','状态','优先级','数量','实付金额','币种','店铺／渠道','购买日期','到货状态','校准状态','CHROMA对应','备注']
        rows_html = []
        for r in paint_rows:
            cells = []
            for c in cols:
                if c == '购买日期':
                    val = r.get('date:购买日期:start') or ''
                else:
                    val = r.get(c)
                    if val is None: val = ''
                cells.append('<td>' + html.escape(str(val)) + '</td>')
            rows_html.append('<tr>' + ''.join(cells) + '</tr>')
        body = ('<p>共 ' + str(len(paint_rows)) + ' 条记录，来自 Notion 数据库「颜料购买台账」。</p>'
                '<div class="table-wrap"><table><thead><tr>' + ''.join('<th>' + html.escape(c) + '</th>' for c in cols) + '</tr></thead>'
                '<tbody>' + ''.join(rows_html) + '</tbody></table></div>')
    elif slug == 'works-archive':
        parts = ['<p>按作品记录实际涂装成果。当前数据库条目：</p>', '<div class="cards">']
        for r in works_rows:
            wtitle = r.get('作品') or '未命名'
            url = r.get('url') or ''
            link = local_link_for_notion(url, wtitle) if url else html.escape(wtitle)
            tech = r.get('技法') or ''
            status = r.get('状态') or ''
            series = r.get('系列') or ''
            date = r.get('date:记录日期:start') or ''
            parts.append('<div class="card"><h3>' + link + '</h3><p>系列：' + html.escape(str(series)) + ' · 状态：' + html.escape(str(status)) + ' · 技法：' + html.escape(str(tech)) + ' · 日期：' + html.escape(str(date)) + '</p></div>')
        parts.append('</div>')
        body = '\n'.join(parts)
    else:
        body = '<p>（无内容）</p>'
    html_out = page_shell(title, body, notion_url=notion_url, edited=edited)
    (PAGES_DIR / (slug + '.html')).write_text(html_out, encoding='utf-8')
    missing = len(re.findall(r'missing-img', html_out))
    manifest.append(dict(item, notion_url=notion_url, missing_images=missing, bytes=len(html_out.encode())))
    print('wrote pages/' + slug + '.html missing_imgs=' + str(missing))

home_sections = []
for sec_id, sec_name in SECTIONS.items():
    cards = []
    for item in SITE:
        if item['section'] != sec_id: continue
        cards.append(
            '<a class="card" href="pages/' + item['slug'] + '.html" data-title="' + html.escape(item['title']) + '" data-section="' + html.escape(sec_name) + '">' +
            '<span class="badge">' + html.escape(sec_name) + '</span>' +
            '<h3>' + html.escape(item['title']) + '</h3><p>打开页面 →</p></a>'
        )
    home_sections.append('<section class="section-block" id="sec-' + sec_id + '"><h2>' + html.escape(sec_name) + '</h2><div class="cards">' + ''.join(cards) + '</div></section>')

home_body = (
    '<p>把 Notion 里与战锤（Warhammer 40k / Kill Team / 微缩模型涂装）相关的笔记汇总成静态页，方便本地阅读与增删。仓库私有，不公开部署。</p>'
    '<p><input id="site-search" class="search-box" type="search" placeholder="搜索页面标题…"></p>'
    + ''.join(home_sections)
)
home_html = page_shell('战锤笔记', home_body, is_home=True)
home_html = home_html.replace('<h1>战锤笔记</h1>', '<h1>战锤笔记</h1><p style="color:var(--muted);margin-top:-.3rem">微缩模型 · 涂装 · 军表</p>', 1)
(ROOT / 'index.html').write_text(home_html, encoding='utf-8')
(META / 'manifest.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
print('HOME written, pages=', len(manifest), 'missing total=', sum(m['missing_images'] for m in manifest))