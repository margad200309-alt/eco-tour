#!/usr/bin/env python3
"""Static generator for the ECU Tour site. Writes pages + js/i18n.js into the site root (ECU_OUT, default: the folder above src/)."""
import html, json, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.environ.get("ECU_OUT", os.path.dirname(HERE))

# ---------------------------------------------------------------------
# SITE CONFIG: the single place to change business details.
# LIVE=False keeps the site out of search engines (noindex) and hides
# unverified prices from structured data until real data is confirmed.
# ---------------------------------------------------------------------
import datetime, re
CFG = {
    "base": "https://margad200309-alt.github.io/eco-tour/",   # canonical base URL, trailing slash
    "live": False,                       # set True only when all business details are real
    "phone_display": "+976 9900 0000",   # SAMPLE
    "phone_tel": "+97699000000",         # SAMPLE
    "whatsapp": "97699000000",           # SAMPLE, digits only
    "email": "info@ecutour.mn",          # SAMPLE
    "facebook": "https://www.facebook.com/sodonlineshop88",
    "form_endpoint": "",                 # e.g. https://formspree.io/f/xxxxxxx (public form id, not a secret)
}
YEAR = datetime.date.today().year
BASE_PATH = re.sub(r"^https?://[^/]+", "", CFG["base"])  # "/eco-tour/"
CSP = ("default-src 'self'; img-src 'self' data:; style-src 'self' 'unsafe-inline'; script-src 'self'; "
       "font-src 'self'; connect-src 'self' https:; form-action 'self' mailto:; base-uri 'self'; object-src 'none'")

def demo(x):
    """Show a demo/sample disclaimer only while the site is not live."""
    return "" if CFG["live"] else x

def apply_cfg(doc):
    """Swap the sample contact tokens used in templates for the configured values."""
    return (doc.replace("https://wa.me/97699000000", "https://wa.me/" + CFG["whatsapp"])
               .replace("tel:+97699000000", "tel:" + CFG["phone_tel"])
               .replace("+976 9900 0000", CFG["phone_display"])
               .replace("info@ecutour.mn", CFG["email"])
               .replace("https://www.facebook.com/sodonlineshop88", CFG["facebook"]))

def webp(doc):
    """Wrap every responsive img in a <picture> with a WebP source of the same widths."""
    def rep(m):
        tag = m.group(0)
        srcset = re.search(r'srcset="([^"]+)"', tag).group(1)
        sizes = re.search(r'sizes="([^"]+)"', tag)
        ws = re.sub(r"\.jpg", ".webp", srcset)
        return f'<picture><source type="image/webp" srcset="{ws}"{(" sizes=" + chr(34) + sizes.group(1) + chr(34)) if sizes else ""}>{tag}</picture>'
    return re.sub(r'<img src="img/[^"]+\.jpg" srcset="[^"]+"[^>]*>', rep, doc)

DICT = {}
TOURS = json.load(open(os.path.join(HERE, "tours.json"), encoding="utf-8"))["tours"]

def t(key, mn, en, tag=None, attrs="", html_=False):
    DICT[key] = [mn, en]
    body = mn if html_ else html.escape(mn)
    h = ' data-html' if html_ else ''
    if tag:
        return f'<{tag} data-t="{key}"{h}{(" " + attrs) if attrs else ""}>{body}</{tag}>'
    return f'<span data-t="{key}"{h}>{body}</span>'

def a(key, mn, en):  # register for attribute use; returns mn text
    DICT[key] = [mn, en]
    return html.escape(mn)

ARR = '<svg viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 10h14M12 5l5 5-5 5"/></svg>'
WA_SVG = '<svg viewBox="0 0 32 32" fill="#fff" aria-hidden="true"><path d="M16 3a13 13 0 0 0-11.2 19.6L3 29l6.6-1.7A13 13 0 1 0 16 3zm0 23.6c-2 0-4-.6-5.7-1.6l-.4-.2-3.9 1 1-3.8-.3-.4A10.6 10.6 0 1 1 16 26.6zm5.8-7.9c-.3-.2-1.9-.9-2.2-1s-.5-.2-.7.2-.8 1-1 1.2-.4.2-.7 0a8.7 8.7 0 0 1-4.3-3.8c-.3-.6.3-.5.9-1.7.1-.2 0-.4 0-.5l-1-2.4c-.3-.6-.5-.5-.7-.5h-.6a1.2 1.2 0 0 0-.9.4 3.6 3.6 0 0 0-1.1 2.7 6.3 6.3 0 0 0 1.3 3.3 14.4 14.4 0 0 0 5.5 4.9c2 .9 2.8.9 3.9.8a3.2 3.2 0 0 0 2.1-1.5 2.6 2.6 0 0 0 .2-1.5c-.1-.2-.3-.3-.7-.5z"/></svg>'

# ---------- shared UI strings used by JS ----------
for k, mn, en in [
    ("u.days", "өдөр", "days"), ("u.from", "Эхлэх үнэ", "From"), ("u.itin", "Хөтөлбөр үзэх", "View itinerary"), ("p.copied","Хуулагдлаа","Copied"),
    ("u.empty", "Энэ ангилалд аялал алга.", "No journeys in this category."),
    ("u.duration", "Хугацаа", "Duration"), ("u.region", "Бүс нутаг", "Region"), ("u.season", "Тохиромжтой улирал", "Best season"),
    ("u.fromP", "Нэг хүнд, эхлэх үнэ", "From, per person"), ("u.day", "Өдөр", "Day"),
    ("u.group", "Хувийн эсвэл 8 хүртэлх хүнтэй жижиг групп", "Private, or a small group of up to 8"),
    ("u.few", "Ердөө {n} суудал үлдсэн", "Only {n} seats left"), ("u.open", "{n} суудал сул", "{n} seats open"),
    ("u.choose", "Сонгох", "Choose"), ("u.nodep", "2027 онд тогтмол хуваарьгүй. Хувийн аялал болгон зохион байгуулна.", "No fixed 2027 departure. We run it as a private journey on your dates."),
    ("u.private", "Хувийн аялал асуух", "Ask for a private trip"), ("u.next", "Дараагийн аялал", "Next journey"),
    ("u.pp", "нэг хүнд", "per person"), ("u.undecided", "Хараахан шийдээгүй", "Not decided yet"), ("u.custom", "Өөрийн аялал", "My own itinerary"),
    ("u.anydate", "Өөр өдөр", "My own dates"),
    ("e.name", "Нэрээ оруулна уу.", "Please enter your name."), ("e.mail", "Имэйл хаягаа зөв оруулна уу, жишээ нь name@gmail.com", "Please enter a valid email, for example name@gmail.com"),
    ("f.name", "Нэр", "Name"), ("f.mail", "Имэйл", "Email"), ("f.phone", "Утас/WhatsApp", "Phone/WhatsApp"), ("f.tour", "Аялал", "Journey"),
    ("f.when", "Хугацаа", "When"), ("f.pp", "Аялагчид", "Travellers"), ("f.int", "Сонирхол", "Interests"), ("f.msg", "Нэмэлт", "Notes"),
    ("s.subject", "Аяллын хүсэлт", "Trip request"),
    ("u.groupS", "Группийн хэмжээ", "Group size"), ("u.groupV", "Хувийн эсвэл 8 хүртэл хүн", "Private, or up to 8"),
    ("u.diff", "Хүндрэл", "Difficulty"), ("u.nextd", "Дараагийн хуваарь", "Next departure"), ("u.ondemand", "Хүсэлтээр", "On request"),
    ("todo", "Мэдээлэл оруулна", "To be added"),
    ("td.whatin","Аялалд юу багтах вэ","What the journey includes"),
    ("p.sending","Илгээж байна…","Sending…"),("p.sent","Баярлалаа! Хүсэлт тань хүлээн авагдлаа. Нэг ажлын өдөрт багтаан хариулна.","Thank you, we have received your request and will reply within one working day."),
    ("p.fail","Хүсэлт илгээгдсэнгүй. Доорх имэйл эсвэл WhatsApp-аар илгээнэ үү.","Your request could not be sent. Please send it by email or WhatsApp below."),
    ("e.phone","Утасны дугаараа улсын кодтой нь оруулна уу, жишээ нь +44 7700 900123","Please enter your phone number with the country code, for example +44 7700 900123"),
    ("e.date","Ирээдүйн огноо сонгоно уу.","Please choose a future date."),("f.date","Эхлэх огноо","Start date"),
]:
    DICT[k] = [mn, en]

NAV = [("home", "index.html", "Нүүр", "Home"), ("tours", "tours.html", "Аяллууд", "Our tours"), ("departures", "departures.html", "Хуваарь", "Departures"),
       ("guide", "guide.html", "Гарын авлага", "Travel guide"), ("about", "about.html", "Бидний тухай", "About us"), ("contact", "contact.html", "Холбоо барих", "Contact"),
       ("plan", "plan.html", "Аялал төлөвлөх", "Plan your trip")]

ICO = {  # small line icons (stroke = currentColor)
    "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21z"/><circle cx="12" cy="9.5" r="2.5"/></svg>',
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2"/></svg>',
    "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/></svg>',
    "fb": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M15 3h-2.5A3.5 3.5 0 0 0 9 6.5V10H6.5v3.5H9V21h3.5v-7.5h2.8l.7-3.5h-3.5V7.2c0-.7.4-1 1-1H15z"/></svg>',
    "group": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="9" cy="8" r="3"/><path d="M3 20c0-3.3 2.7-6 6-6s6 2.7 6 6"/><circle cx="17" cy="9" r="2.3"/><path d="M16 14.2c2.8.3 5 2.6 5 5.8"/></svg>',
    "compass": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><circle cx="12" cy="12" r="9"/><path d="M15.5 8.5l-2 5-5 2 2-5z"/></svg>',
    "ger": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M3 19v-6l9-5 9 5v6z"/><path d="M3 13c3-1.6 6-2.3 9-2.3s6 .7 9 2.3"/><path d="M10 19v-4h4v4"/><path d="M12 8V5"/></svg>',
    "chat": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M4 5h16v11H9l-5 4z"/><path d="M8 9h8M8 12h5"/></svg>',
}
FLAG_MN = '<svg viewBox="0 0 60 30" aria-hidden="true"><rect width="60" height="30" fill="#c4272f"/><rect x="20" width="20" height="30" fill="#015197"/><g fill="#f9cf02"><circle cx="10" cy="7" r="1.6"/><circle cx="10" cy="11" r="2.3"/><path d="M7.4 13.3h5.2l-2.6 2.2z"/><rect x="7.4" y="16.6" width="5.2" height="1"/><rect x="7.4" y="24" width="5.2" height="1"/><rect x="5.2" y="16.6" width="1.3" height="8.4"/><rect x="13.5" y="16.6" width="1.3" height="8.4"/><circle cx="10" cy="20.8" r="2.1"/></g></svg>'
FLAG_EN = '<svg viewBox="0 0 60 30" aria-hidden="true"><clipPath id="ukc"><path d="M30 15h30v15zv15H0zH0V0zV0h30z"/></clipPath><rect width="60" height="30" fill="#012169"/><path d="M0 0l60 30M60 0L0 30" stroke="#fff" stroke-width="6"/><path d="M0 0l60 30M60 0L0 30" clip-path="url(#ukc)" stroke="#c8102e" stroke-width="4"/><path d="M30 0v30M0 15h60" stroke="#fff" stroke-width="10"/><path d="M30 0v30M0 15h60" stroke="#c8102e" stroke-width="6"/></svg>'

def header():
    sheet = "".join(f'<a href="{h}" data-p="{p}">{t("nav."+p, mn, en)}</a>' for p, h, mn, en in NAV[:-1])
    return f'''<a class="skip" href="#main">{t("skip","Үндсэн агуулга руу","Skip to content")}</a>
<header class="hdr"><div class="hwrap">
<div class="hl"></div>
<div class="hc"><a class="brand" href="index.html"><img src="logo.jpg" alt="" width="40" height="40">ECU Tour</a>
<button class="burger" type="button" aria-expanded="false" aria-controls="sheet" aria-label="{a('aria.menu','Цэс','Menu')}" data-t-aria-label="aria.menu"><span></span></button></div>
<div class="hr"><a class="btn hcta" href="plan.html" data-p="plan">{t("cta.plan","Аяллаа төлөвлөх","Plan your trip")}</a></div>
</div></header>
<div class="scrim" aria-hidden="true"></div>
<div class="sheet" id="sheet" aria-hidden="true">
<div class="shd"><a class="brand" href="index.html"><img src="logo.jpg" alt="" width="40" height="40">ECU Tour</a><button class="sx" type="button" aria-label="{a('aria.close','Хаах','Close')}" data-t-aria-label="aria.close">&times;</button></div>
<nav class="snav" aria-label="{a('aria.nav','Үндсэн цэс','Main menu')}" data-t-aria-label="aria.nav">{sheet}</nav>
<a class="btn big scta" href="plan.html" data-p="plan">{t("cta.plan","Аяллаа төлөвлөх","Plan your trip")}{ARR}</a><p class="scon"><a href="https://wa.me/97699000000">WhatsApp</a><a href="tel:+97699000000">+976 9900 0000</a><a href="mailto:info@ecutour.mn">info@ecutour.mn</a></p></div>
<div class="lang" role="group" aria-label="Хэл / Language"><button type="button" data-lang="mn" aria-pressed="true" aria-label="Монгол" title="Монгол">{FLAG_MN}</button><button type="button" data-lang="en" aria-pressed="false" aria-label="English" title="English">{FLAG_EN}</button></div>'''

