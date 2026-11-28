#!/usr/bin/env python3
"""Render the authored self-study pages and adapt ICS2026's static HTML.

Authoring dependencies: python-markdown, python-lxml, node (search index).
Only the ics2026 edition is changed. Original copyright footers are preserved.
"""
from pathlib import Path
import json
import re
import subprocess
from lxml import html, etree
import markdown

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / 'ics2026'
SECTION = re.compile(r'<section class="normal markdown-section">[\s\S]*?</section>')
BANNER = '<aside class="self-study-banner"><strong>个人自学版 · 2026-11-28</strong> <a href="self-study.html">导读与项目获取顺序</a>。自动作业跟踪和课程提交已关闭；保留实验留白。原讲义署名与许可见页脚。</aside>'


def fragment(source):
    return html.fragment_fromstring(source)


def replace(node, source):
    node.getparent().replace(node, fragment(source))


# Reuse GitBook's complete navigation/assets; the page metadata is updated below.
if not (BOOK / 'self-study.html').exists():
    template = (BOOK / '0.6.html').read_text()
    template = template.replace('<title>Getting Source Code for PAs', '<title>个人自学版导读')
    template = template.replace('"title":"Getting Source Code for PAs"', '"title":"个人自学版导读"')
    (BOOK / 'self-study.html').write_text(template)

for path in sorted(BOOK.glob('*.html')):
    source = path.read_text().replace('href="www.google.com"', 'href="https://www.google.com"')
    match = SECTION.search(source)
    if match is None:
        continue
    section = html.fromstring(match[0])
    for node in section.xpath('.//*[@class="self-study-banner"]'):
        node.getparent().remove(node)
    stem = path.stem
    authored = BOOK / 'self-study' / (stem + '.md')
    if authored.exists():
        footer = section.find('footer')
        section.clear()
        section.set('class', 'normal markdown-section')
        rendered = markdown.markdown(authored.read_text(), extensions=['fenced_code', 'tables', 'toc'])
        for child in html.fragments_fromstring(rendered):
            section.append(child)
        if footer is not None:
            section.append(footer)
    else:
        # Replace course branch choreography with branches continuing from the
        # current milestone; never create empty tracing commits.
        if stem in ('PA1', 'PA2', 'PA3', 'PA4'):
            stage = stem.lower()
            for heading in section.xpath('.//h5[@id="代码管理"]'):
                panel = heading.getparent().getparent()
                replace(panel, f'<div class="panel panel-info"><div class="panel-body"><h3>个人代码管理</h3><p>先用 git status / git diff 检查当前阶段，按需要手动 add、commit，再从当前进度创建下一阶段分支。没有改动时无需空提交，也无需合并回 master。</p><pre><code>git switch -c {stage}</code></pre></div></div>')
        for heading in section.xpath('.//h5[contains(text(),"提交要求")]'):
            heading.text = ' 自学阶段目标与时间参考'
            panel = heading.getparent().getparent()
            panel.set('class', 'panel panel-info')
        for node in section.xpath('.//li'):
            for part in node.iter():
                if part.text:
                    part.text = part.text.replace('提交完整的实验报告', '记录个人验收结果与学习笔记')
                if part.tail:
                    part.tail = part.tail.replace('提交完整的实验报告', '记录个人验收结果与学习笔记')
        # Only alter operational submission instructions, not CPU trace topics.
        for node in list(section.xpath('.//p')):
            text = node.text_content()
            if ('make submit' in text or ('学号.pdf' in text) or ('提交到' in text and '网站' in text)):
                replace(node, '<p>本阶段结束后，按本节的功能要求自行验收。建议在个人笔记中记录已完成内容、失败用例、思考题和待解决的问题，并按需手动提交到自己的 Git 分支。本自学版无需学号 PDF、打包或上传课程网站。</p>')
        if stem == '4.1':
            for node in list(section.xpath('.//p')):
                text = node.text_content()
                if '.bashrc' in text and 'init.sh' in text:
                    replace(node, '<p>本自学版 init.sh 不写入 shell 启动文件。在主工程根目录运行 <code>eval "$(./lab env)"</code> 为当前终端设置 AM_HOME、NEMU_HOME、NAVY_HOME。新开终端后重新执行；可用 <code>echo "$AM_HOME"</code> 检查。</p>')
        for code in section.xpath('.//pre/code'):
            text = code.text_content()
            if 'bash init.sh am-kernels' in text and stem in ('1.1', '2.2'):
                code.text = 'cd ics2026\nbash init.sh am-kernels\neval "$(./lab env)"\n./lab clangd\n'
                for child in list(code): code.remove(child)
            if stem == '3.3' and any('bash init.sh ' + name in text for name in ('nanos-lite', 'navy-apps')):
                name = 'navy-apps' if 'navy-apps' in text else 'nanos-lite'
                code.text = f'cd ics2026\nbash init.sh {name}\neval "$(./lab env)"\n./lab clangd\n'
                for child in list(code): code.remove(child)
            if '用于工程打包提交' in text:
                code.text = text.replace('用于工程打包提交', '环境与工具入口；构建不自动提交')
                for child in list(code): code.remove(child)
        if stem in ('1.1', '2.2', '3.3'):
            note_id = 'staged-project-note'
            for old in section.xpath(f'.//*[@id="{note_id}"]'): old.getparent().remove(old)
            note = '1.1 首次获取 am-kernels；2.2 重复初始化会保留它。' if stem != '3.3' else '从本节才开始获取 nanos-lite 和 navy-apps；Navy 自带固定版本 newlib/compiler-rt。'
            section.insert(1, fragment(f'<div id="{note_id}" class="panel panel-info"><div class="panel-body"><p>分阶段源码：{note} 请在主工程根目录执行下面的命令，获取后刷新 clangd。下载自本人的固定版本框架仓库，已存在的目录不会被覆盖。</p></div></div>'))
    # Add the edition marker to every reading page, leaving scientific content intact.
    section.insert(0, fragment(BANNER))
    replacement = etree.tostring(section, encoding='unicode', method='html')
    source = source[:match.start()] + replacement + source[match.end():]
    if 'class="self-study-nav' not in source:
        source = source.replace('<ul class="summary">', '<ul class="summary">\n<li class="self-study-nav" data-path="self-study.html"><a href="self-study.html">个人自学版导读</a></li>', 1)
    if stem == 'self-study':
        source = source.replace('class="chapter active" data-level="1.2.6"', 'class="chapter" data-level="1.2.6"')
        source = source.replace('class="self-study-nav"', 'class="self-study-nav active"')
    # No exercise submission integration, even though the original plugin is a stub.
    source = re.sub(r'<script src="gitbook/gitbook-plugin-theme-comscore/test.js"></script>', '', source)
    path.write_text(source)

