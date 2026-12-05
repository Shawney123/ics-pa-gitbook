#!/usr/bin/env python3
"""Render the lab manual's authored pages, navigation and Lunr search index.

Requires python-markdown, python-lxml and node. Only ics2026 is edited;
original attribution and license remain in each reading page's footer.
"""
from pathlib import Path
from html import escape
import json
import hashlib
import re
import subprocess
from lxml import html, etree
import markdown
from markdown.extensions.toc import slugify_unicode
from urllib.parse import unquote

ROOT = Path(__file__).resolve().parents[1]
BOOK = ROOT / 'ics2026'
STYLE_VERSION = hashlib.sha256((BOOK/'styles.css').read_bytes()).hexdigest()[:12]
SECTION = re.compile(r'<section class="normal markdown-section">[\s\S]*?</section>')
METADATA = re.compile(r'gitbook.page.hasChanged\((.*?)\);')
REDIRECTS = {'self-study': 'index.html', 'changelog': 'index.html', 'blank': 'index.html'}
EXERCISE_CHECKS = json.loads((ROOT/'tools/exercise-checks.json').read_text())
FOOTER = '''<footer class="page-footer-ex"><span class="page-footer-ex-copyright">原讲义：<a href="https://sashimi-yzh.github.io/">Zihao Yu</a> 及文中注明的贡献者；采用<a href="https://creativecommons.org/licenses/by-nc-sa/3.0/cn/">知识共享 署名-非商业性使用-相同方式共享 3.0 中国大陆许可</a>。<a href="https://github.com/NJU-ProjectN/ics-pa-gitbook">来源</a>。本页含编排与工程说明调整。</span></footer>'''


def fragment(source):
    return html.fragment_fromstring(source)


def remove(node):
    parent = node.getparent()
    if parent is not None:
        parent.remove(node)


def replace(node, source):
    node.getparent().replace(node, fragment(source))


def panel(node):
    parents = node.xpath('ancestor::div[contains(concat(" ",normalize-space(@class)," ")," panel ")]')
    return parents[-1] if parents else node


def redirect(target):
    return f'<!doctype html><html lang="zh-CN"><head><meta charset="utf-8"><meta name="robots" content="noindex,nofollow,noarchive"><meta http-equiv="refresh" content="0;url={target}"><title>实验手册</title></head><body><a href="{target}">阅读实验手册</a></body></html>\n'


# Keep the established chapter order, without course announcements or duplicate introductions.
navdoc = html.fromstring((BOOK/'index.html').read_text())
order = []
for link in navdoc.xpath('//nav//a[@href]'):
    stem = Path(link.get('href')).stem
    if (BOOK/(stem+'.html')).is_file() and stem not in REDIRECTS and stem not in order:
        order.append(stem)
if 'index' not in order:
    raise ValueError('Missing chapter navigation')