def footer():
    links = "".join(f'<li><a href="{h}">{t("nav."+p, mn, en)}</a></li>' for p, h, mn, en in NAV)
    tours = "".join(f'<li><a href="tour-{x["id"]}.html" data-tn="{x["id"]}">{html.escape(x["mn"]["name"])}</a></li>' for x in TOURS)
    gal = "".join(f'<a href="tour-{x["id"]}.html"><img src="img/{x["img"]}-800.jpg" srcset="img/{x["img"]}-800.jpg 800w" sizes="(max-width:960px) 33vw, 200px" alt="" width="800" height="600" loading="lazy" decoding="async"><span class="vh" data-tn="{x["id"]}">{html.escape(x["mn"]["name"])}</span></a>' for x in TOURS)
    return f'''<footer class="ftr"><div class="wrap">
<div class="top">
<div><a class="brand" href="index.html"><img src="logo.jpg" alt="" width="40" height="40">ECU Tour</a>{t("ft.about","Элит Чанар Урлал ХХК-ийн аяллын брэнд. Монголын тал нутаг, говь, нуур, Алтай руу жижиг групп болон хувийн аялал.","The travel brand of Elite Chanar Urlal LLC. Small-group and private journeys across Mongolia's steppe, desert, lakes and Altai.","p",'class="small"')}</div>
<div><p class="fh">{t("ft.site","Сайт","Site")}</p><ul class="fl">{links}</ul></div>
<div><p class="fh">{t("ft.tours","Аяллууд","Journeys")}</p><ul class="fl">{tours}</ul></div>
<div><p class="fh">{t("ft.contact","Холбоо барих","Contact")}</p><ul class="fc"><li><i>{ICO["phone"]}</i><a href="https://wa.me/97699000000">+976 9900 0000</a></li><li><i>{ICO["mail"]}</i><a href="mailto:info@ecutour.mn">info@ecutour.mn</a></li><li><i>{ICO["fb"]}</i><a href="https://www.facebook.com/sodonlineshop88">Facebook</a></li><li><i>{ICO["pin"]}</i>{t("ft.city","Улаанбаатар хот","Ulaanbaatar, Mongolia")}</li></ul></div>
</div>
<div class="fgal">{gal}</div>
</div>
<div class="bot"><div class="wrap"><span>© {YEAR} ECU Tour · {t("ft.llc","Элит Чанар Урлал ХХК","Elite Chanar Urlal LLC")}</span>{demo('<span>'+t("ft.demo","Демо хувилбар: үнэ, хуваарь, холбоо барих мэдээлэл нь жишээ","Demo version: prices, dates and contact details are placeholders")+'</span>')}</div></div>
</footer>
<a class="wa" href="https://wa.me/97699000000" aria-label="{a('aria.wa','WhatsApp-аар бичих','Chat on WhatsApp')}" data-t-aria-label="aria.wa">{WA_SVG}</a>
<div class="mbar"><a class="btn" href="plan.html">{t("cta.plan","Аяллаа төлөвлөх","Plan your trip")}</a><a class="mwa" href="https://wa.me/97699000000" aria-label="WhatsApp">{WA_SVG}</a></div>'''

# Inner pages get a photo banner holding the breadcrumb and the page title (moved out of .phead).
BANNER = {"tours": "gobi", "about": "eagle", "departures": "naadam", "plan": "khuvsgul", "guide": "orkhon", "contact": "winter", "nf": "winter"}
def banner(name, body):
    img = BANNER.get(name)
    if not img or '<div class="wrap phead' not in body:
        return body, False
    m_h1 = re.search(r'<h1\b[^>]*>.*?</h1>', body, re.S)
    if not m_h1:
        return body, False
    h1 = m_h1.group(0); body = body.replace(h1, "", 1)
    m_cr = re.search(r'<p class="crumb">.*?</p>', body, re.S)
    crumb = ""
    if m_cr:
        crumb = m_cr.group(0); body = body.replace(crumb, "", 1)
    ban = (f'<section class="pban"><img src="img/{img}.jpg" srcset="img/{img}-800.jpg 800w, img/{img}.jpg 1200w" sizes="100vw" alt="" width="1200" height="900" fetchpriority="high">'
           f'<div class="wrap">{crumb}{h1}</div></section>\n')
    return ban + body, True

PAGES = []
def page(name, file, title_mn, title_en, desc_mn, body, css="", over=False, extra_attrs="", og_img="hero-1200.jpg"):
    body, has_ban = banner(name, body)
    over = over or has_ban
    cls = ' class="over"' if over else ""
    url = CFG["base"] + ("" if file == "index.html" else file)
    robots = "index,follow" if CFG["live"] and file != "404.html" else "noindex,follow"
    base_tag = f'<base href="{BASE_PATH}">\n' if file == "404.html" else ""
    doc = f'''<!DOCTYPE html>
<html lang="mn">
<head>
<meta charset="utf-8">
{base_tag}<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="{CSP}">
<title>{html.escape(title_mn)}</title>
<meta name="description" content="{html.escape(desc_mn)}">
<meta name="robots" content="{robots}">
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="ECU Tour">
<meta property="og:locale" content="mn_MN">
<meta property="og:locale:alternate" content="en_US">
<meta property="og:url" content="{url}">
<meta property="og:title" content="{html.escape(title_mn)}">
<meta property="og:description" content="{html.escape(desc_mn)}">
<meta property="og:image" content="{CFG["base"]}img/{og_img}">
<meta name="twitter:card" content="summary_large_image">
<meta name="theme-color" content="#ffffff">
<link rel="icon" type="image/png" sizes="32x32" href="favicon-32.png">
<link rel="apple-touch-icon" href="apple-touch-icon.png">
<link rel="preload" href="fonts/mulish-cyrillic-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="fonts/mulish-cyrillic-ext-wght-normal.woff2" as="font" type="font/woff2" crossorigin>
<link rel="stylesheet" href="css/site.css">
<style>
.skip{{position:absolute;left:-999px;top:8px;z-index:99;background:var(--char);color:#fff;padding:10px 16px}}.skip:focus{{left:8px}}
{css}
</style>
</head>
<body data-page="{name}" data-title-mn="{html.escape(title_mn)}" data-title-en="{html.escape(title_en)}"{extra_attrs}{cls}>
{header()}
<main id="main">
{body}
</main>
{footer()}
<script src="js/data.js"></script>
<script src="js/i18n.js"></script>
<script src="js/site.js"></script>
</body>
</html>
'''
    PAGES.append(file)
    open(os.path.join(OUT, file), "w", encoding="utf-8").write(webp(apply_cfg(doc)))

# =====================================================================
# HOME
# =====================================================================
home_css = '''
/* HERO: full-screen fading slider */
.hero{position:relative;height:100svh;min-height:560px;color:#fff;background:#1f1f1f;overflow:hidden}
.slide{position:absolute;inset:0;display:grid;align-items:center;opacity:0;visibility:hidden;transition:opacity 1.1s var(--ease),visibility 0s 1.1s}
.slide.on{opacity:1;visibility:visible;transition:opacity 1.1s var(--ease)}
.slide>img,.slide>picture>img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover}
.slide.on>img,.slide.on>picture>img{animation:kb 9s ease-out both}
.slide.flip>img,.slide.flip>picture>img{transform:scaleX(-1);object-position:42% 55%}
.slide.flip.on>img,.slide.flip.on>picture>img{animation:kbf 9s ease-out both}
@keyframes kbf{from{transform:scaleX(-1) scale(1.1)}to{transform:scaleX(-1) scale(1)}}
.slide::after{content:"";position:absolute;inset:0;background:linear-gradient(90deg,rgba(0,0,0,.66) 0%,rgba(0,0,0,.38) 45%,rgba(0,0,0,.05) 80%),linear-gradient(0deg,rgba(0,0,0,.4),rgba(0,0,0,0) 40%)}
.slide .wrap{position:relative;z-index:1;width:100%;padding-top:70px;padding-bottom:90px}
.hcap{max-width:640px}
.hcap h1,.hcap .h1{font:500 clamp(38px,4.8vw,62px)/1.12 var(--sans);letter-spacing:-.01em;margin:0;text-wrap:balance}
.hcap p{max-width:46ch;margin-top:20px;font-size:clamp(16px,1.25vw,18px);color:rgba(255,255,255,.88)}
.slide.on .hcap>*{animation:capin 1s var(--ease) both}
.slide.on .hcap>*:nth-child(2){animation-delay:.12s}.slide.on .hcap>*:nth-child(3){animation-delay:.24s}.slide.on .hcap>*:nth-child(4){animation-delay:.36s}
@keyframes capin{from{opacity:0;transform:translateY(26px)}to{opacity:1;transform:none}}
.hcap .ctas{display:flex;flex-wrap:wrap;gap:12px;margin-top:32px;align-items:center}
.hcap .trust{margin-top:18px;font-size:14px;color:rgba(255,255,255,.78)}
.hnav{position:absolute;z-index:2;left:0;right:0;bottom:clamp(24px,5vh,48px)}
.hnav .wrap{display:flex;align-items:center;gap:18px}
.dots{display:flex;gap:10px}
.dots button{width:34px;height:20px;padding:0;border:0;background:none;cursor:pointer;display:grid;align-items:center}
.dots button::before{content:"";height:3px;border-radius:2px;background:rgba(255,255,255,.4);transition:background .3s}
.dots button[aria-current=true]::before{background:#fff}
.hnav .ar{width:42px;height:42px;border-radius:50%;border:1px solid rgba(255,255,255,.6);background:transparent;color:#fff;cursor:pointer;display:grid;place-items:center;transition:background .3s}
.hnav .ar:hover{background:rgba(255,255,255,.15)}
.hnav .ar svg{width:18px;height:18px}.hnav .ar.pv svg{transform:rotate(180deg)}
@media(max-width:700px){.hero{height:92svh}.slide{align-items:end}.slide .wrap{padding-bottom:110px}.slide::after{background:linear-gradient(0deg,rgba(0,0,0,.82) 0%,rgba(0,0,0,.5) 50%,rgba(0,0,0,.15) 100%)}.hcap .ctas{display:grid;grid-template-columns:1fr}.hcap .ctas .btn{width:100%}.hnav .ar{display:none}}

/* LEFT title column + RIGHT content column (repeating pattern) */
.lr{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,3fr);gap:clamp(28px,4vw,64px);align-items:start}
.lcol{position:sticky;top:110px;display:grid;gap:18px;justify-items:start}
.lcol .lead{font-size:15px}
@media(max-width:900px){.lr{grid-template-columns:1fr}.lcol{position:static}}

/* intro: photo collage + text */
.intro{display:grid;grid-template-columns:minmax(0,1.25fr) minmax(0,1fr);gap:clamp(32px,5vw,80px);align-items:center}
.collage{position:relative;padding:0 clamp(24px,4vw,56px) clamp(40px,5vw,70px) 0}
.collage .c1{aspect-ratio:16/11}
.collage .c2{position:absolute;right:0;bottom:0;width:46%;aspect-ratio:4/3;border:5px solid #fff;box-shadow:0 18px 40px rgba(0,0,0,.18)}
.ibody{display:grid;gap:18px;justify-items:start}
.ibody p{color:var(--mut)}
@media(max-width:860px){.intro{grid-template-columns:1fr}}

/* signature experiences: tall portrait cards */
.mgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(14px,1.8vw,24px)}
.mcard{position:relative;display:block;aspect-ratio:3/4.4;border-radius:var(--r);overflow:hidden;color:#fff;text-decoration:none;box-shadow:var(--shadow);transition:transform .45s var(--ease)}
.mcard:hover{transform:translateY(-6px)}
.mcard .frame{position:absolute;inset:0;border-radius:0}
.mcard .frame::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.55) 0%,rgba(0,0,0,0) 32%,rgba(0,0,0,0) 52%,rgba(0,0,0,.78) 100%)}
.mcard h3{position:absolute;top:20px;left:20px;right:20px;z-index:1;font-size:clamp(16px,1.35vw,19px);text-transform:uppercase;letter-spacing:.03em}
.mcard p{position:absolute;left:20px;right:20px;bottom:20px;z-index:1;font-size:14px;color:rgba(255,255,255,.9)}
@media(max-width:700px){.mgrid{grid-template-columns:1fr}.mcard{aspect-ratio:4/3.6}}

/* destinations: 3D coverflow */
.cover{position:relative;height:clamp(400px,40vw,500px);perspective:1200px}
.cv{position:absolute;top:0;left:50%;width:clamp(230px,22vw,300px);height:100%;margin-left:calc(clamp(230px,22vw,300px)/-2);border-radius:var(--r);overflow:hidden;color:#fff;text-decoration:none;box-shadow:0 18px 40px rgba(0,0,0,.22);transition:transform .7s var(--ease),filter .7s var(--ease),opacity .7s var(--ease);will-change:transform}
.cv img{width:100%;height:100%;object-fit:cover}
.cv::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,0) 40%,rgba(0,0,0,.82) 100%)}
.cvc{position:absolute;left:20px;right:20px;bottom:20px;z-index:1;display:grid;gap:6px;justify-items:start}
.cvc .dm{font:600 12px var(--sans);background:rgba(255,255,255,.18);backdrop-filter:blur(6px);padding:5px 10px;border-radius:999px}
.cvc h3{font-size:22px}
.cvc p{font-size:14px;color:rgba(255,255,255,.86)}
.cvc .go{margin-top:6px;display:inline-flex;align-items:center;justify-content:center;width:44px;height:34px;border:1px solid rgba(255,255,255,.8);border-radius:6px}
.cvc .go svg{width:18px;height:18px}
.cover:not(.on){display:grid;grid-auto-flow:column;grid-auto-columns:clamp(230px,70vw,300px);gap:16px;overflow-x:auto;height:auto;perspective:none;scroll-snap-type:x mandatory}
.cover:not(.on) .cv{position:relative;left:auto;margin:0;aspect-ratio:3/4.4;height:auto;scroll-snap-align:start}
.arrows{display:flex;gap:10px}
.arrows button{width:48px;height:48px;border:1px solid var(--char);background:#fff;border-radius:50%;cursor:pointer;display:grid;place-items:center;color:var(--ink);transition:background .3s,color .3s}
.arrows button:hover{background:var(--char);color:#fff}
.arrows svg{width:18px;height:18px}
.arrows button:first-child svg{transform:rotate(180deg)}

/* featured journeys: card row */
.feat{display:grid;grid-auto-flow:column;grid-auto-columns:minmax(260px,calc((100% - 48px)/2.25));gap:24px;overflow-x:auto;scroll-snap-type:x mandatory;padding:6px 4px 30px;margin:-6px -4px 0;scrollbar-width:thin}
.feat .tcard{scroll-snap-align:start}
@media(max-width:700px){.feat{grid-auto-columns:82%}}

/* why ECU Tour: icon list */
.why{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:1fr 1fr;gap:clamp(18px,2.4vw,30px)}
.why li{display:grid;grid-template-columns:44px minmax(0,1fr);gap:4px 18px;align-items:start;background:#fff;border-radius:var(--r);padding:24px;box-shadow:var(--shadow)}
.why i{grid-row:1/3;width:44px;height:44px;border-radius:8px;background:var(--char);color:#fff;display:grid;place-items:center}
.why i svg{width:22px;height:22px}
.why b{font:600 17px/1.35 var(--sans);text-transform:uppercase;letter-spacing:.02em}
.why span{color:var(--mut);font-size:15px}
@media(max-width:640px){.why{grid-template-columns:1fr}}

/* testimonials */
.shead{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:end;gap:16px 40px}
.tgrid{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(16px,2.4vw,28px);margin-top:clamp(28px,4vw,48px)}
.tgrid .todo-card{position:relative;min-height:220px;padding-top:78px}
.tgrid .todo-card::before{content:"“";position:absolute;top:8px;left:clamp(22px,3vw,32px);font:700 80px/1 Georgia,serif;color:var(--char);opacity:.18}
@media(max-width:860px){.tgrid{grid-template-columns:1fr}}

/* nomadic hospitality: wide image + text */
.cult{display:grid;grid-template-columns:minmax(0,1.3fr) minmax(0,1fr);gap:clamp(32px,5vw,72px);align-items:center}
.cult .frame{aspect-ratio:16/10.5}
.cult .ctext{display:grid;gap:18px;justify-items:start}
.cult .ctext p{color:var(--mut)}
@media(max-width:860px){.cult{grid-template-columns:1fr}}

/* closing CTA banner */
.ctab{position:relative;display:grid;grid-template-columns:minmax(0,260px) minmax(0,1fr) auto;align-items:center;gap:clamp(20px,3vw,44px);background:#fff;border-radius:var(--r);box-shadow:var(--shadow);overflow:hidden;padding-right:clamp(20px,3vw,40px)}
.ctab::before{content:"";position:absolute;inset:0 0 0 260px;background:url("data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' width='64' height='120'%3E%3Cpath d='M8 0l40 60-40 60' fill='none' stroke='%231f1f1f' stroke-opacity='.09' stroke-width='1.4'/%3E%3C/svg%3E") 0 50%/64px 100% repeat-x;pointer-events:none}
.ctab .frame{border-radius:0;height:100%;min-height:200px}
.ctab .ctx{position:relative;padding:28px 0;display:grid;gap:10px}
.ctab h2{font-size:clamp(22px,2.2vw,30px)}
.ctab p{color:var(--mut);max-width:52ch}
.ctab .acts{position:relative;display:flex;flex-wrap:wrap;gap:12px}
.ctab .wab{gap:10px}.ctab .wab svg{width:20px;height:20px}.ctab .wab svg path{fill:#1fa855}
@media(max-width:900px){.ctab{grid-template-columns:1fr;padding:0 0 24px}.ctab::before{display:none}.ctab .frame{min-height:0;aspect-ratio:16/8}.ctab .ctx,.ctab .acts{padding:0 24px}.ctab .acts{display:grid}.ctab .acts .btn{width:100%}}
'''
X = lambda img, alt_key, alt_mn, alt_en, w=1200, h=900, eager=False, sizes="(max-width:700px) 100vw, 50vw": f'<img src="img/{img}-800.jpg" srcset="img/{img}-800.jpg 800w, img/{img}.jpg 1200w" sizes="{sizes}" alt="{a(alt_key,alt_mn,alt_en)}" data-t-alt="{alt_key}" width="{w}" height="{h}"{"" if eager else " loading=" + chr(34) + "lazy" + chr(34)} decoding="async">'
dests = [
    ("Gobi", "gobi", "d.gobi", "Говь", "Gobi Desert", "Дуут манхан, Ёлын ам, Баянзагийн улаан хад.", "Singing dunes, Yolyn Am and the red Flaming Cliffs."),
    ("Central", "orkhon", "d.central", "Орхоны хөндий", "Orkhon Valley", "Эртний нийслэл Хархорум, голын хөндий, тахь.", "Ancient Karakorum, river meadows and wild horses."),
    ("North", "khuvsgul", "d.north", "Хөвсгөл нуур", "Lake Khövsgöl", "Тайгын ой, тунгалаг нуур, цаатан айл.", "Taiga forest, clear water and reindeer herders."),
    ("Festivals", "eagle", "d.altai", "Алтайн нуруу", "Altai Mountains", "Казах бүргэдчид, цаст оргил, намрын баяр.", "Kazakh eagle hunters, snow peaks, autumn festival."),
    ("Winter", "winter", "d.terelj", "Тэрэлж", "Terelj", "Өвлийн гэр, нохой чарга, мөсөн гол.", "Winter gers, dog sleds and frozen rivers."),
]
def _dmeta(c,k):
    ts=[x for x in TOURS if x["cat"]==c]; n=len(ts); lo=min(x["price"] for x in ts)
    return t(k+".m",f"{n} аялал · US${lo:,}-аас",f"{n} journey{'s' if n>1 else ''} · from US${lo:,}","span",'class="dm"')
