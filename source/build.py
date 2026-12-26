"""Build the static, bilingual GitHub Pages site. No packages or network needed."""
from html import escape as e
import json
from pathlib import Path
from urllib.parse import urlencode

HERE = Path(__file__).resolve().parent
OUT = HERE.parent / 'docs'
BASE = 'https://gigglegrig.github.io/fishdeck/'
IOS = 'https://apps.apple.com/app/id6791821376'
IOS_CAMPAIGN = 'https://apps.apple.com/app/apple-store/id6791821376?pt=129178318&ct=omc_website&mt=8'
PLAY = 'https://play.google.com/store/apps/details?id=com.gigglegrig.ohmycatch'
MAIL = 'sx4490550@gmail.com'
GUIDES = json.loads((HERE / 'guides.json').read_text())
POLICIES = json.loads((HERE / 'policies.json').read_text())
ROUTES = ['index', 'guides', *(x['slug'] for x in GUIDES), 'rainbow-trout', 'support', 'privacy', 'terms']
SCREENS = ['map', 'record', 'dave', 'tank']
# Preserve guide/screenshot pairs while leading with the tank and Dave.
FEATURE_ORDER = (3, 2, 0, 1)
LOCALES = {'en': 'en', 'zh': 'zh-Hans'}


def path(lang, slug):
    return ('zh/' if lang == 'zh' else '') + ('' if slug == 'index' else slug + '.html')


def url(lang, slug):
    return BASE + path(lang, slug)


def linked(data):
    return '<script type="application/ld+json">' + json.dumps(
        {'@context': 'https://schema.org', **data}, ensure_ascii=False,
        separators=(',', ':')).replace('<', r'\u003c') + '</script>'


def faqs_schema(items):
    return {'@type': 'FAQPage', 'mainEntity': [
        {'@type': 'Question', 'name': q, 'acceptedAnswer': {'@type': 'Answer', 'text': a}}
        for q, a in items]}