sources = {}
titles = {}
for path in sorted(BOOK.glob('*.html')):
    stem = path.stem
    if stem in REDIRECTS:
        path.write_text(redirect(REDIRECTS[stem]))
        continue
    source = path.read_text().replace('href="www.google.com"', 'href="https://www.google.com"')
    match = SECTION.search(source)
    if match is None:
        raise ValueError(f'Missing reading section: {path}')
    section = html.fromstring(match[0])
    for node in section.xpath('.//aside[contains(@class,"self-study-banner")]|.//footer'):
        remove(node)
    authored = BOOK/'self-study'/(stem+'.md')
    if authored.exists():
        section.clear()
        section.set('class', 'normal markdown-section')
        rendered = markdown.markdown(authored.read_text(), extensions=['fenced_code','tables','toc'], extension_configs={'toc':{'slugify':slugify_unicode}})
        for child in html.fragments_fromstring(rendered):
            section.append(child)
    else:
        # Drop grading policy and edition notices, retaining stage tasks.
        for heading in list(section.xpath('.//h5')):
            text = heading.text_content()
            if '提交要求' in text or '阶段目标与时间参考' in text:
                heading.clear()
                heading.text = '阶段目标'
            if 'AM的诞生和Project-N' in text:
                remove(panel(heading))
            if '我不是南京大学' in text:
                heading.clear()
                heading.text = '准备游戏数据文件'
            if '准备交叉编译环境' in text:
                replace(panel(heading), '<div class="panel panel-warning"><div class="panel-body"><h5 id="准备交叉编译环境">准备交叉编译环境</h5><p>客户机程序需要匹配所选 ISA 的 GCC 和 binutils，见 <a href="0.3.html">依赖与工具链</a>。NEMU 自身仍使用宿主编译器。</p></div></div>')
            if '修读本课程' in text:
                replace(panel(heading), '<div class="panel panel-info"><div class="panel-body"><h5>选择架构</h5><p>可选择 x86、MIPS32、RV32、RV64 或 LoongArch32r。以 nemu/.config 为准；构建工具和编译数据库跟随当前配置。客户机程序需使用匹配的工具链，见 <a href="0.3.html">依赖与工具链</a>。</p></div></div>')
        for node in list(section.xpath('.//p')):
            text = node.text_content()
            if '本阶段结束后，按本节的功能要求自行验收' in text:
                replace(node, '<p>完成本节功能要求后，用测试用例验收，并记录实现思路、失败用例和待解决的问题。</p>')
            elif '本自学版 init.sh' in text:
                replace(node, '<p>在工程根目录执行 <code>eval "$(./lab env)"</code>，为当前终端设置 AM_HOME、NEMU_HOME、NAVY_HOME。新终端需重新执行。</p>')
            elif '下学期' in text and 'Nanos-lite' in text and '南京大学' in text:
                replace(node, '<p>Nanos-lite 是一个为实验裁剪的小型操作系统。通过编写它的代码，理解操作系统如何使用 ISA 和 AM 提供的机制来支撑程序运行。</p>')
            elif text.strip() == '课程网站见这里.':
                remove(node)
        # Remove the unrelated course-grading shell example from the command-line appendix.
        if stem == 'linux':
            for heading in list(section.xpath('.//h2|.//h3')):
                if '教务刷分' in heading.text_content():
                    following = list(heading.itersiblings())
                    remove(heading)
                    for node in following:
                        remove(node)
        if stem == '1.3':
            # Keep this correction reproducible without rewriting the rest of
            # the experimental chapter or dropping its existing information boxes.
            for node in list(section.xpath('.//p')):
                if '为此, 我们可以键入' in node.text_content() or node.get('id') == 'nemu-build-dry-run':
                    replace(node, '<div id="nemu-build-dry-run"><p>我们可以先查看 NEMU 构建时展开的命令，再反过来理解 <code>$(CFLAGS)</code> 等变量的值。完成前面的 NEMU 配置后，在 <code>ics-pa/</code> 根目录执行：</p><pre><code class="lang-bash">make -C nemu -nB</code></pre><p><code>-C nemu</code> 先进入 NEMU 子目录，<code>-n</code> 打印通常将执行的配方，<code>-B</code> 强制重新考虑目标，即使已有构建产物也会展开编译和链接命令。也可以先 <code>cd nemu</code>，再执行 <code>make -nB</code>。</p><div class="panel panel-info"><div class="panel-heading"><h5 class="panel-title">区分主工程入口与子项目</h5></div><div class="panel-body"><p>主工程根目录的 <code>make</code> 和 <code>make build</code> 默认通过递归 Make 构建 NEMU，所以在根目录直接执行 <code>make -nB</code> 也能看到真实编译命令。工具帮助改用 <code>make help</code> 或 <code>./lab --help</code>。学习其它子项目的 Makefile 时，请使用对应的 <code>make -C 路径</code>，不要把主工程工具命令当成子项目构建规则。</p><p><code>-n</code> 不是任意 Makefile 的完全无副作用预览：递归 <code>$(MAKE)</code> 仍会进入子 Make 打印配方，解析阶段的 <code>$(shell ...)</code> 和配置检查仍可能执行。这里主要观察打印出的编译和链接命令。</p></div></div><p>输出取决于当前选择的 ISA、menuconfig 选项和工具链，不要求与下面的 RV32 示例逐字相同。运行后，可以看到很多形如</p></div>')
            # On later generator runs the replacement is already a div.
            # The static chapter retains it verbatim, so no duplicate is added.
            for node in section.xpath('.//pre/code'):
                if '├── scripts' in node.text_content():
                    node.text = node.text_content().replace('│   ├── git.mk                 # git版本控制相关\n', '')
                if '├── Makefile           # 环境与工具入口；构建不自动提交' in node.text_content():
                    node.text = node.text_content().replace('├── Makefile           # 环境与工具入口；构建不自动提交', '├── Makefile           # 默认构建 NEMU；也提供显式工具入口')
        for link in section.xpath('.//a[@href]'):
            href = unquote(link.get('href'))
            if href == '2.2.html#去除endbr32指令':
                link.set('href','2.2.html#准备交叉编译环境')
        for node in section.iter():
            for attr in ('text','tail'):
                value = getattr(node,attr)
                if value:
                    value = value.replace('ics2026','ics-pa')
                    value = value.replace('apt-get install qemu-system','sudo pacman -S --needed qemu-system-mips')
                    value = value.replace('apt-get install device-tree-compiler','sudo pacman -S --needed dtc')
                    value = value.replace('apt-get install ','sudo pacman -S --needed ').replace('apt-get','pacman')
                    value = value.replace('可通过apt-get安装','可用 sudo pacman -S --needed strace 安装')
                    value = value.replace('需要通过apt-get安装moreutils包','需要安装 moreutils 包')
                    value = value.replace('NDL(NJU DirectMedia Layer)','NDL')
                    value = value.replace('南京大学赛队','参赛团队')
                    value = value.replace('(我们在课程群的公告中发布了链接)','')
                    value = value.replace('由于数据文件的版权属于游戏公司, 我们不便公开.\n不过作为一款有25年历史的经典游戏, 你应该还是可以通过STFW找到它的.','数据文件需自行准备。使用已有的合法游戏副本，并参照 SDLPAL 文档核对所需文件。')
                    value = value.replace('先用 git status / git diff 检查当前阶段，按需要手动 add、commit，再从当前进度创建下一阶段分支。没有改动时无需空提交，也无需合并回 master。','用 git status 和 git diff 检查改动，手动保存后，可以从当前进度创建下一阶段分支。')
                    value = value.replace('本自学版','本工程').replace('个人代码管理','代码管理')
                    value = value.replace('NWM(NJU Window Manager)','NWM').replace('NWM (NJU Window Manager)','NWM')
                    value = value.replace('NDB(NJU Debugger)','NDB').replace('NJU EMUlator','模拟器').replace('NJU Out-of-Order Processor','乱序处理器').replace('NJU C Compiler','C 编译器')
                    value = value.replace('因为RT-Thread的代码无需打包提交','用于单独阅读RT-Thread代码')
                    value = value.replace('下载自本人的固定版本框架仓库','使用固定版本源码')
                    setattr(node,attr,value)
    # Remove previously rendered commands before locating original exercise text.
    for node in list(section.xpath('.//*[@id="incremental-checks" or @class="exercise-check"]')):
        remove(node)
    for index, check in enumerate(EXERCISE_CHECKS.get(stem, [])):
        headings = section.xpath('.//' + (check['tag'] or '*'))
        heading = next((h for h in headings if h.text_content().strip() == check['heading']), None)
        if heading is None:
            raise ValueError(f"{stem}: missing exercise heading {check['heading']}")
        if heading.tag == 'h5':
            anchor = next(h for h in heading.iterancestors() if 'panel' in h.get('class', '').split())
        else:
            # Place the command directly after the feature's introductory paragraph.
            anchor = heading.getnext()
            if anchor is None or anchor.tag != 'p':
                anchor = heading
        commands = '\n'.join(check['commands'])
        note = '<p>' + escape(check['note']) + '</p>' if check['note'] else ''
        guidance = '<p>在实验工程根目录执行对应的测试命令：</p>'
        logs = '<p>结果日志列出测试输入，失败时显示预期与实际结果。编译诊断单独保存在 <code>*.build.log</code>，完整运行输出在 <code>*.raw.log</code>；路径位于 <code>tests/build/acceptance/</code>。可用 <code>./lab check --list</code> 查看全部独立用例。</p>' if index == 0 else ''
        anchor.addnext(fragment(f'<div class="exercise-check" id="exercise-check-{stem}-{index}">{guidance}<pre><code class="lang-bash">{escape(commands)}</code></pre>{note}{logs}</div>'))
    section.append(fragment(FOOTER))
    heading = section.xpath('.//h1|.//h2')
    titles[stem] = ' '.join(heading[0].text_content().split()) if heading else stem
    source = source[:match.start()] + etree.tostring(section,encoding='unicode',method='html') + source[match.end():]
    source = re.sub(r'<title>[\s\S]*?</title>', '<title>'+escape(titles[stem])+' · 实验手册</title>',source,count=1)
    source = re.sub(r'(<div class="book-header"[^>]*>[\s\S]*?<a href="\."[^>]*>)[\s\S]*?(</a>)', lambda m: m[1]+escape(titles[stem])+m[2], source, count=1)
    source = re.sub(r'<meta name="robots"[^>]*>\s*','',source)
    source = source.replace('<meta charset="UTF-8">','<meta charset="UTF-8">\n<meta name="robots" content="noindex,nofollow,noarchive">',1)
    source = source.replace('<html lang=""','<html lang="zh-CN"')
    source = re.sub(r'href="styles\.css(?:\?[^" ]*)?"', f'href="styles.css?v={STYLE_VERSION}"', source)
    source = re.sub(r'<script src="gitbook/gitbook-plugin-(?:theme-comscore/test|sharing/buttons).js"></script>','',source)
    sources[stem] = source