strip = "".join(f'<a class="cv" href="tours.html#{c}">{X(img,k+".alt",mn,en,sizes="(max-width:700px) 70vw, 300px")}<div class="cvc">{_dmeta(c,k)}{t(k,mn,en,"h3")}{t(k+".p",pm,pe,"p")}<span class="go">{ARR}</span></div></a>' for c, img, k, mn, en, pm, pe in dests)
def HOW(cls="how"):
    return f'''<ol class="{cls}">
  <li>{t("hw.1","Хүсэлт илгээх","Send a request","b")}{t("hw.1p","Үнэгүй, захиалах үүрэггүй. Төлбөр шаардахгүй.","Free and without obligation. No payment needed.","span")}</li>
  <li>{t("hw.2","Хөтөлбөр, үнэ авах","Get your plan and price","b")}{t("hw.2p","Нэг ажлын өдөрт багтаан хариулна.","We reply within one working day.","span")}</li>
  <li>{t("hw.3","Урьдчилгаагаар баталгаажуулах","Confirm with a deposit","b")}{t("hw.3p","Зөвхөн хөтөлбөрөө зөвшөөрсний дараа.","Only once you are happy with the plan.","span")}</li>
</ol>'''

def HELPBAND():
    return f'''<section class="sec dark"><div class="wrap ask">
  <div>{t("hb.h","Аль аяллыг сонгохоо мэдэхгүй байна уу?","Not sure which journey suits you?","h2")}{t("hb.p","Огноо, хүний тоо, сонирхлоо бичээрэй. Аяллын зөвлөх тохирох маршрутыг санал болгоно.","Tell us your dates, group size and interests. A travel advisor will suggest the right route.","p",'class="lead" style="margin-top:16px;color:#d9cfbf"')}</div>
  <div class="acts" style="display:flex;flex-wrap:wrap;gap:12px"><a class="btn light" href="plan.html">{t("cta.plan","Аяллаа төлөвлөх","Plan your trip")}{ARR}</a><a class="btn ghost" href="https://wa.me/97699000000">WhatsApp</a></div>
</div></section>'''

