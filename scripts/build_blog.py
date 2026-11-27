"""Render Markdown posts into static pages. Requires markdown-it-py."""
from pathlib import Path
import hashlib, html, json, re
from datetime import date
from markdown_it import MarkdownIt

ROOT = Path(__file__).resolve().parents[1]
BASE = 'https://zhou-mb.github.io/'
md = MarkdownIt('commonmark', {'html': False}).enable('table')
posts = sorted(json.loads((ROOT / 'blog/posts.json').read_text()), key=lambda p: p['date'], reverse=True)
esc = html.escape

def version(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()[:10]

def motif():
    return '<svg class="blog-motif" viewBox="0 0 130 130" aria-hidden="true" focusable="false">' + ''.join(f'<path d="M18 {18+i*15} 65 {i*15+2}l47 16-47 16Z" fill="{["#e9eff6", "#d9e7f1", "#c7ddec", "#abcbdc", "#82aec8", "#537f9e"][i]}" stroke="#fff" stroke-width="2"/>' for i in range(6)) + '</svg>'

def entries(items, prefix='', *, homepage=False):
    rows = []
    heading_tag = 'h3' if homepage else 'h2'
    for p in items:
        url = prefix + p['slug']
        published = date.fromisoformat(p['date']).strftime('%d %b %Y')
        stamp = f'<time datetime="{p["date"]}">{published}</time>'
        languages = f'''<div class="blog-languages">
      <a href="{url}-en.html" lang="en">English <span aria-hidden="true">↗</span></a>
      <a href="{url}-zh.html" lang="zh-CN">中文 <span aria-hidden="true">↗</span></a>
    </div>'''
        if homepage:
            meta = ''
            below_subtitle = ''
            card_extra = f'''<div class="blog-post-details">
    {stamp}
    {languages}
  </div>'''
        else:
            meta = f'\n    <div class="blog-post-meta"><span>Research notes</span>{stamp}</div>'
            below_subtitle = languages
            card_extra = motif()
        rows.append(f'''<li class="blog-post">
  <div class="blog-post-copy">{meta}
    <{heading_tag}><a href="{url}-en.html">{esc(p['title'])}</a></{heading_tag}>
    <p class="blog-subtitle">{esc(p['subtitle'])}</p>{below_subtitle}
  </div>
  {card_extra}
</li>''')
    searchable = '' if homepage else ' data-search-list'
    return f'<ul class="blog-list"{searchable}>\n' + '\n'.join(rows) + '\n</ul>'

def archive_page(title, description, url, contents, *, root='', extra_styles=''):
    links = [
        ('About', 'index.html#about'),
        ('News', 'news.html'),
        ('Publications', 'publications.html'),
        ('Blog', 'blog/index.html'),
    ]
    nav_links = []
    for label, path in links:
        current = ' aria-current="page"' if path == url else ''
        nav_links.append(f'        <a href="{root}{path}"{current}>{label}</a>')
    navigation = '\n'.join(nav_links)
    return f'''<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{title} | Mengbing Zhou</title>
  <meta name="description" content="{description}">
  <link rel="canonical" href="{BASE}{url}">
  <link rel="icon" href="{root}favicon.svg" type="image/svg+xml">
  <link rel="stylesheet" href="{root}style.css?v={version('style.css')}">
{extra_styles}  <script src="{root}archive-search.js?v={version('archive-search.js')}" defer></script>
</head>
<body>
  <a class="skip-link" href="#main">Skip to content</a>
  <header class="site-header">
    <div class="header-inner">
      <nav aria-label="Main navigation">
{navigation}
      </nav>
    </div>
  </header>
  <main id="main" class="page archive-page">
    <h1>{title}</h1>
    <form class="archive-search" role="search" aria-label="Search and filter" hidden>
      <label for="archive-search-input">Search</label>
      <div class="archive-search-controls">
        <input id="archive-search-input" type="search" placeholder="Enter keywords" aria-controls="archive-results">
        <button type="submit" disabled>Add filter</button>
      </div>
      <ul class="archive-filters" aria-label="Active filters" hidden></ul>
      <p class="archive-search-status" role="status"></p>
    </form>
    <div id="archive-results" class="section-body">
{contents}
    </div>
  </main>
  <footer class="site-footer"><div><span>© 2026 Mengbing Zhou</span><a href="#">Back to top <span aria-hidden="true">↑</span></a></div></footer>
</body>
</html>
'''

def page(title, desc, lang, url, content, switch='', alternates='', published=''):
    back = '返回博客' if lang == 'zh-CN' else 'Back to Blog'
    back_link = f'<a href="index.html"><span aria-hidden="true">←</span> {back}</a>'
    headings = []
    def section_heading(match):
        text = match.group(1)
        anchor = f'section-{len(headings)+1}'
        short = re.split(r' — |——', re.sub('<[^>]+>', '', text))[0]
        headings.append(f'<li><a href="#{anchor}">{short}</a></li>')
        return f'<h2 id="{anchor}">{text}</h2>'
    content = re.sub(r'<h2>(.*?)</h2>', section_heading, content)
    heading = re.search(r'<h1>.*?</h1>', content, re.S)
    hero = ''
    if heading:
        meta = ('研究笔记' if lang == 'zh-CN' else 'Research notes') + ' · Mengbing Zhou'
        stamp = f'<time datetime="{published}">{date.fromisoformat(published).strftime("%d %b %Y")}</time>' if published else ''
        hero = f'<header class="article-hero"><div><p class="article-kicker">{meta}</p>{heading.group(0)}{stamp}</div>{motif()}</header>'
        content = content[:heading.start()] + content[heading.end():]
    toc = ''
    if headings:
        label = '文章目录' if lang == 'zh-CN' else 'On this page'
        toc = f'<aside class="article-sidebar"><details class="article-toc" open><summary title="{label}"><span>{label}</span><span class="toc-arrow" aria-hidden="true"></span></summary><nav aria-label="{label}"><ol>{"".join(headings)}</ol></nav></details></aside>'
    return f'''<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)} | Mengbing Zhou</title>
<meta name="description" content="{esc(desc, quote=True)}">
<link rel="canonical" href="{BASE}blog/{url}">
{alternates}
<meta property="og:type" content="article"><meta property="og:title" content="{esc(title, quote=True)}">
<meta property="og:description" content="{esc(desc, quote=True)}"><meta property="og:url" content="{BASE}blog/{url}">
<link rel="icon" href="../favicon.svg?v={version('favicon.svg')}" type="image/svg+xml">
<link rel="stylesheet" href="../style.css?v={version('style.css')}">
<link rel="stylesheet" href="blog.css?v={version('blog/blog.css')}">
</head>
<body class="blog-page">
<a class="skip-link" href="#main">{'跳至正文' if lang == 'zh-CN' else 'Skip to content'}</a>
<main id="main" class="article-page">
<nav class="article-nav" aria-label="{'文章导航' if lang == 'zh-CN' else 'Article navigation'}">{back_link}{switch}</nav>
{hero}
<div class="article-layout{' has-toc' if toc else ''}">{toc}<article class="article-content">{content}</article></div>
<div class="article-bottom">{back_link}</div>
</main>
<footer class="site-footer"><div><span>© 2026 Mengbing Zhou</span></div></footer>
</body></html>
'''

urls = []
for p in posts:
    stem = p['slug']
    alternates = '\n'.join(f'<link rel="alternate" hreflang="{lang}" href="{BASE}blog/{stem}-{suffix}.html">' for lang, suffix in [('en','en'),('zh-CN','zh'),('x-default','en')])
    for suffix, lang in [('en', 'en'), ('zh', 'zh-CN')]:
        source = (ROOT / f'blog/{stem}-{suffix}.md').read_text()
        title = source.splitlines()[0].removeprefix('# ')
        rendered = md.render(source)
        rendered = rendered.replace('<table>', '<div class="article-table" tabindex="0" role="region" aria-label="'+ ('对比表格' if suffix == 'zh' else 'Comparison table') +'"><table>').replace('</table>', '</table></div>')
        rendered = rendered.replace('<pre>', '<pre tabindex="0">')
        other, label = ('zh', '中文') if suffix == 'en' else ('en', 'English')
        switch = f'<a href="{stem}-{other}.html" lang="{other}">{label}</a>'
        desc = p['description'] if suffix == 'en' else '从模型、执行框架和工作流到反馈与完整性，分层理解多智能体科研系统。'
        url = f'{stem}-{suffix}.html'
        (ROOT / 'blog' / url).write_text(page(title, desc, lang, url, rendered, switch, alternates, p['date']))
        urls.append('blog/' + url)

blog_styles = f'  <link rel="stylesheet" href="blog.css?v={version("blog/blog.css")}">\n'
(ROOT / 'blog/index.html').write_text(archive_page(
    'Blog', 'Notes on research, distributed systems, and AI.', 'blog/index.html',
    entries(posts), root='../', extra_styles=blog_styles,
))
section = f'''<!-- BLOG:START -->
      <section id="blog" class="content-section" aria-labelledby="blog-heading">
        <div class="section-label"><h2 id="blog-heading">Blog</h2></div>
        <div class="section-body">
{entries(posts[:3], 'blog/', homepage=True)}
          <a class="archive-link" href="blog/index.html">View all posts <span aria-hidden="true">→</span></a>
        </div>
      </section>
      <!-- BLOG:END -->'''
home = ROOT / 'index.html'
s = home.read_text()
news_list = re.search(r'<ul id="news-list" class="news-list">(.*?)</ul>', s, flags=re.S)
if not news_list:
    raise ValueError('Could not find the news list in index.html')
news_entries = re.findall(r'<li>.*?</li>', news_list.group(1), flags=re.S)
def news_date(entry):
    stamp = re.search(r'\bdatetime="([^"]+)"', entry)
    return stamp.group(1) if stamp else ''

news_entries.sort(key=news_date, reverse=True)
news_contents = '\n'.join(['      <ul class="news-list" data-search-list>',
                          *(f'        {entry}' for entry in news_entries), '      </ul>'])
(ROOT / 'news.html').write_text(archive_page('News', 'Research news from Mengbing Zhou.', 'news.html', news_contents))
if '<!-- BLOG:START -->' in s:
    s = re.sub(r'<!-- BLOG:START -->.*?<!-- BLOG:END -->', lambda _: section, s, flags=re.S)
else:
    anchor = '    </div>\n    <figure id="research-video"'
    assert anchor in s
    s = s.replace(anchor, '      '+section+'\n'+anchor, 1)
s = s.replace('<a href="#blog">Blog</a>', '<a href="blog/index.html">Blog</a>')
if '<a href="blog/index.html">Blog</a>' not in s:
    s = re.sub(
        r'(<a href="(?:#publications|publications\.html)">Publications</a>)',
        r'\1\n        <a href="blog/index.html">Blog</a>',
        s,
        count=1,
    )
css = f'<link rel="stylesheet" href="blog/blog.css?v={version("blog/blog.css")}">'
if re.search(r'<link rel="stylesheet" href="blog/blog.css[^\"]*">', s):
    s = re.sub(r'<link rel="stylesheet" href="blog/blog.css[^\"]*">', css, s)
else:
    s = re.sub(r'  (?=<script src="news\.js(?:\?v=[a-f0-9]+)?")', '  '+css+'\n  ', s, count=1)
s = s.replace('Biography, publications, and research news.', 'Biography, publications, research news, and blog posts.')
home.write_text(s)
import xml.etree.ElementTree as ET
sm = ROOT / 'sitemap.xml'
ns = 'http://www.sitemaps.org/schemas/sitemap/0.9'
ET.register_namespace('', ns)
tree = ET.parse(sm)
existing = {n.text for n in tree.findall(f'.//{{{ns}}}loc')}
for path in ['news.html', 'blog/index.html'] + urls:
    if BASE+path not in existing:
        item = ET.SubElement(tree.getroot(), f'{{{ns}}}url')
        ET.SubElement(item, f'{{{ns}}}loc').text = BASE+path
ET.indent(tree, space='  ')
tree.write(sm, encoding='UTF-8', xml_declaration=True)
print(f'Built {len(posts)} bilingual post(s), archive, homepage entries and sitemap.')