class Site:
    def __init__(self, lang):
        self.lang = lang
        self.zh = lang == 'zh'
        self.assets = ('../' if self.zh else '') + 'assets/'
        self.other = 'en' if self.zh else 'zh'
        self.folder = OUT / ('zh' if self.zh else '')
        self.folder.mkdir(exist_ok=True, parents=True)
        self.guides = [(g['slug'], g[lang]) for g in GUIDES]
        t = self.t
        self.qa = [
            (t('Is OhMyCatch free?', 'OhMyCatch 可以免费用吗？'),
             t('Yes. You can log catches and explore the map for free. Photo identification and AI chat include a free allowance. Premium gives you more of both.',
               '可以免费找钓点、记录鱼获。拍照识鱼和 AI 对话都有免费额度，订阅 Premium 可以增加额度。')),
            (t('Who can see my fishing spots?', '别人能看到我的钓点吗？'),
             t('Saving a catch keeps the record on your device. It doesn’t publish your spot. Check what’s visible before sharing a photo or a catch card.',
               '鱼获记录保存在你的设备上，保存时不会公开钓点。分享照片或鱼获卡片前，可以先看看上面有没有地点。')),
            (t('Can I log a fish without a photo?', '没有照片也能记吗？'),
             t('Yes. Pick the species yourself and add what you remember. You can even record a fish you saw but didn’t catch.',
               '可以。自己选好鱼种，把还记得的细节写下来就行。只在岸边看到了鱼，也可以记。')),
        ]
        self.letters = (
            t('Can Dave write to me first?', '不问 Dave，他也会来信吗？'),
            t('Yes. After your first record of a species, Dave may send a letter the next day. He can also bring back a catch on its anniversary. You can turn check-ins off by tapping Dave at the top of the chat.',
              '会。第一次记下某种鱼，第二天就可能收到 Dave 的信。去年今天钓到了什么？他也可能写信提醒你。想关掉主动提醒，点聊天顶部的 Dave 就能设置。'))
        self.trout_title = t('How big was my best rainbow trout?', '我钓过最大的虹鳟有多大？')
        self.screen_text = {
            'city': t('Fishing spots around San Francisco Bay on the OhMyCatch map.', '地图上标出的旧金山湾钓点。'),
            'map': t('The OhMyCatch map with fishing markers along the Toronto waterfront.', '多伦多湖岸地图，标出了几个钓点。'),
            'record': t('Rainbow trout at Harbourfront on December 14. Length 43.5 cm, weight 970 g.', '12 月 14 日在 Harbourfront 记下的虹鳟，长 43.5 厘米，重 970 克。'),
            'dave': t('Dave at the Pier reports two rainbow trout records and a longest fish of 43.5 cm.', '码头的 Dave 显示虹鳟记过 2 次，最长 43.5 厘米。'),
            'tank': t('A rainbow trout selected in the Fish Tank, with a link to its two records.', '鱼缸里选中了虹鳟，点记录数可看两次记录。'),
            'trout': t('The illustrated rainbow trout page shows two catches and a personal best of 970 g.', '虹鳟图鉴显示两次鱼获，个人最重纪录是 970 克。')
        }

    def t(self, en, zh):
        return zh if self.zh else en

    def icon(self, name):
        return f'<img class="mini" src="{self.assets}{name}.webp" width="42" height="42" alt="">'

    def brand(self):
        return f'<a class="brand" href="./"><img src="{self.assets}mark.webp" alt="" width="48" height="48">OhMyCatch</a>'

    def stores(self, slug):
        t = self.t
        ref = urlencode({'referrer': f'utm_source=ohmycatch&utm_medium=website&utm_campaign={slug}_{self.lang}'})
        play = e(PLAY + '&' + ref)
        return f"""<div class="stores">
<a class="appstore" href="{e(IOS_CAMPAIGN)}"><img src="{self.assets}apple-{self.lang}.svg" alt="{t('Download OhMyCatch on the App Store','在 App Store 下载 OhMyCatch')}" height="48" width="{131 if self.zh else 144}"></a>
<a class="playstore" href="{play}"><img src="{self.assets}play-{self.lang}.png" alt="{t('Get OhMyCatch on Google Play','在 Google Play 下载 OhMyCatch')}" height="250" width="646"></a></div>"""

    def phone(self, screen, lazy=False):
        return f"""<div class="phone"><img src="{self.assets}{screen}-{self.lang}.webp" width="600" height="1305" alt="{e(self.screen_text[screen])}" loading="{'lazy' if lazy else 'eager'}" decoding="{'async' if lazy else 'sync'}"></div>"""

    def page(self, slug, title, desc, body, schemas=(), js=''):
        t, a = self.t, self.assets
        lang, other = LOCALES[self.lang], LOCALES[self.other]
        canonical = url(self.lang, slug)
        alt = ('../' if self.zh else 'zh/') + ('' if slug == 'index' else slug + '.html')
        home = '' if slug == 'index' else './'
        kind = 'home' if slug == 'index' else 'inside'
        graph = ''.join(linked(v) for v in schemas)
        globe = self.icon('action_globe')
        guide_active = ' aria-current="page"' if slug == 'guides' else ''
        data = f"""<!doctype html>
<html lang="{lang}"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title><meta name="description" content="{e(desc)}">
<link rel="canonical" href="{canonical}">
<link rel="sitemap" type="application/xml" href="{BASE}sitemap.xml">
<link rel="alternate" hreflang="en" href="{url('en',slug)}">
<link rel="alternate" hreflang="zh-Hans" href="{url('zh',slug)}">
<link rel="alternate" hreflang="x-default" href="{url('en',slug)}">
<meta property="og:type" content="website"><meta property="og:site_name" content="OhMyCatch">
<meta property="og:title" content="{e(title)}"><meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{canonical}"><meta property="og:image" content="{BASE}assets/pier.jpg">
<meta property="og:image:alt" content="{t('Dave the otter with a message in a bottle at the Pier','码头的水獭 Dave 拿着漂流瓶')}">
<meta name="twitter:card" content="summary"><meta name="theme-color" content="#fff9ec">
<link rel="icon" href="{a}mark.webp" type="image/webp">
<link rel="preload" href="{a}nunito.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="{a}site.css?v=lake-5">
{graph}{js}
</head>
<body class="{kind}">
<a class="skip" href="#main">{t('Skip to content','跳到正文')}</a>
<header class="frame">{self.brand()}<nav aria-label="{t('Main','主导航')}">
<a class="desktop" href="{home}#explore">{self.icon("nav_map")}{t('Explore','了解功能')}</a>
<a href="guides.html"{guide_active}>{self.icon("nav_fishdex")}{t('Guides','指南')}</a>
<a class="desktop" href="{home}#faq">{self.icon("action_letter_notifications")}{t('FAQ','常见问题')}</a>
<a class="language" lang="{other}" hreflang="{other}" href="{alt}">{globe}{t('中文','English')}</a></nav></header>
<main id="main">{body}</main>
<footer class="frame">{self.brand()}<nav aria-label="{t('Footer','页脚')}">
<a href="guides.html">{t('Guides','使用指南')}</a>
<a href="support.html">{t('Support','帮助与联系')}</a>
<a href="privacy.html">{t('Privacy','隐私政策')}</a>
<a href="terms.html">{t('Terms','使用条款')}</a></nav></footer>
</body></html>
"""
        (self.folder / (slug + '.html')).write_text(data, encoding='utf-8')

    def questions(self, pairs):
        return ''.join(f'<section class="qa"><h3>{e(q)}</h3><p>{e(a)}</p></section>' for q, a in pairs)

    def home(self):
        t, a = self.t, self.assets
        title = t('OhMyCatch | Find your spot. Log your catch.', 'OhMyCatch｜找钓点，记鱼获。')
        desc = t('Dave is an AI fishing companion who checks in about your trips. Find fishing spots, log a catch or sighting, and tap a fish in your virtual aquarium to see your photos and records.',
                 'OhMyCatch 里有个会主动来信的 AI 钓友 Dave。找钓点、拍照识鱼，把钓到或见过的鱼养在手机里。点点鱼缸里的鱼，翻看照片、钓点和历次鱼获。')
        features = [
            (t('Find fishing spots', '找附近的钓点'),
             t('Follow a shoreline on the map. Tap a spot to take a closer look, then save the place with your catch.', '沿着湖岸看地图，点开标记挑个钓点。钓到鱼，把那个位置和鱼获一起存下来。'),
             t('Explore the map', '怎么看地图')),
            (t('Keep a private fishing log', '用照片记录鱼获'),
             t('Bring in old photos and check the date and place. Choose the species yourself or try AI Fish ID. Saving a catch doesn’t publish your spot.', '导入旧照片，核对时间和地点。你可以自己选鱼种，也能用 AI 识鱼。保存不会公开钓点。'),
             t('Import your photos', '怎么批量导入照片')),
            (t('Sometimes Dave writes first', '有时，Dave 会先写信来'),
             t('Log your first rainbow trout and a letter might arrive the next day. Dave tells you where trout spawn. You can ask when the young swim back to the lake.',
               '第一次记下虹鳟，隔天你可能就收到水獭 Dave 的信。「湖里的虹鳟常游回溪流产卵。」你也可以接着问他，小鱼什么时候游回湖里？'),
             t('See what Dave remembers', '看看 Dave 还记得什么')),
            (t('Fill your tank, one species at a time', '养一缸自己见过的鱼'),
             t('That trout you caught and the sunfish you spotted under the dock can swim side by side. Tap either one to see how often you’ve seen it. Try tapping the beaver by the glass, too.',
               '湖里钓到的虹鳟，栈桥下瞥见的太阳鱼，记下来就能在同一缸里游。点一条，看看见过几次。再点点缸边的海狸，听听它怎么回应。'),
             t('Start your aquarium', '让第一条鱼游进来'))
        ]
        rows = ''
        for i in FEATURE_ORDER:
            slug, _ = self.guides[i]
            label, summary, action = features[i]
            opened = ' open' if i == FEATURE_ORDER[0] else ''
            emblem = ['nav_map','nav_catches','watch-0','aquarium'][i]
            rows += f"""<details name="features"{opened}><summary>{self.icon(emblem)}<span>{e(label)}</span></summary>
<div class="feature"><div><p>{e(summary)}</p><a class="more" href="{slug}.html">{e(action)} <span aria-hidden="true">›</span></a></div>
<div class="stage">{self.phone("city" if i == 0 else SCREENS[i],True)}</div></div></details>"""
        body = f"""
<section class="hero frame">
<div class="hero-text">
<h1>{t('Find your spot.', '找钓点，')}<br><span>{t('Log your catch.', '记鱼获。')}</span></h1>
<p class="tagline">{t('The trip ends. The fish swim on.', '收竿了，鱼还在游。')}</p>
<p>{t('Your AI fishing buddy Dave checks in about your catches. Tap a fish in your aquarium to revisit the day you caught it.',
       '把钓到或见过的鱼养在手机里。<br>点点虹鳟，翻回第一次见它的那天。<br>AI 钓友 Dave 还会主动写信来聊它。')}</p>
{self.stores('home')}
<a class="watch" href="{a}demo-{self.lang}.mp4"><span class="play" aria-hidden="true"></span>{t('Watch the demo', '看操作演示')}<span class="duration">{t('15 sec','15 秒')}</span></a>
</div>
<div class="showcase">
<a href="ask-dave.html" aria-label="{t('Meet Dave at the Pier','认识码头的水獭 Dave')}">{self.phone('dave')}</a>
<a href="fish-tank.html" aria-label="{t('Explore the Fish Tank','看看鱼缸怎么玩')}">{self.phone('tank')}</a>
</div>
</section>
<dialog id="preview" aria-label="{t('OhMyCatch video preview','OhMyCatch 操作演示')}">
<div class="movie-top"><strong>OhMyCatch</strong><form method="dialog"><button type="submit" autofocus>{t('Close','关闭')} ×</button></form></div>
<video controls playsinline preload="none" src="{a}demo-{self.lang}.mp4" aria-describedby="scene-list"></video>
<p id="scene-list">{t('The map opens on fishing spots, then shows a catch. After a visit to Dave, a rainbow trout leads from the Fish Tank to the log and its measurements.', '从地图上的钓点和鱼获，到码头的 Dave。再从鱼缸找到虹鳟，翻到图鉴和鱼获记录，查看体长和重量。')}</p>
</dialog>
<section class="spread explore" id="explore">
<div class="feature-copy"><h2>{t('Life at the lake', '在湖边的日子')}</h2>
<div class="choices">{rows}</div>
<a class="story-link" href="rainbow-trout.html">{t('One rainbow trout, two fishing trips','点开一条虹鳟，看看两次鱼获')} <span aria-hidden="true">›</span></a></div></section>
<section id="faq" class="spread questions"><div class="ask"><img alt="" loading="lazy" width="640" height="480" src="{a}watch-0.webp">
<h2>{t('Questions?', '常见问题')}</h2></div>
<div>{self.questions([self.letters, *self.qa])}<a class="more" href="support.html">{t('Get help','查看更多帮助')} <span aria-hidden="true">›</span></a></div></section>"""
        app = {'@type':'MobileApplication','@id':BASE+'#app','name':'OhMyCatch',
               'applicationCategory':'SportsApplication','operatingSystem':'iOS, Android',
               'url':url(self.lang,'index'),'description':desc,'inLanguage':LOCALES[self.lang],
               'image':BASE+'assets/mark.webp','downloadUrl':[IOS,PLAY],'sameAs':[IOS,PLAY],
               'offers':{'@type':'Offer','price':'0','priceCurrency':'USD'},
               'featureList': [features[i][0] for i in FEATURE_ORDER],
               'screenshot':[BASE+'assets/'+s+'-'+self.lang+'.webp' for s in ('dave','tank','map','record')]}
        self.page('index', title, desc, body, [app,faqs_schema([self.letters, *self.qa])], f'<script defer src="{a}preview.js"></script>')

    def check_photo(self):
        t = self.t
        return f"""<section class="photo-tool" id="check-photo"><h2>{t('Does my photo still have a date and location?', '我的照片里还留着时间和地点吗？')}</h2>
<p>{t('Choose a JPEG to check its EXIF capture time and GPS tags. This page only reads the file on your device. It never uploads the photo or displays the coordinates.', '选一张 JPEG 照片，看看 EXIF 里有没有拍摄时间和定位。这个网页只在你的设备上读取照片，不上传，也不显示具体坐标。')}</p>
<div class="checker" hidden>
<label class="pick"><span>{t('Choose a JPEG', '选择 JPEG 照片')}</span><input id="photo" type="file" accept="image/jpeg,.jpg,.jpeg"></label>
<output for="photo" id="result" aria-live="polite" aria-atomic="true"></output></div>
<noscript>{t('Enable JavaScript to check a photo, or open the photo’s information panel on your phone.', '打开 JavaScript 可以在本页检查照片。也可以直接在手机相册里看照片信息。')}</noscript>
<p class="note">{t('Missing tags? Messaging apps sometimes strip them. Try the original file. This check cannot rule out location clues elsewhere in the photo.', '没读到？聊天软件有时会清掉这些信息，换张原图试试。照片里的路牌等线索也可能透露地点。')}</p>
<p class="samples">{t('Try an illustration with sample data', '下载示例图试试，拍摄信息为演示数据')} ·
<a href="{self.assets}sample-dated.jpg" download>{t('Date only', '仅时间')}</a> ·
<a href="{self.assets}sample-mapped.jpg" download>{t('Date and GPS', '时间和定位')}</a></p></section>"""

    def all_guides(self):
        t = self.t
        title = t('OhMyCatch guides', '使用指南')
        desc = t('Welcome a new fish to your tank, read a letter from Dave or look up a favorite day on the water.', '从第一条游进鱼缸的鱼，到 Dave 寄来的第一封信。')
        items = [(self.guides[i][0] + '.html', self.guides[i][1]['title']) for i in FEATURE_ORDER]
        items.insert(2, ('rainbow-trout.html', self.trout_title))
        items.append(('private-fishing-log.html#check-photo',t('Does my photo still have a date and location?', '我的照片里还留着时间和地点吗？')))
        icons = ['aquarium','watch-0','best_catch_medal','nav_map','camera_retro','action_note']
        rows = ''.join(f'<li><a href="{link}">{self.icon(icon)}<span>{e(text)}</span> <span aria-hidden="true">›</span></a></li>' for (link,text),icon in zip(items,icons))
        self.page('guides',title+' | OhMyCatch',desc,f"""<div class="spread directory">
<div><h1>{title}</h1><p class="lede">{desc}</p><ul class="links">{rows}</ul></div>
<img src="{self.assets}hello-0.webp" width="444" height="540" alt="" class="guide-dave"></div>""")

    def back(self):
        return '<a class="back" href="guides.html"><span aria-hidden="true">‹</span> '+self.t('All guides','全部指南')+'</a>'

    def guide(self, pos, slug, x):
        t = self.t
        steps = ''.join(f'<li><h2>{e(title)}</h2><p>{e(detail)}</p></li>' for title, detail in x['steps'])
        caption = [t('Fishing spots around San Francisco Bay.', '地图上的旧金山湾钓点。'),
                   t('One rainbow trout, with its length, weight and location.', '虹鳟的体长、重量和钓点都在同一条记录里。'),
                   t('Dave found two rainbow trout records. The longest was 43.5 cm.', 'Dave 找到了两次虹鳟记录，最长的一条有 43.5 厘米。'),
                   t('This rainbow trout leads back to two records.', '点这条虹鳟，可以找到两次记录。')][pos]
        extra = js = ''
        if slug == 'private-fishing-log':
            extra = self.check_photo()
            js = f'<script src="{self.assets}photo.js" defer></script><script src="{self.assets}check.js" defer></script>'
        anchor = f'<a class="jump" href="#check-photo">{t("Check a photo on this device","在本机检查照片信息")} ↓</a>' if extra else ''
        related = ('rainbow-trout.html', self.trout_title) if pos > 0 else ('private-fishing-log.html', self.guides[1][1]['title'])
        body = f"""<article class="spread article"><div class="column">
{self.back()}<h1>{e(x['title'])}</h1><p class="lede">{e(x['answer'])}</p>{anchor}
<ol class="steps">{steps}</ol>
<p class="tip">{e(x['tip'])}</p></div>
<figure><div class="art">{self.phone("city" if pos == 0 else SCREENS[pos])}</div><figcaption>{caption}</figcaption></figure>
<div class="tail">{extra}<section class="qa"><h2>{e(x['question'])}</h2><p>{e(x['reply'])}</p></section>
<a href="{related[0]}" class="more">{e(related[1])} <span aria-hidden="true">›</span></a>
{self.stores(slug)}</div></article>"""
        article = {'@type':'Article','headline':x['title'],'inLanguage':LOCALES[self.lang],
                   'description':x['answer'],'url':url(self.lang,slug),
                   'author':{'@type':'Organization','name':'OhMyCatch','url':BASE},
                   'image':BASE+'assets/'+('city' if pos == 0 else SCREENS[pos])+'-'+self.lang+'.webp'}
        self.page(slug,x['title']+' | OhMyCatch', x['answer'], body, [article,faqs_schema([(x['question'],x['reply'])])], js)

    def story(self):
        t = self.t
        lead = t('In this sample fishing log, one rainbow trout set two personal bests. It measured 43.5 cm and weighed 970 g.',
                 '这组示例里有两次虹鳟记录。最长的那条是 43.5 厘米，最重的是 970 克。巧的是，两项纪录都来自同一条鱼。')
        scenes = [
            ('record', t('Open the original catch','先看当天的鱼获'),t('December 14, 8:22 am at Harbourfront. The entry includes both measurements and the spot on the map.', '12 月 14 日早上 8 点 22 分，地点是 Harbourfront。体长、重量和地图都在这条记录里。')),
            ('dave', t('Dave remembers the length','Dave 还记得它有多长'),t('At the Pier, Dave finds two rainbow trout entries and reports the longest length. Tap View log to check the details.', '码头的 Dave 找到两次虹鳟记录，还报出了最长的一条。点「看记录」就能核对。')),
            ('tank', t('Find the trout in your tank','到鱼缸里找它'),t('Two trips, one rainbow trout in the tank. Tap the trout, then View 2 records to revisit either day. View species takes you to the illustrated guide.', '两次出钓，缸里只有一条虹鳟。点点它，再点「记录 · 2」，两天的记录都在。想知道它爱待在哪儿，就点「打开物种页」。'))
        ]
        gallery = ''.join(f'<figure>{self.phone(k)}<figcaption><h2>{e(h)}</h2><p>{e(p)}</p></figcaption></figure>' for k,h,p in scenes)
        body = f"""<article class="spread story">{self.back()}<h1>{self.trout_title}</h1>
<p class="lede">{lead}</p><p class="note">{t('Sample records from OhMyCatch.', '以下画面来自 OhMyCatch 的示例记录。')}</p><div class="gallery">{gallery}</div>
<section class="qa"><h2>{t('Is a steelhead a rainbow trout?', '钢头鳟也是虹鳟吗？')}</h2>
<p>{t('Yes. Rainbow trout can spend their whole lives in freshwater. Those that migrate out to sea and return to spawn are called steelhead.', '是的。有的虹鳟一生都在淡水里，有的会游向大海，再回淡水产卵。后者也叫钢头鳟。')}
<a href="https://www.fws.gov/species/rainbow-trout-oncorhynchus-mykiss">{t('U.S. Fish &amp; Wildlife Service', '美国鱼类及野生动物管理局')}</a></p></section>
<a class="more" href="ask-dave.html">{t('Ask about your own catches', '去码头问问 Dave')} <span aria-hidden="true">›</span></a>{self.stores('rainbow-trout')}</article>"""
        self.page('rainbow-trout',self.trout_title+' | OhMyCatch',lead,body)

    def support(self):
        t = self.t
        title = t('Help & support', '帮助与联系')
        lead = t('Need a hand with your aquarium, a letter from Dave or a subscription?', '关于鱼缸、Dave 的来信或订阅，有什么想问的？')
        pairs = [self.letters, self.qa[0],
            (t('Where do I find my fishing history?', '去哪里找以前的鱼获？'),
             t('Open Catches to browse your entries, or ask Dave at the Pier. If you remember the species, tap that fish in the Aquarium to see its records.', '可以在「渔获」里翻看记录，也可以到码头问 Dave。记得鱼种的话，在鱼缸里点那条鱼就能找到它的记录。')),
            (t('Why is the location missing from a photo?', '为什么有的照片没有地点？'),
             t('The camera may not have saved a location, or an app may have removed it when sending a copy. Try the original photo and check the spot before you save.',
               '相机可能没有记录位置，也可能是转发时去掉了定位。换张原图试试，保存前再核对地点。')),
            self.qa[1], self.qa[2],
            (t('Do I need an account?', '要注册账号吗？'),
             t('No account is needed to save catches. Your log is stored locally. Before deleting the app or moving to a new device, keep a separate copy of the photos and details you want to save.',
               '记录鱼获不用注册，记录保存在设备上。删掉 App 或更换手机前，请另存一份想保留的照片和记录。')),
            (t('When is my data sent online?', '什么情况下会联网发送数据？'),
             t('Optional Fish ID sends your selected photo and available capture time and coordinates. Chat sends your question and can include relevant record details. You can choose a species manually.',
               '选择 AI 识鱼时，会发送所选照片和其中可用的拍摄时间、坐标。对话会发送你的问题，也可能带上相关记录。你可以自己选鱼种。')),
            (t('How do I manage Premium?', '在哪里管理 Premium？'),
             t('Open subscriptions in the store where you purchased Premium, using the same store account. You can review the renewal date or cancel there.',
               '用购买时的商店账号打开订阅管理页面，就能查看续订日期或取消订阅。'))]
        name = t('Common questions', '常见问题')
        body = f"""<article class="reading support"><h1>{title}</h1><p class="lede">{lead}</p>
<p>{t('Email us at', '发邮件给我们')} <a href="mailto:{MAIL}">{MAIL}</a>{t('. Include your phone model and app version. You can leave out private fishing spots.', '，写上手机型号和 App 版本就好。私人钓点不用发。')}</p>
<div class="quick"><a href="guides.html">{t('All guides','使用指南')}</a><a href="private-fishing-log.html#check-photo">{t('Check a photo','检查照片信息')}</a><a href="privacy.html">{t('Privacy policy','隐私政策')}</a></div>
<h2>{name}</h2>{self.questions(pairs)}
<div class="quick"><a href="https://support.apple.com/{t('en-us','zh-cn')}/118428">{t('Apple subscription help','Apple 订阅帮助')}</a><a href="https://support.google.com/googleplay/answer/7018481?hl={t('en','zh-Hans')}">{t('Google Play subscription help','Google Play 订阅帮助')}</a></div>
{self.stores('support')}</article>"""
        self.page('support',title+' | OhMyCatch',lead,body,[faqs_schema(pairs)])

    def build(self):
        self.home()
        self.all_guides()
        for i,(slug,data) in enumerate(self.guides):
            self.guide(i,slug,data)
        self.story()
        self.support()
        for slug, versions in POLICIES.items():
            x = versions[self.lang]
            body = f"""<article class="reading legal"><h1>{e(x['title'])}</h1><p class="date">{e(x['date'])}</p>{x['html']}</article>"""
            self.page(slug,x['title']+' | OhMyCatch', 'OhMyCatch · '+x['title']+' · '+x['date'], body)


if __name__ == '__main__':
    for language in LOCALES:
        Site(language).build()
    locs = [f'<url><loc>{url(language,slug)}</loc></url>' for language in LOCALES for slug in ROUTES]
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + '\n'.join(locs) + '\n</urlset>\n')
    (OUT/'.nojekyll').touch()
    print(f'{len(locs)} pages built in {OUT}')