SLIDE_IMG = lambda img, alt_key, alt_mn, alt_en: f'<img src="img/{img}.jpg" srcset="img/{img}-800.jpg 800w, img/{img}.jpg 1200w" sizes="100vw" alt="{a(alt_key,alt_mn,alt_en)}" data-t-alt="{alt_key}" width="1200" height="900" loading="lazy" decoding="async">'
home_body = f'''
<script type="application/ld+json">{{"@context":"https://schema.org","@type":"TravelAgency","name":"ECU Tour","legalName":"Elite Chanar Urlal LLC","description":"Small-group and private journeys in Mongolia: Gobi Desert, Orkhon Valley, Lake Khövsgöl, Altai and Naadam.","areaServed":"Mongolia","address":{{"@type":"PostalAddress","addressLocality":"Ulaanbaatar","addressCountry":"MN"}},"sameAs":["https://www.facebook.com/sodonlineshop88"],"url":"{CFG['base']}","logo":"{CFG['base']}logo.jpg","image":"{CFG['base']}img/hero.jpg"}}</script>
<section class="hero" id="hero" aria-roledescription="carousel" aria-label="ECU Tour">
  <div class="slide flip on" aria-roledescription="slide">
    <img src="img/hero-1600.jpg" srcset="img/hero-1200.jpg 1200w, img/hero-1600.jpg 1600w, img/hero.jpg 2200w" sizes="100vw" alt="{a('h.alt','Тал нутгаар гэр рүү морьтой явж буй хоёр хүн','Two riders crossing the steppe toward a ger')}" data-t-alt="h.alt" width="2200" height="1242" fetchpriority="high">
    <div class="wrap"><div class="hcap">
      {t("h.h1","Монголыг нүүдэлчдийн нүдээр","See Mongolia through nomadic eyes","h1")}
      {t("h.p","Малчин айлд хоноглож, морь унаж, говийн манхан, Хөвсгөлийн тайга, Алтайн бүргэдчид хүртэл тал нутгийн хэмнэлээр аялна. Жижиг групп эсвэл зөвхөн танд зориулсан хувийн аялал.","Sleep in a herding family's ger, ride across open steppe, and travel at the steppe's own pace from Gobi dunes to Khövsgöl's taiga and the eagle hunters of the Altai. In a small group, or privately on your own dates.","p")}
      <div class="ctas"><a class="btn light big" href="plan.html">{t("h.c2","Аяллаа төлөвлөх","Plan your trip")}{ARR}</a><a class="btn ghost big" href="tours.html">{t("h.c1","Аяллууд үзэх","Explore our tours")}</a></div>
      {t("h.trust2","6 аялал, US$890-аас · Нэг ажлын өдөрт хариулна · Захиалах үүрэггүй, үнэгүй зөвлөгөө","6 journeys from US$890 · Reply within one working day · Free advice, no obligation","p",'class="trust"')}
    </div></div>
  </div>
  <div class="slide" aria-roledescription="slide">
    {SLIDE_IMG("naadam","x.a.alt","Наадмын хурдан морины уралдаан","Child jockeys racing at Naadam")}
    <div class="wrap"><div class="hcap">
      {t("x.h2","Мартагдашгүй мөчүүд","Signature experiences","p",'class="h1"')}
      {t("x.lead","Монголын нүүдлийн амьдралын хамгийн гайхалтай мөчүүдийг бид аяллын хөтөлбөртөө шингээдэг.","The moments of nomadic life we build our journeys around.","p")}
      <div class="ctas"><a class="btn ghost big" href="tours.html">{t("i.more","Аяллуудтай танилцах","See the journeys")}{ARR}</a></div>
    </div></div>
  </div>
  <div class="slide" aria-roledescription="slide">
    {SLIDE_IMG("gobi","g.img1","Говийн манхан дээгүүр явж буй тэмээн жин","A camel caravan crossing the Gobi dunes")}
    <div class="wrap"><div class="hcap">
      {t("w.h2","Яагаад ECU Tour гэж","Why travel with ECU Tour","p",'class="h1"')}
      {t("w.lead","Монголд аялахад зам, цаг агаар, хэл хамгийн их бэрхшээл учруулдаг. Бид тэдгээрийг шийдэж, та зөвхөн аяллаа мэдрэхэд анхаарна.","In Mongolia the roads, the weather and the language are the hard part. We take care of those, so you can simply be there.","p")}
      <div class="ctas"><a class="btn ghost big" href="about.html">{t("w.more","Бидний тухай","About ECU Tour")}{ARR}</a></div>
    </div></div>
  </div>
  <div class="hnav"><div class="wrap"><div class="dots" id="h-dots"></div><button type="button" class="ar pv" id="h-prev" aria-label="{a('aria.prev','Өмнөх','Previous')}" data-t-aria-label="aria.prev">{ARR}</button><button type="button" class="ar" id="h-next" aria-label="{a('aria.next','Дараах','Next')}" data-t-aria-label="aria.next">{ARR}</button></div></div>
</section>

<section class="sec"><div class="wrap intro">
  <div class="collage rv"><div class="frame c1">{X("khuvsgul","p.alt","Хөвсгөл нуурын эрэг дэх модон завь","A wooden boat on the shore of Lake Khövsgöl",sizes="(max-width:860px) 100vw, 55vw")}</div><div class="frame c2">{X("winter","x.c.alt","Цастай Тэрэлжид гэр, нохой чарга","A ger and sled dogs in snowy Terelj",sizes="(max-width:860px) 46vw, 26vw")}</div></div>
  <div class="ibody rv">
    {t("i.h2b","Жуулчин биш, зочин болж аялаарай","Travel as a guest, not a tourist","h2",'class="stitle"')}
    {t("i.p1","ECU Tour бол Элит Чанар Урлал ХХК-ийн аяллын брэнд. Бид говь, Орхоны хөндий, Хөвсгөл нуур, Алтайн нуруу руу жижиг групп болон хувийн аяллыг зохион байгуулдаг.","ECU Tour is the travel brand of Elite Chanar Urlal LLC. We run small-group and private journeys to the Gobi, the Orkhon Valley, Lake Khövsgöl and the Altai.","p")}
    {t("i.p2","Аялал бүрийг таны хүссэн огноо, хурдад тааруулж, гэр баазад хоноглох, малчин айлд зочлох, морь унахаар төлөвлөнө.","Every journey is shaped around your dates and pace, with nights in ger camps, visits to herding families and time in the saddle.","p")}
    <a class="btn" href="tours.html">{t("i.more","Аяллуудтай танилцах","See the journeys")}{ARR}</a>
  </div>
</div></section>

<section class="sec" id="moments"><div class="wrap lr">
  <div class="lcol rv">{t("x.h2","Мартагдашгүй мөчүүд","Signature experiences","h2",'class="stitle"')}{t("x.lead","Монголын нүүдлийн амьдралын хамгийн гайхалтай мөчүүдийг бид аяллын хөтөлбөртөө шингээдэг.","The moments of nomadic life we build our journeys around.","p",'class="lead"')}</div>
  <div class="mgrid">
    <a class="mcard rv" href="tour-naadam.html"><div class="frame">{X("naadam","x.a.alt","Наадмын хурдан морины уралдаан","Child jockeys racing at Naadam",sizes="(max-width:700px) 100vw, 25vw")}</div>{t("x.a","Наадмын хурдан морь","The Naadam horse race","h3")}{t("x.a.p","Хүүхэд уяачид тал нутгийн дундуур уралдах зуны хамгийн том баяр.","Child jockeys race across open steppe at the summer's biggest festival.","p")}</a>
    <a class="mcard rv" href="tour-eagle.html"><div class="frame">{X("eagle","x.b.alt","Бүргэдтэй казах анчин Алтайд","A Kazakh eagle hunter in the Altai",sizes="(max-width:700px) 50vw, 25vw")}</div>{t("x.b","Алтайн бүргэдчид","Eagle hunters of the Altai","h3")}{t("x.b.p","Намрын эхээр Баян-Өлгийд болдог Бүргэдийн баяр.","The Golden Eagle Festival, early autumn in Bayan-Ölgii.","p")}</a>
    <a class="mcard rv" href="tour-winter.html"><div class="frame">{X("winter","x.c.alt","Цастай Тэрэлжид гэр, нохой чарга","A ger and sled dogs in snowy Terelj",sizes="(max-width:700px) 50vw, 25vw")}</div>{t("x.c","Өвлийн нүүдэл","A nomad's winter","h3")}{t("x.c.p","Нохой чарга, мөсөн гол, хасах хориод хэмд дулаахан гэр.","Dog sleds, frozen rivers and a warm ger at minus twenty.","p")}</a>
  </div>
</div></section>

<section class="sec"><div class="wrap lr">
  <div class="lcol rv">{t("d.h2","Очих газрууд","Where we travel","h2",'class="stitle"')}<div class="arrows"><button type="button" id="s-prev" aria-label="{a('aria.prev','Өмнөх','Previous')}" data-t-aria-label="aria.prev">{ARR}</button><button type="button" id="s-next" aria-label="{a('aria.next','Дараах','Next')}" data-t-aria-label="aria.next">{ARR}</button></div></div>
  <div class="cover" id="strip">{strip}</div>
</div></section>

<section class="sec"><div class="wrap lr">
  <div class="lcol rv">{t("f.h2","Онцлох аяллууд","Featured journeys","h2",'class="stitle"')}<a class="btn" href="tours.html">{t("f.all","Бүх аялал","All journeys")}{ARR}</a></div>
  <div class="feat" id="featured"></div>
</div></section>

<section class="sec"><div class="wrap lr">
  <div class="lcol rv">{t("w.h2","Яагаад ECU Tour гэж","Why travel with ECU Tour","h2",'class="stitle"')}{t("w.lead","Монголд аялахад зам, цаг агаар, хэл хамгийн их бэрхшээл учруулдаг. Бид тэдгээрийг шийдэж, та зөвхөн аяллаа мэдрэхэд анхаарна.","In Mongolia the roads, the weather and the language are the hard part. We take care of those, so you can simply be there.","p",'class="lead"')}<a class="btn" href="about.html">{t("w.more","Бидний тухай","About ECU Tour")}{ARR}</a></div>
  <ul class="why">
    <li class="rv"><i>{ICO["group"]}</i>{t("w.1","Жижиг групп","Small groups","b")}{t("w.1p","8 хүртэл аялагчтай тогтмол хуваарьт аялал","Fixed departures with no more than eight travellers","span")}</li>
    <li class="rv"><i>{ICO["compass"]}</i>{t("w.2","Хувийн аялал","Private journeys","b")}{t("w.2p","Таны сонгосон өдөр, хурд, хувийн хөтөч жолооч","Your dates, your pace, your own guide and driver","span")}</li>
    <li class="rv"><i>{ICO["ger"]}</i>{t("w.3","Гэр бааз, малчин айл","Ger camps and herding families","b")}{t("w.3p","Зөвхөн зочид буудал биш, нүүдэлчдийн гэрт хоноглоно","Not only hotels: nights in the homes of nomadic families","span")}</li>
    <li class="rv"><i>{ICO["chat"]}</i>{t("w.4","Англи хэлтэй хөтөч","English-speaking guides","b")}{t("w.4p","Бусад хэлээр хүсэлтээр","Other languages on request","span")}</li>
  </ul>
</div></section>

<section class="sec testi" aria-labelledby="ts-h"><div class="wrap">
  <div class="shead">{t("ts.h2","Аялагчдын сэтгэгдэл","What travellers say","h2",'id="ts-h" class="stitle rv"')}<a class="more" href="https://www.facebook.com/sodonlineshop88">{t("ts.fb","Facebook дахь сэтгэгдлүүд","Reviews on Facebook")}{ARR}</a></div>
  <div class="tgrid">
    <figure class="todo-card rv"><span class="todo">{t("todo","Мэдээлэл оруулна","To be added")}</span>{t("ts.ph","Бодит аялагчийн сэтгэгдэл, нэр, улс, аялсан аялал энд байрлана.","A real traveller's review, name, country and journey will appear here.","p")}</figure>
    <figure class="todo-card rv"><span class="todo">{t("todo","Мэдээлэл оруулна","To be added")}</span>{t("ts.ph","Бодит аялагчийн сэтгэгдэл, нэр, улс, аялсан аялал энд байрлана.","A real traveller's review, name, country and journey will appear here.","p")}</figure>
    <figure class="todo-card rv"><span class="todo">{t("todo","Мэдээлэл оруулна","To be added")}</span>{t("ts.ph","Бодит аялагчийн сэтгэгдэл, нэр, улс, аялсан аялал энд байрлана.","A real traveller's review, name, country and journey will appear here.","p")}</figure>
  </div>
</div></section>

<section class="sec"><div class="wrap cult">
  <div class="frame rv">{X("orkhon","c.alt","Голын хөндийд бэлчих адуу, гэрүүд","Horses grazing by a river below a ger camp",sizes="(max-width:860px) 100vw, 56vw")}</div>
  <div class="ctext rv">
    {t("c.h2","Нүүдэлчдийн зочломтгой ёс","Nomadic hospitality","h2",'class="stitle"')}
    {t("c.p","Монгол гэрийн хаалга урагшаа хардаг бөгөөд айлд орсон зочныг сүүтэй цайгаар угтдаг. Малчид улирал бүр бэлчээр сэлгэн нүүдэг тул аялал бүр тухайн айлын амьдралын хэмнэлтэй уялдана.","A Mongolian ger faces south, and a guest is welcomed with salty milk tea. Herding families move with the seasons, so every visit follows the rhythm of the household you stay with.","p")}
    <a class="btn" href="guide.html#culture">{t("c.more","Ёс заншлын тухай унших","Read about customs")}{ARR}</a>
  </div>
</div></section>

<section class="sec tight enq"><div class="wrap"><div class="ctab rv">
  <div class="frame">{X("eagle","x.b.alt","Бүргэдтэй казах анчин Алтайд","A Kazakh eagle hunter in the Altai",sizes="(max-width:900px) 100vw, 260px")}</div>
  <div class="ctx">{t("q.h2","Таны аялал нэг захидлаас эхэлнэ","Your journey begins with a single message","h2")}{t("q.p","Хэзээ, хэдүүлээ, юу үзэхийг хүсч байгаагаа бичээрэй. Аяллын зөвлөх өдөр өдрөөр хөтөлбөр, үнийн саналтай хариу илгээнэ.","Tell us when, with whom and what you would like to see. A travel advisor replies with a day-by-day plan and a price.","p")}</div>
  <div class="acts"><a class="btn big" href="plan.html">{t("q.c1","Аяллаа төлөвлөх","Plan your journey")}{ARR}</a><a class="btn ghost dk big wab" href="https://wa.me/97699000000">{WA_SVG}WhatsApp</a></div>
</div></div></section>
'''
page("home", "index.html", "ECU Tour — Монголын жижиг групп, хувийн аялал", "ECU Tour — Small-group and private journeys in Mongolia",
     "Говь, Орхоны хөндий, Хөвсгөл, Алтай руу жижиг групп болон хувийн аялал. ECU Tour, Элит Чанар Урлал ХХК.", home_body, home_css, over=True)

# =====================================================================
# TOURS
# =====================================================================
tours_css = '''
.tabs{display:flex;flex-wrap:wrap;gap:6px 28px;margin-top:40px;border-bottom:1px solid var(--line)}
@media(max-width:700px){.tabs{flex-wrap:nowrap;overflow-x:auto;gap:24px;margin-inline:calc(var(--gut)*-1);padding-inline:var(--gut);scrollbar-width:none}.tabs::-webkit-scrollbar{display:none}.tab{flex:none;white-space:nowrap;padding:12px 0;min-height:44px}}
.tab{position:relative;text-decoration:none;font:400 16px var(--sans);color:var(--mut);padding:14px 0;transition:color .3s}
.tab sup{font-size:11px;margin-left:4px;color:var(--bronzeT)}
.tab::after{content:"";position:absolute;left:0;right:0;bottom:-1px;height:2px;background:var(--door);transform:scaleX(0);transform-origin:left;transition:transform .45s var(--ease)}
.tab:hover{color:var(--ink)}
.tab[aria-current]{color:var(--ink)}.tab[aria-current]::after{transform:scaleX(1)}
.grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:clamp(48px,6vw,96px) clamp(24px,4vw,64px);padding:clamp(40px,6vw,80px) 0 clamp(72px,10vw,140px)}
.grid .tcard .frame{aspect-ratio:5/4}
@media(max-width:700px){.grid{grid-template-columns:1fr}}
'''
tours_body = f'''
<div class="wrap phead">
  <p class="crumb"><a href="index.html">{t("nav.home","Нүүр","Home")}</a> / {t("nav.tours","Аяллууд","Our tours")}</p>
  {t("t.h1","Аяллын цуглуулга","The journey collection","h1")}
  {t("t.lead","Бүс нутаг бүрийн хамгийн сайхан газруудыг хамарсан зургаан маршрут. Аль ч аяллыг таны хүссэн огноонд хувийн аялал болгон зохион байгуулна.","Six routes through the best of each region. Any of them can run as a private journey on the dates you choose.","p",'class="lead"')}
  <nav class="tabs" id="tabs" aria-label="{a('aria.cats','Ангилал','Categories')}" data-t-aria-label="aria.cats"></nav>
  <div class="grid" id="grid"><noscript><p>{t("t.nojs","Аяллуудыг харахын тулд JavaScript асаана уу.","Please enable JavaScript to browse the journeys.")}</p></noscript></div>
</div>
{HELPBAND()}
'''
page("tours", "tours.html", "Аяллууд — ECU Tour", "Our tours — ECU Tour", "ECU Tour-ын зургаан аялал: говь, Орхон, Хөвсгөл, Наадам, Бүргэдийн баяр, өвлийн аялал.", tours_body, tours_css)