# Rebuild the sidebar, previous/next links and GitBook metadata from the same order.
# This prevents removed labels from surviving in navigation or PJAX transitions.
order = [stem for stem in order if stem in sources]
for stem,source in sources.items():
    items = []
    for target in order:
        active = ' active' if target == stem else ''
        label = (target+' ' if re.match(r'^\d+\.',target) else '')+titles[target]
        sub = ' chapter-section' if re.match(r'^\d+\.',target) else ''
        items.append(f'<li class="chapter{active}{sub}" data-path="{target}.html"><a href="{target}.html">{escape(label)}</a></li>')
    source = re.sub(r'<nav role="navigation">[\s\S]*?</nav>', '<nav role="navigation"><ul class="summary">'+''.join(items)+'</ul></nav>',source,count=1)
    source = re.sub(r'<!-- manual-navigation -->[\s\S]*?<!-- /manual-navigation -->', '', source)
    source = re.sub(r'<a\b[^>]*class="navigation navigation-(?:prev|next)[^"]*"[\s\S]*?</a>','',source)
    source = re.sub(r'<link rel="(?:next|prev)"[^>]*>','',source)
    idx = order.index(stem)
    links = ''
    neighbors = {}
    for direction, offset, icon, relation in [('prev',-1,'left','previous'),('next',1,'right','next')]:
        if 0 <= idx+offset < len(order):
            target = order[idx+offset]
            links += f'<a href="{target}.html" class="navigation navigation-{direction}" aria-label="{escape(titles[target])}"><i class="fa fa-angle-{icon}"></i></a>'
            neighbors[relation] = {'title':titles[target], 'path':target+'.md', 'ref':target+'.md'}
    source = re.sub(r'\s*<script>\s*var gitbook', '\n<!-- manual-navigation -->'+links+'<!-- /manual-navigation -->\n    <script>\n        var gitbook', source, count=1)
    meta = json.loads(METADATA.search(source).group(1))
    meta['page'] = {'title':titles[stem], 'level':str(idx+1), 'depth':1, 'dir':'ltr', **neighbors}
    meta['file'] = {'path':stem+'.md', 'type':'markdown'}
    meta['gitbook'].pop('time',None)
    meta['book']['language'] = 'zh-CN'
    cfg = meta['config']['pluginsConfig']
    cfg['sharing'] = {'all':[], 'facebook':False, 'twitter':False}
    cfg['page-footer-ex'] = {'copyright':'', 'markdown':False}
    source = METADATA.sub(lambda _: 'gitbook.page.hasChanged('+json.dumps(meta,ensure_ascii=False,separators=(',',':'))+');',source)
    source = '\n'.join(line.rstrip() for line in source.splitlines())+'\n'
    (BOOK/(stem+'.html')).write_text(source)