# Rebuild the complete Lunr 0.5 index from rendered text. Keeping the old index
# would surface deleted course-tracing instructions in search results.
store = {}
for path in sorted(BOOK.glob('*.html')):
    document = html.fromstring(path.read_text())
    sections = document.xpath('//section[contains(@class,"markdown-section")]')
    if not sections: continue
    for footer in sections[0].xpath('.//footer'): footer.getparent().remove(footer)
    body = ' '.join(sections[0].text_content().split())
    titles = sections[0].xpath('.//h1')
    title = titles[0].text_content() if titles else path.stem
    url = './' if path.stem == 'index' else path.name
    store[url] = {'url':url, 'title':title, 'keywords':'', 'body':body}
js = r'''
const fs = require('fs');
const lunr = require(process.argv[1]);
const store = JSON.parse(fs.readFileSync(0, 'utf8'));
const index = lunr(function(){ this.field('title',{boost:10}); this.field('keywords',{boost:15}); this.field('body'); this.ref('url'); });
Object.values(store).forEach(doc => index.add(doc));
process.stdout.write(JSON.stringify({index:index.toJSON(), store}));
'''
result = subprocess.run(['node','-e',js,str(BOOK/'gitbook/gitbook-plugin-lunr/lunr.min.js')], input=json.dumps(store,ensure_ascii=False), text=True, capture_output=True, check=True)
(BOOK / 'search_index.json').write_text(result.stdout + '\n')
print(f'Updated {len(store)} ICS2026 reading pages and rebuilt the search index')