# =====================================================================
# TOUR DETAIL (one file per tour)
# =====================================================================
tour_css = '''
.thero{position:relative;min-height:84svh;display:grid;align-items:end;color:#fff;overflow:hidden;background:#5d4a33}
.thero img{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;animation:settle 2.4s var(--ease) both}
@keyframes settle{from{transform:scale(1.07)}to{transform:none}}
.thero::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(20,16,12,.4) 0%,rgba(20,16,12,0) 30%,rgba(20,16,12,0) 50%,rgba(20,16,12,.7) 100%)}
.thero .wrap{position:relative;z-index:1;width:100%;padding-bottom:clamp(40px,7vh,80px)}
.thero .crumb{color:#e9e0d2}.thero .crumb a{color:#fff}
.thero .meta{display:flex;gap:18px;font:500 15px var(--sans);color:#efe5d6;margin:18px 0 14px;letter-spacing:.02em}
.thero h1{max-width:13ch}
.facts{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));border-bottom:1px solid var(--line)}
.facts div{padding:28px 24px 28px 0;border-right:1px solid var(--line);margin-right:24px}
.facts div:last-child{border-right:0}
.facts dt{font:500 13px var(--sans);color:var(--bronzeT)}
.facts dd{margin:6px 0 0;font:400 22px/1.25 var(--serif)}
@media(max-width:800px){.facts{grid-template-columns:1fr 1fr}.facts div:nth-child(2){border-right:0}.facts div{border-bottom:1px solid var(--line)}}
.ov{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.3fr);gap:clamp(32px,7vw,120px)}
.ov .lead{color:var(--ink)}
.route{list-style:none;margin:28px 0 0;padding:0;display:flex;flex-wrap:wrap;gap:8px 0;font:400 15px var(--sans);color:var(--mut)}
.route li::after{content:"—";margin:0 10px;color:var(--bronze)}
.route li:last-child::after{content:none}
@media(max-width:800px){.ov{grid-template-columns:1fr}}
.days{list-style:none;margin:40px 0 0;padding:0}
.days li{display:grid;grid-template-columns:minmax(0,10em) minmax(0,1fr);gap:8px 40px;padding:28px 0;border-top:1px solid var(--line)}
.days li:last-child{border-bottom:1px solid var(--line)}
.days .dn{font:500 22px var(--serif);color:var(--bronzeT);white-space:nowrap}
.days h3{font-size:clamp(22px,2vw,28px)}
.days p{color:var(--mut);margin-top:8px;max-width:58ch}
@media(max-width:640px){.days li{grid-template-columns:1fr}}
.inc{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:clamp(28px,5vw,64px)}
.ih{font-size:clamp(32px,3.6vw,50px);margin-bottom:clamp(28px,4vw,48px)}
.inc h3{font-size:24px;margin-bottom:16px;padding-bottom:14px;border-bottom:1px solid var(--char)}
.inc ul li:first-child{border-top:0}
.inc ul{margin:0;padding:0;list-style:none}
.inc li{padding:10px 0;border-top:1px solid var(--line);color:var(--mut)}
.inc dl{margin:0}.inc dt{font:500 13px var(--sans);color:var(--bronzeT);margin-top:14px}.inc dd{margin:4px 0 0}
@media(max-width:860px){.inc{grid-template-columns:1fr}}
.deps{list-style:none;margin:28px 0 0;padding:0}
.deps li{display:grid;grid-template-columns:minmax(0,1fr) auto auto;gap:12px 32px;align-items:center;padding:18px 0;border-top:1px solid var(--line)}
.deps li:last-child{border-bottom:1px solid var(--line)}
.deps .few{color:#a1441a;font-weight:500}
@media(max-width:640px){.deps li{grid-template-columns:1fr auto}.deps li .more{grid-column:1/-1}}
.ask{display:grid;grid-template-columns:minmax(0,1.3fr) auto;gap:32px;align-items:end}
@media(max-width:760px){.ask{grid-template-columns:1fr}}
.next{display:grid;grid-template-columns:1fr auto;align-items:center;gap:6px 24px;text-decoration:none;padding:48px 0}
.next .small{grid-column:1/-1}
.next .display{font-size:clamp(32px,4vw,56px)}
.next svg{width:40px;height:40px;color:var(--bronze);transition:transform .4s var(--ease)}
.next:hover svg{transform:translateX(8px)}
'''
tour_css += """
.tb{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,22rem);gap:clamp(32px,6vw,96px);align-items:start}
.book{position:sticky;top:104px;background:var(--ivory);border:1px solid var(--line);padding:28px;display:grid;gap:18px}
.book .price{font-size:34px}
.book .price small{display:block;margin-bottom:4px}
.book dl{margin:0;display:grid;gap:10px;font-size:15px}
.book dl div{display:grid;gap:2px;border-top:1px solid var(--line);padding-top:10px}
.book dt{color:var(--mut);font-size:13px}.book dd{margin:0;color:var(--ink)}
.book .btn{width:100%}
.book .wa-l{display:flex;align-items:center;justify-content:center;gap:10px;min-height:48px;border:1px solid var(--line);text-decoration:none;font:500 15px var(--sans)}
.book .wa-l svg{width:20px;height:20px}
.book .wa-l svg path{fill:#1fa855}
.book .small{text-align:center}
@media(max-width:980px){.tb{grid-template-columns:1fr}.book{position:static}}
.days{position:relative}
.days li{position:relative;padding-left:0}
@media(min-width:641px){.days li .dn{position:relative;padding-left:22px}.days li .dn::before{content:"";position:absolute;left:0;top:.55em;width:9px;height:9px;border-radius:50%;border:1.5px solid var(--bronze);background:var(--paper)}.days li:first-child .dn::before,.days li:last-child .dn::before{background:var(--door);border-color:var(--door)}}
.days .place{display:block;font:500 13px var(--sans);color:var(--bronzeT);margin-top:2px}
.facts{grid-template-columns:repeat(6,minmax(0,1fr))}
.facts dd .todo{margin-top:4px}
@media(max-width:1100px){.facts{grid-template-columns:repeat(3,minmax(0,1fr))}.facts div:nth-child(3n){border-right:0}.facts div{border-bottom:1px solid var(--line)}}
@media(max-width:600px){.facts dd{font-size:18px}.facts div{padding:18px 14px 18px 0;margin-right:14px}.facts{grid-template-columns:1fr 1fr}.facts div:nth-child(3n){border-right:1px solid var(--line)}.facts div:nth-child(2n){border-right:0}}
.mprice{display:flex;flex-direction:column;justify-content:center;font:400 18px/1.1 var(--serif);white-space:nowrap;padding-right:4px}
.mprice small{font:400 11px var(--sans);color:var(--mut)}
"""
for x in TOURS:
    tid = x["id"]
    ld = {"@context":"https://schema.org","@type":"TouristTrip","name":x["en"]["name"],"description":x["en"]["sum"],
          "touristType":["Adventure travel","Cultural tourism"],
          "itinerary":{"@type":"ItemList","itemListElement":[{"@type":"ListItem","position":i+1,"item":{"@type":"Place","name":p}} for i,p in enumerate(x["en"]["route"])]},
          "image":CFG["base"]+f"img/{x['img']}.jpg","url":CFG["base"]+f"tour-{tid}.html",
          "provider":{"@type":"TravelAgency","name":"ECU Tour","legalName":"Elite Chanar Urlal LLC","url":CFG["base"],"sameAs":[CFG["facebook"]]}}
    if CFG["live"]:  # only publish prices once they are confirmed
        ld["offers"]={"@type":"Offer","price":str(x["price"]),"priceCurrency":"USD","description":"Starting price per person"}
    body = f'''
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
<section class="thero">
  <img src="img/{x["img"]}.jpg" srcset="img/{x["img"]}-800.jpg 800w, img/{x["img"]}.jpg 1200w" sizes="100vw" alt="{html.escape(x["mn"]["name"])}" data-tn-alt="{tid}" width="1200" height="900" fetchpriority="high">
  <div class="wrap">
    <p class="crumb"><a href="index.html">{t("nav.home","Нүүр","Home")}</a> / <a href="tours.html">{t("nav.tours","Аяллууд","Our tours")}</a></p>
    <div class="meta" id="t-meta"></div>
    <h1 id="t-name">{html.escape(x["mn"]["name"])}</h1>
  </div>
</section>
<div class="wrap"><dl class="facts" id="t-facts"></dl></div>
<section class="sec"><div class="wrap ov">
  {t("td.ov","Аяллын тойм","Overview","h2")}
  <div><p class="lead" id="t-sum">{html.escape(x["mn"]["sum"])}</p><ol class="route" id="t-route" aria-label="{a('aria.route','Маршрут','Route')}" data-t-aria-label="aria.route"></ol></div>
</div></section>
<section class="sec paper"><div class="wrap tb">
  <div>{t("td.it","Өдөр өдрөөр","Day by day","h2")}<ol class="days" id="t-days"></ol></div>
  <aside class="book" aria-label="{a('aria.book','Захиалга','Booking')}" data-t-aria-label="aria.book">
    <div class="price" id="b-price"></div>
    <dl id="b-facts"></dl>
    <a class="btn" id="t-ask" href="plan.html#{tid}">{t("td.askb","Энэ аяллыг захиалах","Request this journey")}{ARR}</a>
    <a class="wa-l" href="https://wa.me/97699000000">{WA_SVG}{t("td.wa","WhatsApp-аар асуух","Ask on WhatsApp")}</a>
    {HOW("how sm")}
  </aside>
</div></section>
<section class="sec"><div class="wrap">{t("td.whatin","Аялалд юу багтах вэ","What the journey includes","h2",'class="ih"')}</div><div class="wrap inc">
  <div>{t("td.inc","Үнэд багтсан","Included","h3")}<ul>
    <li>{t("in.1","Англи хэлтэй хөтөч, жолооч","English-speaking guide and driver")}</li><li>{t("in.2","4x4 унаа","4x4 transport")}</li><li>{t("in.3","Гэр бааз, зочид буудлын хоног","Ger camp and hotel nights")}</li><li>{t("in.4","Хотоос гадуурх бүх хоол","All meals outside the capital")}</li><li>{t("in.5","Байгалийн цогцолборын хураамж","National park fees")}</li></ul></div>
  <div>{t("td.exc","Үнэд багтаагүй","Not included","h3")}<ul>
    <li>{t("ex.1","Олон улсын нислэг","International flights")}</li><li>{t("ex.2","Аяллын даатгал","Travel insurance")}</li><li>{t("ex.3","Ундаа, цайны мөнгө","Drinks and tips")}</li></ul></div>
  <div>{t("td.prac","Практик мэдээлэл","Good to know","h3")}<dl>
    <dt>{t("td.stay","Байр","Accommodation")}</dt><dd id="t-stay"></dd>
    <dt>{t("td.trans","Тээвэр","Transport")}</dt><dd id="t-trans"></dd>
    <dt>{t("td.grp","Группийн хэмжээ","Group size")}</dt><dd id="t-group"></dd>
    <dt>{t("td.diff","Хүндрэлийн түвшин","Difficulty")}</dt><dd><span class="todo">{t("todo","Мэдээлэл оруулна","To be added")}</span></dd>
    <dt>{t("td.pay","Төлбөр","Payment")}</dt><dd><a href="about.html#payment">{t("td.payl","Төлбөр ба цуцлалтын нөхцөл","Payment and cancellation terms")}</a></dd>
    <dt>{t("td.guide","Бэлтгэл","Preparation")}</dt><dd><a href="guide.html">{t("td.guidel","Аяллын гарын авлага унших","Read the travel guide")}</a></dd></dl></div>
</div></section>
<section class="sec paper"><div class="wrap">
  {t("td.dep","2027 оны хуваарь","2027 departures","h2")}
  <ul class="deps" id="t-deps"></ul>
</div></section>
<section class="sec dark"><div class="wrap ask">
  <div>{t("td.ask","Энэ аяллын талаар асуух","Ask about this journey","h2")}{t("td.askp","Огноо, хүний тоогоо бичээрэй. Бид хөтөлбөр, үнийн нарийвчилсан саналтай хариу өгнө.","Tell us your dates and group size, and we will reply with a detailed plan and price.","p",'class="lead" style="margin-top:18px"')}</div>
  <a class="btn light" id="t-ask2" href="plan.html#{tid}">{t("td.askb","Энэ аяллыг захиалах","Request this journey")}{ARR}</a>
</div></section>
<div class="wrap" id="t-next"></div>
'''
    page("tour", f"tour-{tid}.html", f'{x["mn"]["name"]} — {x["days"]} өдөр | ECU Tour', f'{x["en"]["name"]} — {x["days"]} days | ECU Tour', f'{x["mn"]["name"]}: {x["days"]} өдөр, нэг хүнд US${x["price"]:,}-аас. {x["mn"]["sum"]}', body, tour_css, over=True, extra_attrs=f' data-tour="{tid}"', og_img=f"{x['img']}.jpg")