store = {}
for stem in order:
    document = html.fromstring((BOOK/(stem+'.html')).read_text())
    section = document.xpath('//section[contains(@class,"markdown-section")]')[0]
    for node in section.xpath('.//footer'):
        remove(node)
    url = './' if stem == 'index' else stem+'.html'
    store[url] = {'url':url,'title':titles[stem],'keywords':'','body':' '.join(section.text_content().split())}
js = r'''
const fs = require('fs');
const lunr = require(process.argv[1]);
const store = JSON.parse(fs.readFileSync(0, 'utf8'));
const index = lunr(function(){ this.field('title',{boost:10}); this.field('keywords',{boost:15}); this.field('body'); this.ref('url'); });
Object.values(store).forEach(doc => index.add(doc));
process.stdout.write(JSON.stringify({index:index.toJSON(), store}));
'''
result = subprocess.run(['node','-e',js,str(BOOK/'gitbook/gitbook-plugin-lunr/lunr.min.js')],input=json.dumps(store,ensure_ascii=False),text=True,capture_output=True,check=True)
(BOOK/'search_index.json').write_text(result.stdout+'\n')
css = BOOK/'styles.css'
s = css.read_text()
s = re.sub(r'\.self-study-banner\s*\{[^}]*\}','',s)
# The chapter hierarchy remains apparent from the PA labels and section numbers.
css.write_text(s)
print(f'Updated {len(store)} reading pages, redirects, navigation and search index')