# =====================================================================
# ABOUT
# =====================================================================
about_css = """
.ab{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.4fr);gap:clamp(32px,7vw,120px);padding:clamp(56px,8vw,112px) 0;border-top:1px solid var(--line);scroll-margin-top:90px}
.ab:first-of-type{border-top:0}
.ab p{color:var(--mut);max-width:60ch}
.ab .body{display:grid;gap:18px;align-content:start}
.gg{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:20px}
.gg .todo-card{min-height:220px}
.gg .ph{aspect-ratio:1;background:var(--sand);display:grid;place-items:center;color:var(--bronzeT);font-size:13px}
.xl{list-style:none;margin:0;padding:0}
.xl li{padding:16px 0;border-top:1px solid var(--line)}
.xl a{font:400 22px var(--serif);text-decoration:none}.xl a:hover{text-decoration:underline}
.xl span{display:block;color:var(--mut);font-size:15px}
.terms{list-style:none;margin:0;padding:0}
.terms li{display:grid;grid-template-columns:minmax(0,12rem) minmax(0,1fr);gap:6px 24px;padding:18px 0;border-top:1px solid var(--line)}
.terms b{font-weight:500}
@media(max-width:860px){.ab{grid-template-columns:1fr}.gg{grid-template-columns:1fr;gap:12px}.gg .todo-card{min-height:0;grid-template-columns:88px minmax(0,1fr);align-items:center;gap:6px 16px;padding:14px}.gg .ph{grid-row:1/3;aspect-ratio:1}.terms li{grid-template-columns:1fr}}
"""
about_body = f'''
<div class="wrap phead">
  <p class="crumb"><a href="index.html">{t("nav.home","Нүүр","Home")}</a> / {t("nav.about","Бидний тухай","About us")}</p>
  {t("ab.h1","ECU Tour-ын тухай","About ECU Tour","h1")}
  {t("ab.lead","ECU Tour бол Элит Чанар Урлал ХХК-ийн аяллын брэнд. Бид гадаадын аялагчдад Монголын тал нутаг, говь, нуур, Алтайг жижиг групп болон хувийн аяллаар таниулдаг.","ECU Tour is the travel brand of Elite Chanar Urlal LLC. We introduce international travellers to Mongolia's steppe, desert, lakes and Altai through small-group and private journeys.","p",'class="lead"')}
</div>
<div class="wrap">
  <section class="ab"><h2>{t("ab.what","Бид юу хийдэг вэ","What we do")}</h2><div class="body">
    {t("ab.what.p","Аялал бүрийг таны огноо, хурд, сонирхолд тааруулж төлөвлөнө: гэр бааз, малчин айл, морин аялал, баяр наадам. Маршрут, унаа, хоол, байр, хөтөч жолоочийг бид бүрэн хариуцна.","We plan every journey around your dates, pace and interests: ger camps, herding families, riding and festivals. Route, transport, meals, stays, guide and driver are all handled by us.","p")}
    <p><span class="todo">{t("todo","Мэдээлэл оруулна","To be added")}</span></p>
    {t("ab.what.todo","Компанийн түүх, байгуулагдсан он, аялал жуулчлалын тусгай зөвшөөрлийн дугаар, холбооны гишүүнчлэл.","Company history, year founded, tourism licence number and association memberships.","p",'class="small"')}
  </div></section>
  <section class="ab" id="guides"><h2>{t("ab.g","Хөтөч нар","Our guides")}</h2><div class="body">
    {t("ab.g.p","Аяллын туршид тантай хамт байх хөтөч, жолооч бол таны аяллын хамгийн чухал хүмүүс.","The guide and driver beside you for the whole journey are the people who shape it most.","p")}
    <div class="gg">
      <figure class="todo-card"><div class="ph">{t("ab.photo","Зураг","Photo")}</div><span class="todo">{t("todo","Мэдээлэл оруулна","To be added")}</span>{t("ab.gph","Нэр, туршлагын жил, ярьдаг хэл, мэргэшсэн аялал","Name, years of experience, languages, speciality","p",'class="small"')}</figure>
      <figure class="todo-card"><div class="ph">{t("ab.photo","Зураг","Photo")}</div><span class="todo">{t("todo","Мэдээлэл оруулна","To be added")}</span>{t("ab.gph","Нэр, туршлагын жил, ярьдаг хэл, мэргэшсэн аялал","Name, years of experience, languages, speciality","p",'class="small"')}</figure>
      <figure class="todo-card"><div class="ph">{t("ab.photo","Зураг","Photo")}</div><span class="todo">{t("todo","Мэдээлэл оруулна","To be added")}</span>{t("ab.gph","Нэр, туршлагын жил, ярьдаг хэл, мэргэшсэн аялал","Name, years of experience, languages, speciality","p",'class="small"')}</figure>
    </div>
  </div></section>
  <section class="ab" id="experiences"><h2>{t("ab.x","Соёлын туршлага","Cultural experiences")}</h2><div class="body">
    <ul class="xl">
      <li><a href="tour-central.html">{t("ab.x1","Малчин айлд хоноглох","A night with a herding family")}</a>{t("ab.x1p","Орхоны хөндийн аялалд","On the Orkhon Valley journey","span")}</li>
      <li><a href="tour-naadam.html">{t("ab.x2","Наадам","Naadam festival")}</a>{t("ab.x2p","Бөх, сур харваа, хурдан морь","Wrestling, archery and horse racing","span")}</li>
      <li><a href="tour-eagle.html">{t("ab.x3","Казах бүргэдчид","Kazakh eagle hunters")}</a>{t("ab.x3p","Баян-Өлгийн Бүргэдийн баяр","The Golden Eagle Festival in Bayan-Ölgii","span")}</li>
      <li><a href="tour-khuvsgul.html">{t("ab.x4","Цаатан айл","Reindeer herders")}</a>{t("ab.x4p","Хөвсгөлийн тайгад","In the Khövsgöl taiga","span")}</li>
    </ul>
  </div></section>
  <section class="ab" id="reviews"><h2>{t("ts.h2","Аялагчдын сэтгэгдэл","What travellers say")}</h2><div class="body">
    <p><span class="todo">{t("todo","Мэдээлэл оруулна","To be added")}</span></p>
    {t("ab.r.p","Бодит аялагчдын сэтгэгдлийг зөвшөөрөлтэйгөөр нь энд нийтэлнэ. Одоогоор Facebook хуудаснаас үзэх боломжтой.","Real travellers' reviews will be published here with their permission. For now, see our Facebook page.","p")}
    <a class="more" href="https://www.facebook.com/sodonlineshop88">{t("ts.fb","Facebook дахь сэтгэгдлүүд","Reviews on Facebook")}{ARR}</a>
  </div></section>
  <section class="ab" id="payment"><h2>{t("ab.p","Төлбөр ба цуцлалт","Payment and cancellation")}</h2><div class="body">
    <ul class="terms">
      <li>{t("ab.p1","Урьдчилгаа","Deposit","b")}{t("ab.p1p","Урьдчилгаа төлснөөр суудал баталгаажна. Хувь хэмжээ:","A deposit confirms your place. Amount:","span")} <span class="todo">{t("todo","Мэдээлэл оруулна","To be added")}</span></li>
      <li>{t("ab.p2","Үлдэгдэл","Balance","b")}{t("ab.p2p","Аялал эхлэхээс өмнө төлнө. Хугацаа:","Due before the journey starts. Deadline:","span")} <span class="todo">{t("todo","Мэдээлэл оруулна","To be added")}</span></li>
      <li>{t("ab.p3","Төлбөрийн хэлбэр","Payment methods","b")}{t("ab.p3p","Банкны шилжүүлэг. Картаар төлөх боломжийн талаар холбогдоно уу.","Bank transfer. Ask us about card payment.","span")}</li>
      <li>{t("ab.p4","Цуцлалт","Cancellation","b")}<span class="todo">{t("todo","Мэдээлэл оруулна","To be added")}</span></li>
    </ul>
  </div></section>
</div>
<section class="sec dark"><div class="wrap ask">
  <div>{t("q.h2","Таны аялал нэг захидлаас эхэлнэ","Your journey begins with a single message","h2")}</div>
  <a class="btn light" href="plan.html">{t("cta.plan","Аяллаа төлөвлөх","Plan your trip")}{ARR}</a>
</div></section>
'''
page("about", "about.html", "Бидний тухай — ECU Tour", "About us — ECU Tour", "ECU Tour, Элит Чанар Урлал ХХК: бидний хийдэг ажил, хөтөч нар, соёлын туршлага, төлбөр ба цуцлалтын нөхцөл.", about_body, about_css)

# =====================================================================
# DEPARTURES
# =====================================================================
dep_css = '''
.month{display:grid;grid-template-columns:minmax(0,14rem) minmax(0,1fr);gap:24px 48px;padding:48px 0;border-top:1px solid var(--line)}
.month h2{font-size:clamp(32px,3.4vw,48px);display:grid;gap:4px;align-content:start}
.month h2 span{font:400 14px var(--sans);color:var(--bronzeT)}
.month ol{list-style:none;margin:0;padding:0}
.month li{display:grid;grid-template-columns:5.5rem minmax(0,1fr) auto auto auto;gap:12px 32px;align-items:center;padding:20px 0;border-bottom:1px solid var(--line)}
.month li:first-child{padding-top:0}
.day b{display:block;font:500 44px/1 var(--serif);font-variant-numeric:lining-nums}
.day span{font-size:13px;color:var(--mut)}
.nm a{font:400 22px/1.25 var(--serif);text-decoration:none}.nm a:hover{text-decoration:underline}
.nm .small{display:block;margin-top:4px}
.pr{font:400 20px var(--serif);text-align:right;white-space:nowrap}.pr .small{display:block;font-family:var(--sans)}
.st{font-size:14px;color:var(--mut);white-space:nowrap;min-width:10em}.st.few{color:#a1441a;font-weight:500}
.btn.sm{min-height:42px;padding:0 18px;font-size:14px}
@media(max-width:980px){.month{grid-template-columns:1fr}.month li{grid-template-columns:4.5rem minmax(0,1fr) auto}.month .st{grid-column:2}.month .btn{grid-column:3;grid-row:2}.pr{grid-column:3;grid-row:1}}
@media(max-width:520px){.month li{grid-template-columns:3.4rem minmax(0,1fr) auto;gap:6px 14px}.month .day{grid-row:1/4;align-self:start}.nm{grid-column:2/-1}.pr{grid-column:2;grid-row:2;text-align:left}.month .st{grid-column:2;grid-row:3;min-width:0}.month .btn{grid-column:3;grid-row:2/4;align-self:center;min-height:44px}}
.note{padding-bottom:clamp(72px,10vw,140px)}
'''
dep_body = f'''
<div class="wrap phead">
  <p class="crumb"><a href="index.html">{t("nav.home","Нүүр","Home")}</a> / {t("nav.departures","Хуваарь","Departures")}</p>
  {t("dp.h1","2027 оны тогтмол хуваарь","Fixed departures, 2027","h1")}
  {t("dp.lead","Тогтсон өдөр жижиг группт нэгдээрэй. Үнэ нэг хүнд, гэр эсвэл хоёр ортой өрөөнд хамт байрлах нөхцөлөөр. Өөр өдөр хүсвэл хувийн аялал болгон зохион байгуулна.","Join a small group on a set date. Prices are per person, sharing a ger or twin room. Prefer other dates? We will run it privately.","p",'class="lead"')}
</div>
<div class="wrap" id="deps"></div>
{demo('<div class="wrap note" style="padding-bottom:clamp(56px,8vw,96px)">' + t("dp.note","Суудлын тоо нь жишээ мэдээлэл бөгөөд захиалга баталгаажсаны дараа шинэчлэгдэнэ.","Seat numbers are sample figures and will be updated once bookings are live.","p",'class="small"') + '</div>')}
{HELPBAND()}
'''
page("departures", "departures.html", "Хуваарь — ECU Tour", "Departures — ECU Tour", "ECU Tour-ын 2027 оны тогтмол хуваарьт аяллууд: огноо, үнэ, сул суудал.", dep_body, dep_css)

# =====================================================================
# PLAN
# =====================================================================
plan_css = '''
.pl{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.3fr);gap:clamp(40px,8vw,140px);align-items:start;padding-bottom:clamp(72px,10vw,140px)}
.pl aside{position:sticky;top:120px;display:grid;gap:28px}

.pl aside .frame{aspect-ratio:4/3}
form.req{display:grid;gap:30px}
.row2{display:grid;grid-template-columns:1fr 1fr;gap:30px;align-items:start}
fieldset{border:0;margin:0;padding:0;display:grid;gap:14px}
.req .note{font-size:14px;color:var(--mut)}
.send[hidden]{display:none}
.fgroup{font:500 13px var(--sans);letter-spacing:.08em;text-transform:uppercase;color:var(--bronzeT);margin:8px 0 -10px;padding-top:8px;border-top:1px solid var(--line)}
.pl aside .fgroup{border:0;margin:0 0 6px;padding:0}
.trust{list-style:none;margin:28px 0 28px;padding:0;display:grid;gap:12px;font-size:15px;color:var(--mut)}
.trust li{padding-left:26px;position:relative}
.trust li::before{content:"";position:absolute;left:2px;top:.45em;width:12px;height:7px;border-left:2px solid var(--bronze);border-bottom:2px solid var(--bronze);transform:rotate(-45deg)}
.btn.ghost.dk{background:transparent;color:var(--ink);border-color:var(--char);justify-self:start}
@media(max-width:900px){.pl aside .frame{display:none}}
.status{padding:16px 18px;border-left:0;border:1px solid var(--line);background:var(--paper);font-size:15px}
.status[hidden]{display:none}
.status.ok{border-color:#2f6b3a;color:#1f4d29}
.status.bad{border-color:#a3271b;color:#7d1d14}
@media(max-width:700px){.field[style]{max-width:none!important}}
.send{background:var(--paper);border-top:2px solid var(--char);padding:clamp(24px,4vw,40px);display:grid;gap:18px}
.send:focus{outline:none}
.send pre{margin:0;white-space:pre-wrap;font:400 15px/1.6 var(--sans);color:var(--mut);background:var(--ivory);padding:16px}
.send .acts{display:flex;flex-wrap:wrap;gap:12px}
.send button.linkish{background:none;border:0;padding:0;font:500 15px var(--sans);text-decoration:underline;text-underline-offset:5px;cursor:pointer;color:var(--ink);justify-self:start}
@media(max-width:900px){.pl{grid-template-columns:1fr}.pl aside{position:static;order:2}.row2{grid-template-columns:1fr}}
'''
ints = [("int.gobi","Говь","The Gobi"),("int.horse","Морин аялал","Horse riding"),("int.family","Малчин айлд хоноглох","Staying with a nomad family"),("int.lake","Нуур, явган аялал","Lakes and hiking"),("int.fest","Баяр наадам","Festivals"),("int.photo","Гэрэл зураг","Photography"),("int.culture","Соёл, түүх","Culture and history")]
chips = "".join(f'<label><input type="checkbox" name="int"><span data-t="{k}">{html.escape(mn)}</span></label>' for k,mn,en in ints if not DICT.__setitem__(k,[mn,en]))
months = [("m.6","2027 оны 6-р сар","June 2027"),("m.7","2027 оны 7-р сар (Наадам)","July 2027 (Naadam)"),("m.8","2027 оны 8-р сар","August 2027"),("m.9","2027 оны 9-р сар","September 2027"),("m.10","2027 оны 10-р сар (Бүргэдийн баяр)","October 2027 (Eagle Festival)"),("m.w","Өвөл (12–3-р сар)","Winter (Dec–Mar)"),("m.x","Хараахан шийдээгүй","Not sure yet")]
mopts = "".join(f'<option data-t="{k}">{html.escape(mn)}</option>' for k,mn,en in months if not DICT.__setitem__(k,[mn,en]))
plan_body = f'''
<div class="wrap phead">
  <p class="crumb"><a href="index.html">{t("nav.home","Нүүр","Home")}</a> / {t("nav.plan","Аялал төлөвлөх","Plan your trip")}</p>
  {t("p.h1","Аяллаа хамтдаа төлөвлөе","Let us plan your journey together","h1")}
  {t("p.lead","Энэ бол захиалга биш, зөвлөгөө авах хүсэлт. Хэдэн мөр бичээрэй, аяллын зөвлөх таны хүсэлд тохирсон хөтөлбөр, үнийн саналыг нэг ажлын өдөрт багтаан илгээнэ.","This is not a booking, it is the start of a conversation. A few lines are enough: a travel advisor will send a plan and price shaped around you within one working day.","p",'class="lead"')}
</div>
<div class="wrap pl">
  <aside>
    {t("p.howh","Захиалга хэрхэн явагддаг вэ","How booking works","p",'class="fgroup"')}
    {HOW()}
    <ul class="trust">
      <li>{t("tr.1","Монголд бүртгэлтэй орон нутгийн компани: Элит Чанар Урлал ХХК, Улаанбаатар","A locally registered company: Elite Chanar Urlal LLC, Ulaanbaatar")}</li>
      <li>{t("tr.2","Энэ сайт картын мэдээлэл хэзээ ч асуухгүй","This site never asks for card details")}</li>
      <li>{t("tr.3","Англи хэлтэй хөтөч, хувийн эсвэл 8 хүртэл хүний групп","English-speaking guides, private or up to 8 travellers")}</li>
    </ul>
    <a class="more" href="https://wa.me/97699000000">{t("p.wadirect","Шууд WhatsApp-аар бичих","Prefer to chat? Write on WhatsApp")}{ARR}</a>
    <div class="frame">{X("khuvsgul","p.alt","Хөвсгөл нуурын эрэг дэх модон завь","A wooden boat on the shore of Lake Khövsgöl")}</div>
  </aside>
  <form class="req" id="req" novalidate data-endpoint="{CFG['form_endpoint']}">
    <div class="hp" aria-hidden="true"><label for="p-web">Website</label><input id="p-web" name="_gotcha" tabindex="-1" autocomplete="off"></div>
    <p class="fgroup">{t("p.trip","Таны аялал","Your trip")}</p>
    <!-- CRM: set data-endpoint to an HTTPS URL that accepts a JSON POST
         {{name,email,phone,tour,departure,start_date,month,travellers,interests[],message,lang,source}}.
         The success message is shown only when that endpoint answers 2xx. -->
    <div class="row2">
      <div class="field"><label for="p-tour">{t("p.tour","Сонирхож буй аялал","Journey of interest")}</label><select id="p-tour" name="tour"></select></div>
      <div class="field"><label for="p-dep">{t("p.dep2","Тогтмол хуваарь (заавал биш)","Fixed departure (optional)")}</label><select id="p-dep" name="departure"></select></div>
    </div>
    <div class="row2">
      <div class="field"><label for="p-date">{t("p.date","Эхлэх огноо","Start date")}</label><input id="p-date" name="start_date" type="date" aria-describedby="p-date-h p-date-e"><span class="hint" id="p-date-h">{t("p.dateh","Мэдэхгүй бол ойролцоо сараа сонгоно уу","Not sure yet? Pick an approximate month")}</span><span class="err" id="p-date-e"></span></div>
      <div class="field"><label for="p-month">{t("p.month","Ойролцоо сар","Approximate month")}</label><select id="p-month" name="month">{mopts}</select></div>
    </div>
    <div class="field" style="max-width:50%"><label for="p-pp">{t("p.pp","Аялагчийн тоо","Travellers")}</label><select id="p-pp" name="travellers"><option>1</option><option selected>2</option><option>3–4</option><option>5–8</option><option>9+</option></select></div>
    <fieldset class="field"><legend>{t("p.int","Юу сонирхож байна вэ","What draws you")}</legend><div class="chips">{chips}</div></fieldset>
    <div class="field"><label for="p-msg">{t("p.msg","Нэмэлт хүсэлт","Anything else")}</label><textarea id="p-msg" name="message" placeholder="{a('p.ph','Аяллын хэлбэр, төсөв, хоолны онцгой хэрэгцээ...','Travel style, budget, dietary needs...')}" data-t-placeholder="p.ph"></textarea></div>
    <p class="fgroup">{t("p.you","Таны холбоо барих мэдээлэл","Your contact details")}</p>
    <div class="row2">
      <div class="field"><label for="p-name">{t("p.name","Овог нэр","Full name")}</label><input id="p-name" name="name" autocomplete="name" required aria-describedby="p-name-e"><span class="err" id="p-name-e"></span></div>
      <div class="field"><label for="p-mail">{t("p.mail","Имэйл","Email")}</label><input id="p-mail" name="email" type="email" autocomplete="email" required aria-describedby="p-mail-e"><span class="err" id="p-mail-e"></span></div>
    </div>
    <div class="field"><label for="p-phone">{t("p.phone3","Утас / WhatsApp (заавал биш)","Phone or WhatsApp (optional)")}</label><input id="p-phone" name="phone" type="tel" autocomplete="tel" inputmode="tel" placeholder="+44 7700 900123" aria-describedby="p-phone-h p-phone-e"><span class="hint" id="p-phone-h">{t("p.phoneh","Улсын кодтой нь бичнэ үү","Include your country code")}</span><span class="err" id="p-phone-e"></span></div>
    <button class="btn big" type="submit" style="justify-self:start" id="p-go">{t("p.go2","Хүсэлтээ шалгах","Review my request")}{ARR}</button>
    <p class="note" id="p-note">{t("p.privacy","Сайт таны мэдээллийг хадгалахгүй. Дараагийн алхамд та өөрийн имэйл эсвэл WhatsApp-аар илгээнэ.","This site does not store your details. In the next step you send them yourself by email or WhatsApp.")}</p>
    <div class="status" id="p-status" role="status" aria-live="polite" hidden></div>
    <div class="send" id="send" tabindex="-1" hidden>
      {t("p.ready","Сүүлийн алхам: хүсэлтээ илгээх","Last step: send your request","h2",'style="font-size:clamp(26px,2.6vw,34px)"')}
      {t("p.readyp","Хүсэлт хараахан илгээгдээгүй. Доорх товчоор өөрийн имэйл эсвэл WhatsApp-аа нээгээд илгээх товч дарна уу.","Your request has not been sent yet. Open your email or WhatsApp with a button below and press send there.","p",'class="small"')}
      <pre id="s-sum"></pre>
      <div class="acts"><a class="btn" id="s-mail" href="#">{t("p.bymail","Имэйлээр илгээх","Send by email")}</a><a class="btn ghost" id="s-wa" href="#">{t("p.bywa","WhatsApp-аар илгээх","Send via WhatsApp")}</a></div>
      <p class="small">{t("p.direct","Имэйл програм нээгдэхгүй бол хүсэлтээ хуулаад шууд бичээрэй:","If your email app does not open, copy your request and write to us directly:")} <a href="mailto:info@ecutour.mn">info@ecutour.mn</a></p>
      <button type="button" class="btn ghost dk" id="s-copy">{t("p.copy","Хүсэлтийг хуулах","Copy my request")}</button>
      <button type="button" class="linkish" id="s-edit">{t("p.edit","Засах","Edit")}</button>
    </div>
  </form>
</div>
'''
page("plan", "plan.html", "Аялал төлөвлөх — ECU Tour", "Plan your trip — ECU Tour", "ECU Tour-ын аяллын зөвлөхөөс өөрт тохирсон хөтөлбөр, үнийн санал авах.", plan_body, plan_css)

# =====================================================================
# GUIDE
# =====================================================================
guide_css = '''
.gd{display:grid;grid-template-columns:minmax(0,15rem) minmax(0,1fr);gap:clamp(32px,7vw,120px);padding-bottom:clamp(72px,10vw,140px)}
.toc{position:sticky;top:120px;align-self:start;display:grid;gap:2px}
.toc a{text-decoration:none;color:var(--mut);padding:7px 0 7px 16px;border-left:1px solid var(--line);font-size:15px;transition:color .3s,border-color .3s}
.toc a:hover{color:var(--ink)}
.toc a[aria-current]{color:var(--ink);border-left:2px solid var(--door);padding-left:15px}
.gsec{padding:0 0 clamp(56px,7vw,96px);scroll-margin-top:110px}
.gsec h2{font-size:clamp(32px,3.6vw,50px);margin-bottom:24px}
.gsec p{max-width:62ch;color:var(--mut);margin-top:14px}
.gsec .lead{color:var(--ink);font-size:inherit;max-width:62ch}
.seasons{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:0;margin-top:32px;border-top:1px solid var(--line)}
.seasons div{padding:22px 20px 22px 0;border-right:1px solid var(--line);margin-right:20px}
.seasons div:last-child{border-right:0}
.seasons b{display:block;font:400 22px var(--serif)}
.seasons span{display:block;font-size:13px;color:var(--bronzeT);margin:4px 0 10px}
.seasons p{font-size:15px;margin:0}
@media(max-width:900px){.seasons{grid-template-columns:1fr 1fr}.seasons div:nth-child(2){border-right:0}}
.wide{margin:40px 0 8px}.wide.frame{aspect-ratio:21/9}
.list{list-style:none;margin:24px 0 0;padding:0;columns:2;column-gap:48px}
.list li{break-inside:avoid;padding:12px 0;border-top:1px solid var(--line);color:var(--mut)}
.list b{color:var(--ink);font-weight:500}
@media(max-width:700px){.list{columns:1}}
.qa{display:grid;grid-template-columns:1fr 1fr;gap:8px 48px;margin-top:24px}
.qa div{padding:20px 0;border-top:1px solid var(--line)}
.qa h3{font-size:22px}
.qa p{font-size:16px;margin-top:8px}
@media(max-width:860px){.gd{grid-template-columns:1fr}.toc{position:sticky;top:64px;z-index:5;background:var(--ivory);margin-inline:calc(var(--gut)*-1);padding-inline:var(--gut);scrollbar-width:none;grid-auto-flow:column;grid-auto-columns:max-content;overflow-x:auto;gap:0;padding-bottom:8px}.toc a{border-left:0;border-bottom:1px solid var(--line);padding:10px 14px}.toc a[aria-current]{border-left:0;border-bottom:2px solid var(--door);padding-left:14px}.qa{grid-template-columns:1fr}}
'''
toc = [("visa","g.visa","Виз","Visas"),("when","g.when","Хэзээ очих вэ","Best time to visit"),("weather","g.wx","Цаг агаар, улирал","Weather and seasons"),("pack","g.pack","Авч явах зүйлс","What to pack"),("money","g.money","Мөнгө, төлбөр","Currency and payment"),("internet","g.net","Интернет, SIM карт","Internet and SIM cards"),("transport","g.tr","Тээвэр","Transportation"),("stay","g.stay","Байр","Where you sleep"),("culture","g.cult","Аюулгүй байдал, ёс заншил","Safety and etiquette"),("faq","g.faq","Түгээмэл асуулт","Questions")]
toc_html = "".join(f'<a href="#{i}">{t(k,mn,en)}</a>' for i,k,mn,en in toc)
guide_body = f'''
<div class="wrap phead">
  <p class="crumb"><a href="index.html">{t("nav.home","Нүүр","Home")}</a> / {t("nav.guide","Гарын авлага","Travel guide")}</p>
  {t("g.h1","Монголд аялах гарын авлага","A traveller's guide to Mongolia","h1")}
  {t("g.lead","Аялахаас өмнө мэдэх хэрэгтэй зүйлс: улирал, виз, зам, байр, хувцас, мөнгө, ёс заншил.","What to know before you go: seasons, visas, roads, stays, clothing, money and customs.","p",'class="lead"')}
</div>
<div class="wrap gd">
  <nav class="toc" aria-label="{a('aria.toc','Агуулга','Contents')}" data-t-aria-label="aria.toc">{toc_html}</nav>
  <div>
    <section class="gsec" id="visa">{t("g.visa","Виз","Visas","h2")}
      {t("g.visa.p","Визийн шаардлага таны паспортоос хамаарна. Олон орны иргэд тодорхой хоногоор визгүй зорчих боломжтой. Аялахаасаа өмнө өөрийн улс дахь Монгол Улсын Элчин сайдын яамнаас лавлаарай. Шаардлагатай бол бид урилгын бичиг гаргаж өгнө.","Visa rules depend on your passport. Many nationalities may visit visa-free for a set number of days. Check with the Mongolian embassy in your country before travelling; we can provide an invitation letter if you need one.","p")}
    </section>
    <section class="gsec" id="when">{t("g.when","Хэзээ очих вэ","When to go","h2")}
      {t("g.when.p","Монгол эх газрын эрс тэс уур амьсгалтай. Зун богино, дулаан; өвөл урт, хүйтэн. Ихэнх аялагч 6–9-р сард ирдэг.","Mongolia has a sharply continental climate: short warm summers and long cold winters. Most travellers come between June and September.","p",'class="lead"')}
    </section>
    <section class="gsec" id="weather">{t("g.wx","Цаг агаар, улирал","Weather and seasons","h2")}
      {t("g.wx.p","Өдөр, шөнийн температурын зөрүү их, нэг өдөрт 15–20 хэмээр өөрчлөгдөх нь элбэг. Зуны өдөр ихэвчлэн 20–30 хэм, говьд илүү халуун; уулархаг нутагт шөнө 0 хэм хүртэл хүйтэрч болно. Улаанбаатар бол дэлхийн хамгийн хүйтэн нийслэлүүдийн нэг.","Temperatures swing widely, often by 15–20°C within a day. Summer days are usually 20–30°C and hotter in the Gobi, while mountain nights can drop close to freezing. Ulaanbaatar is one of the coldest capitals in the world.","p")}
      <div class="seasons">
        <div>{t("g.s1","Хавар","Spring","b")}{t("g.s1m","4–5-р сар","April–May","span")}{t("g.s1p","Салхитай, хувирамтгай. Төлийн улирал.","Windy and changeable. The season of newborn livestock.","p")}</div>
        <div>{t("g.s2","Зун","Summer","b")}{t("g.s2m","6–8-р сар","June–August","span")}{t("g.s2p","Ногоон тал, дулаан өдөр. Наадам 7-р сарын 11–13.","Green steppe and warm days. Naadam on 11–13 July.","p")}</div>
        <div>{t("g.s3","Намар","Autumn","b")}{t("g.s3m","9–10-р сар","September–October","span")}{t("g.s3p","Шаргал өнгө, тунгалаг тэнгэр. Бүргэдийн баяр 10-р сарын эхээр.","Golden colours, clear skies. The Eagle Festival in early October.","p")}</div>
        <div>{t("g.s4","Өвөл","Winter","b")}{t("g.s4m","11–3-р сар","November–March","span")}{t("g.s4p","Хасах 20–30 хэм, цэлмэг өдрүүд. Нохой чарга, мөсөн гол.","Minus 20 to 30°C with bright days. Dog sleds and frozen rivers.","p")}</div>
      </div>
    </section>
    <section class="gsec" id="internet">{t("g.net","Интернет, SIM карт","Internet and SIM cards","h2")}
      {t("g.net.p","Улаанбаатар болон аймгийн төвүүдэд 4G сүлжээ сайн. Нисэх буудал болон хотын гар утасны операторуудын салбарт жуулчны SIM карт худалдаалдаг бөгөөд паспорт шаардлагатай. Ихэнх гэр бааз Wi-Fi-гүй эсвэл сул; алслагдсан бүсэд сүлжээ огт байхгүй байж болно, үүнийг аяллын нэг хэсэг гэж хүлээж аваарай.","Ulaanbaatar and the province centres have good 4G coverage. Tourist SIM cards are sold at the airport and at mobile operator shops in the city; bring your passport. Most ger camps have weak or no Wi-Fi, and remote areas may have no signal at all, so treat it as part of the journey.","p")}
    </section>
    <section class="gsec" id="transport">{t("g.tr","Тээвэр","Getting around","h2")}
      {t("g.tr.p","Улаанбаатараас гадна ихэнх зам шороон бөгөөд өдөрт 4–7 цаг явах нь элбэг. Бид туршлагатай жолоочтой 4x4 машин эсвэл УАЗ ашигладаг. Баруун аймгууд руу дотоодын нислэгээр явж цаг хэмнэнэ.","Beyond Ulaanbaatar most roads are dirt tracks, and four to seven hours of driving a day is common. We travel in 4x4 vehicles or UAZ vans with experienced drivers, and fly to the far west to save time.","p")}
      <div class="frame wide">{X("gobi","g.img1","Говийн манхан дээгүүр явж буй тэмээн жин","A camel caravan crossing the Gobi dunes")}</div>
    </section>
    <section class="gsec" id="stay">{t("g.stay","Байр","Where you sleep","h2")}
      {t("g.stay.p","Хөдөө жуулчны гэр баазад хоноглоно: гэр бүр зуухтай, ор дэрстэй, шүршүүр, ариун цэврийн өрөө нь нийтийнх. Зарим шөнө малчин айлд хоноглож болно. Улаанбаатарт зочид буудалд байрлана. Тансаг зэрэглэлийн бааз сонгох боломжтой.","In the countryside you stay in tourist ger camps: each ger has a stove and proper beds, with shared showers and toilets. Some nights can be spent with a herding family. In Ulaanbaatar you stay in a hotel. Deluxe camps are available.","p")}
    </section>
    <section class="gsec" id="pack">{t("g.pack","Авч явах зүйлс","What to pack","h2")}
      {t("g.pack.p","Зун ч гэсэн тал нутгийн шөнө хүйтэн байдаг тул давхарлан өмсөх хувцас хамгийн чухал.","Even in summer, steppe nights are cold: layers matter most.","p")}
      <ul class="list">
        <li>{t("g.k1","<b>Дулаан цамц</b> болон салхины хүрэм","<b>A warm fleece</b> and a windproof jacket","span",html_=True)}</li>
        <li>{t("g.k2","<b>Малгай, нарны шил</b>, нарны тос","<b>Sun hat, sunglasses</b> and sunscreen","span",html_=True)}</li>
        <li>{t("g.k3","<b>Тав тухтай гутал</b> явган аялалд","<b>Comfortable walking shoes</b>","span",html_=True)}</li>
        <li>{t("g.k4","<b>Толгойн гэрэл</b> гэрт, шөнө","<b>A headlamp</b> for gers at night","span",html_=True)}</li>
        <li>{t("g.k5","<b>Хувийн эм</b>, нойтон салфетка","<b>Personal medication</b> and wet wipes","span",html_=True)}</li>
        <li>{t("g.k6","<b>Цахилгаан хуримтлуур</b>: зарим баазад цахилгаан хязгаартай","<b>A power bank</b>: power is limited at some camps","span",html_=True)}</li>
      </ul>
    </section>
    <section class="gsec" id="money">{t("g.money","Мөнгө, төлбөр","Money and payment","h2")}
      {t("g.money.p","Монголын мөнгөн тэмдэгт нь төгрөг (MNT). Улаанбаатарт картаар төлөх нь түгээмэл, ATM олон. Хөдөө бэлэн мөнгө хэрэг болно, аймгийн төвүүдэд ATM бий. Аяллын урьдчилгааг банкны шилжүүлгээр төлж, үлдэгдлийг аялал эхлэхээс өмнө төлнө.","The currency is the Mongolian tögrög (MNT). Cards are widely accepted in Ulaanbaatar, where ATMs are plentiful. Carry cash in the countryside; province centres have ATMs. A deposit by bank transfer confirms your journey, and the balance is due before departure.","p")}
    </section>
    <section class="gsec" id="culture">{t("g.cult","Аюулгүй байдал, ёс заншил","Safety and etiquette","h2")}
      {t("g.safe.p","Монгол бол аялагчдад ерөнхийдөө аюулгүй орон. Улаанбаатарын олон хүнтэй газар, автобусанд халаасны хулгайгаас болгоомжил. Хөдөө савласан эсвэл буцалгасан ус ууж, аяллын эмнэлгийн даатгалтай байгаарай. Алслагдсан бүсэд эмнэлэг хол тул хувийн эмээ авч яваарай.","Mongolia is generally a safe country for travellers. Watch for pickpockets in crowded parts of Ulaanbaatar and on buses. In the countryside drink bottled or boiled water, and travel with medical insurance. Hospitals are far apart in remote areas, so carry any personal medication.","p",'class="lead"')}
      {t("g.cult.p","Малчин айлд зочлохдоо дараах энгийн ёсыг сахивал айлын хүмүүс таныг хүндэтгэлтэй угтана.","A few simple customs will make you a welcome guest in a herding family's ger.","p")}
      <ul class="list">
        <li>{t("g.c1","<b>Босгон дээр бүү гишгэ</b>, давж орно","<b>Do not step on the threshold</b>; step over it","span",html_=True)}</li>
        <li>{t("g.c2","<b>Гэрт нар зөв</b>, зүүн гараас эргэж явна","<b>Move clockwise</b> inside the ger","span",html_=True)}</li>
        <li>{t("g.c3","<b>Баганыг бүү түш</b>, хоёр баганын дундуур бүү гар","<b>Do not lean on the two pillars</b> or pass between them","span",html_=True)}</li>
        <li>{t("g.c4","<b>Барьсан зүйлийг баруун гараар</b>, зүүн гараар тулж авна","<b>Accept offerings with the right hand</b>, the left supporting it","span",html_=True)}</li>
        <li>{t("g.c5","<b>Өгсөн хоолноос</b> ядаж амсана","<b>Taste what you are offered</b>, even a little","span",html_=True)}</li>
        <li>{t("g.c6","<b>Хөлөө галын зүг</b> бүү жийлгэ","<b>Do not point your feet</b> at the stove","span",html_=True)}</li>
      </ul>
      <div class="frame wide">{X("winter","g.img2","Өвлийн Тэрэлжид утаа савсуулсан гэр","A ger with a smoking chimney in winter Terelj")}</div>
    </section>
    <section class="gsec" id="faq">{t("g.faq","Түгээмэл асуулт","Questions","h2")}
      <div class="qa">
        <div>{t("q1","Аяллаа хэр эрт захиалах вэ?","How early should I book?","h3")}{t("q1p","Зуны оргил үе, ялангуяа Наадмын үеэр 3–6 сарын өмнө захиалахыг зөвлөж байна.","For the summer peak, especially Naadam, we suggest three to six months ahead.","p")}</div>
        <div>{t("q2","Ганцаараа аялж болох уу?","Can I travel solo?","h3")}{t("q2p","Болно. Тогтмол хуваарьт группт нэгдэх эсвэл хувийн аялал захиалж болно.","Yes. Join a fixed departure or book a private journey.","p")}</div>
        <div>{t("q3","Хоол ямар байдаг вэ?","What is the food like?","h3")}{t("q3p","Махан хоол түлхүү ч цагаан хоолны хүсэлтийг урьдчилан хэлбэл бэлтгэнэ.","Meals are meat-led, but vegetarian requests are prepared when you tell us in advance.","p")}</div>
        <div>{t("q4","Интернэт байдаг уу?","Is there internet?","h3")}{t("q4p","Ихэнх суурин газар гар утасны сүлжээтэй, алслагдсан бүсэд тасрах нь бий.","Most settlements have mobile coverage; remote areas can drop out.","p")}</div>
      </div>
    </section>
  </div>
</div>
'''
page("guide", "guide.html", "Аяллын гарын авлага — ECU Tour", "Travel guide — ECU Tour", "Монголд аялах гарын авлага: улирал, виз, тээвэр, байр, хувцас, мөнгө, ёс заншил.", guide_body, guide_css)

# =====================================================================
# CONTACT
# =====================================================================
contact_css = '''
.ct{display:grid;grid-template-columns:minmax(0,1.2fr) minmax(0,1fr);gap:clamp(40px,8vw,140px);padding-bottom:clamp(72px,10vw,140px);align-items:start}
.cl{list-style:none;margin:0;padding:0}
.cl li{display:grid;grid-template-columns:minmax(0,11rem) minmax(0,1fr);gap:6px 32px;padding:26px 0;border-top:1px solid var(--line)}
.cl li:last-child{border-bottom:1px solid var(--line)}
.cl dt,.cl .k{font:500 14px var(--sans);color:var(--bronzeT)}
.cl .v{font:500 clamp(24px,2.4vw,32px)/1.25 var(--serif)}
.cl .v a{text-decoration:none}.cl .v a:hover{text-decoration:underline}
.cl .small{display:block;margin-top:6px}
.cpanel{display:grid;gap:22px}
.cpanel .frame{aspect-ratio:4/5}
@media(max-width:860px){.ct{grid-template-columns:1fr}.cl li{grid-template-columns:1fr}}
'''
contact_body = f'''
<div class="wrap phead">
  <p class="crumb"><a href="index.html">{t("nav.home","Нүүр","Home")}</a> / {t("nav.contact","Холбоо барих","Contact")}</p>
  {t("ct.h1","Бидэнтэй холбогдох","Get in touch","h1")}
  {t("ct.lead","Аяллын зөвлөх тань ихэвчлэн нэг ажлын өдөрт багтаан хариулна.","A travel advisor usually replies within one working day.","p",'class="lead"')}
</div>
<div class="wrap ct">
  <ul class="cl">
    <li><span class="k">WhatsApp</span><span class="v"><a href="https://wa.me/97699000000">+976 9900 0000</a>{t("ct.hrs","Даваа–Бямба, 9:00–18:00 (Улаанбаатарын цаг)","Mon–Sat, 9:00–18:00 Ulaanbaatar time","span",'class="small"')}</span></li>
    <li><span class="k">{t("ct.mail","Имэйл","Email")}</span><span class="v"><a href="mailto:info@ecutour.mn">info@ecutour.mn</a></span></li>
    <li><span class="k">Facebook</span><span class="v"><a href="https://www.facebook.com/sodonlineshop88">ECU Tour</a>{t("ct.fb","Messenger-ээр бичиж болно","Message us on Messenger","span",'class="small"')}</span></li>
    <li><span class="k">{t("ct.co","Компани","Company")}</span><span class="v">{t("ft.llc","Элит Чанар Урлал ХХК","Elite Chanar Urlal LLC")}{t("ft.city","Улаанбаатар хот","Ulaanbaatar, Mongolia","span",'class="small"')}</span></li>
  </ul>
  <div class="cpanel">
    <div class="frame">{X("naadam","ct.alt","Наадмын уралдаанд давхиж буй хүүхэд уяачид","Child jockeys galloping at Naadam")}</div>
    {t("ct.p","Аяллын хүсэлтээ дэлгэрэнгүй бичих бол аялал төлөвлөх хуудсыг ашиглаарай.","For a detailed trip request, use the planning page.","p",'class="small"')}
    <a class="btn" href="plan.html" style="justify-self:start">{t("ct.btn","Аяллаа төлөвлөх","Plan your journey")}{ARR}</a>
  </div>
</div>
{demo('<div class="wrap">' + t("ct.demo","Утас, имэйл нь демо хувилбарын жишээ мэдээлэл.","Phone and email are sample details in this demo.","p",'class="small" style="padding-bottom:48px"') + '</div>')}
'''
page("contact", "contact.html", "Холбоо барих — ECU Tour", "Contact — ECU Tour", "ECU Tour-тай WhatsApp, имэйл, Facebook-ээр холбогдох.", contact_body, contact_css)

# 404
nf_body = f'''<div class="wrap phead" style="min-height:60vh">{t("nf.h1","Хуудас олдсонгүй","Page not found","h1")}{t("nf.p","Хаяг өөрчлөгдсөн байж магадгүй. Нүүр хуудас руу буцаж аяллуудаа үзээрэй.","The address may have changed. Head back home to browse the journeys.","p",'class="lead"')}<p style="margin-top:32px"><a class="btn" href="index.html">{t("nav.home","Нүүр","Home")}</a></p></div>'''
page("nf", "404.html", "Хуудас олдсонгүй — ECU Tour", "Page not found — ECU Tour", "Хуудас олдсонгүй.", nf_body)

# footer tour names need i18n too: add per-tour keys
pub = {k: CFG[k] for k in ("whatsapp", "email", "form_endpoint")}  # public values only, never secrets
open(os.path.join(OUT, "js/i18n.js"), "w", encoding="utf-8").write("window.DICT=" + json.dumps(DICT, ensure_ascii=False) + ";\nwindow.ECU_CFG=" + json.dumps(pub) + ";\n")
today = datetime.date.today().isoformat()
urls = "".join(f"<url><loc>{CFG['base']}{'' if f == 'index.html' else f}</loc><lastmod>{today}</lastmod></url>" for f in PAGES if f != "404.html")
open(os.path.join(OUT, "sitemap.xml"), "w").write(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n')
open(os.path.join(OUT, "robots.txt"), "w").write("User-agent: *\nAllow: /\n" + (f"Sitemap: {CFG['base']}sitemap.xml\n" if CFG["live"] else ""))
print("pages ok, keys:", len(DICT))
