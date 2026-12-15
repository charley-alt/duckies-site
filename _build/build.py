#!/usr/bin/env python3
"""Builds the Duckies Daycare site.

Every page shares one header, menu and footer (layout() below).
Page content lives in _build/pages/*.html (the homepage) and in PAGES below.
Run:  python3 _build/build.py   (from the repo root)
It writes index.html, <page>/index.html, sitemap.xml and _redirects.
Asset links are relative ({{P}} = "" on the homepage, "../" one folder down),
so the site works on Cloudflare Pages and in local previews alike.
"""
import html, os, re
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SITE = "https://www.duckiespre-school.co.uk"
VER = "20261215c"  # bump to make browsers fetch new CSS/JS

try:
    from PIL import Image
except ImportError:  # dimensions only used for width/height hints
    Image = None

def dims(name):
    f = ROOT / "images" / f"{name}-1100.webp"
    if Image and f.exists():
        return Image.open(f).size
    return (1100, 1467)

def photo(name, alt, caption="", c="#B5EAD1", dot="#FFD23F", m=1, rot=0, sizes="(max-width: 860px) 88vw, 460px", lazy=True):
    w, h = dims(name)
    cap = f"\n        <figcaption>{caption}</figcaption>" if caption else ""
    load = ' loading="lazy"' if lazy else ' fetchpriority="high"'
    return f'''<figure class="photo" style="--c: {c}; --dot: {dot}; --m: var(--splat-{m}); --rot: {rot}deg">
        <img src="{{{{P}}}}images/{name}-600.webp"
             srcset="{{{{P}}}}images/{name}-600.webp 600w, {{{{P}}}}images/{name}-1100.webp 1100w"
             sizes="{sizes}"
             alt="{alt}" width="{w}" height="{h}"{load}>{cap}
      </figure>'''

ICON = {
 "shield": '<path d="M12 3 4.5 6v5.5c0 4.6 3.2 8.2 7.5 9.5 4.3-1.3 7.5-4.9 7.5-9.5V6L12 3Z"/><path d="m8.8 12 2.2 2.2 4.4-4.6"/>',
 "camera": '<rect x="3" y="7" width="18" height="12" rx="2.5"/><circle cx="12" cy="13" r="3.2"/><path d="M8.5 7 10 4.5h4L15.5 7"/>',
 "lock": '<rect x="5" y="10.5" width="14" height="10" rx="2.2"/><path d="M8 10.5V8a4 4 0 0 1 8 0v2.5"/>',
 "car": '<path d="M5 16.5V12l2-5h10l2 5v4.5"/><path d="M4 16.5h16"/><circle cx="7.5" cy="17" r="1.6"/><circle cx="16.5" cy="17" r="1.6"/>',
 "phone": '<rect x="7" y="2.5" width="10" height="19" rx="2.5"/><path d="M11 18.5h2"/>',
 "heart": '<path d="M12 20s-7.5-4.6-7.5-10A4.3 4.3 0 0 1 12 7.3 4.3 4.3 0 0 1 19.5 10c0 5.4-7.5 10-7.5 10Z"/>',
 "star": '<path d="m12 4 2.4 4.9 5.4.8-3.9 3.8.9 5.4L12 16.4 7.2 18.9l.9-5.4L4.2 9.7l5.4-.8Z"/>',
 "apple": '<path d="M12 7c-1.2-1.6-4-2-5.6-.4-2.4 2.4-1.2 8 1.6 11 1.2 1.3 2.6 1.6 4 .8 1.4.8 2.8.5 4-.8 2.8-3 4-8.6 1.6-11C16 5 13.2 5.4 12 7Z"/><path d="M12 7c0-2 1-3.5 2.5-4"/>',
 "clock": '<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>',
 "doc": '<path d="M7 3h7l4 4v14H7Z"/><path d="M14 3v4h4M9.5 12h5M9.5 15.5h5"/>',
 "download": '<path d="M12 4v11M7.5 10.5 12 15l4.5-4.5M5 19h14"/>',
 "people": '<circle cx="9" cy="9" r="3"/><path d="M3.5 19c.6-3 2.9-4.5 5.5-4.5s4.9 1.5 5.5 4.5"/><circle cx="17" cy="9.5" r="2.4"/><path d="M15.5 14.6c2.3.2 4 1.6 4.5 4.4"/>',
 "sun": '<circle cx="12" cy="12" r="4"/><path d="M12 2.5v2M12 19.5v2M4.6 4.6 6 6M18 18l1.4 1.4M2.5 12h2M19.5 12h2M4.6 19.4 6 18M18 6l1.4-1.4"/>',
}
def icon(n, size=22):
    return f'<svg viewBox="0 0 24 24" width="{size}" height="{size}" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{ICON[n]}</svg>'

def card(ic, c, title, text):
    return f'<div class="card"><div class="card__dot" style="--c: {c}">{icon(ic)}</div><h3>{title}</h3><p>{text}</p></div>'

WAVE_IN = '<svg class="wave" viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true"><path d="M0 30 C 120 0, 240 60, 360 30 S 600 0, 720 30 S 960 60, 1080 30 S 1320 0, 1440 30 V 60 H 0 Z" fill="#FFF1C2"/></svg>'
WAVE_OUT = '<svg class="wave" viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true"><path d="M0 30 C 120 60, 240 0, 360 30 S 600 60, 720 30 S 960 0, 1080 30 S 1320 60, 1440 30 V 0 H 0 Z" fill="#FFF1C2"/></svg>'

def page_hero(crumb, note, title, lead, media="", buttons=""):
    crumbs = f'<p class="crumbs"><a href="{{{{P}}}}">Home</a> / {crumb}</p>' if crumb else ""
    btns = f'<div class="btn-row">{buttons}</div>' if buttons else ""
    med = f'<div class="page-hero__media">{media}</div>' if media else ""
    return f'''<section class="page-hero">
  <div class="wrap">
    <div class="page-hero__text">
      {crumbs}
      <p class="note">{note}</p>
      <h1>{title}</h1>
      <p class="page-hero__lead">{lead}</p>
      {btns}
    </div>
    {med}
  </div>
</section>'''

def band(title, text, primary=("Book a visit", "contact/"), secondary=("Call 07534 347346", "tel:+447534347346")):
    p_href = primary[1] if primary[1].startswith(("tel:", "mailto:", "http")) else "{{P}}" + primary[1]
    s_href = secondary[1] if secondary[1].startswith(("tel:", "mailto:", "http")) else "{{P}}" + secondary[1]
    return f'''<section class="band">
  <div class="wrap">
    <div class="fees__card">
      <div><h2>{title}</h2><p class="section-lead">{text}</p></div>
      <div class="btn-row"><a class="btn btn--yellow" href="{p_href}">{primary[0]}</a><a class="btn" href="{s_href}">{secondary[0]}</a></div>
    </div>
  </div>
</section>'''

# ---------------------------------------------------------------- layout
NAV = [("about/", "About us"), ("a-day-at-duckies/", "A day at Duckies"), ("holiday-club/", "Holiday club"),
       ("fees-and-funding/", "Fees &amp; funding"), ("parents/", "Parents")]

def layout(slug, title, desc, body, robots=""):
    depth = 0 if slug == "" else slug.strip("/").count("/") + 1
    P = "../" * depth
    url = SITE + "/" + slug
    nav = "\n      ".join(
        f'<a href="{P}{href}"' + (' aria-current="page"' if href == slug else "") + f'>{label}</a>' for href, label in NAV)
    book_current = ' aria-current="page"' if slug == "contact/" else ""
    robots_tag = f'\n<meta name="robots" content="{robots}">' if robots else ""
    ld = ""
    if slug == "":
        ld = '''
<script type="application/ld+json">
{"@context":"https://schema.org","@type":"ChildCare","name":"Duckies Daycare","legalName":"Duckies Pre-school Ltd","url":"https://www.duckiespre-school.co.uk/","logo":"https://www.duckiespre-school.co.uk/images/duckies-logo.png","image":"https://www.duckiespre-school.co.uk/images/og-image.jpg","description":"Ofsted-registered daycare and nursery in Barnstaple, North Devon, for children aged 3 months to 5 years, with a holiday club for ages 2 to 8.","telephone":"+447534347346","email":"duckiespreschool@gmail.com","address":{"@type":"PostalAddress","streetAddress":"Braunton Road","addressLocality":"Barnstaple","addressRegion":"Devon","postalCode":"EX31 1LG","addressCountry":"GB"},"areaServed":"Barnstaple, North Devon","openingHoursSpecification":[{"@type":"OpeningHoursSpecification","dayOfWeek":["Monday","Tuesday","Wednesday","Thursday","Friday"],"opens":"08:00","closes":"18:00"}],"sameAs":["https://www.facebook.com/Duckies-Preschool-107787874511960"]}
</script>'''
    page = f'''<!doctype html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">{robots_tag}
<link rel="canonical" href="{url}">
<meta name="theme-color" content="#FFD23F">
<link rel="icon" type="image/png" href="{P}favicon.png">
<link rel="apple-touch-icon" href="{P}apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Duckies Daycare">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:image" content="{SITE}/images/og-image.jpg">
<meta property="og:locale" content="en_GB">
<meta name="twitter:card" content="summary_large_image">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Nunito:wght@400;600;700;800&amp;family=Playpen+Sans:wght@500;600;700&amp;display=swap" rel="stylesheet">
<link rel="stylesheet" href="{P}css/styles.css?v={VER}">{ld}
</head>
<body>
<a class="skip-link" href="#main">Skip to content</a>

<div class="topbar">
  <div class="wrap topbar__wrap">
    <div class="topbar__track">
      <span class="topbar__item">Open 51 weeks a year · Monday to Friday, 8am – 6pm</span>
      <span class="topbar__item"><a href="tel:+447534347346">07534 347346</a></span>
      <span class="topbar__item"><a href="mailto:duckiespreschool@gmail.com">duckiespreschool@gmail.com</a></span>
    </div>
  </div>
</div>

<header class="site-header">
  <div class="wrap">
    <a class="logo" href="{P or './'}" aria-label="Duckies Daycare home">
      <img src="{P}images/duckies-logo.webp" alt="Duckies Daycare" width="440" height="287">
    </a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-nav">
      <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg>
      Menu
    </button>
    <nav class="nav" id="site-nav" aria-label="Main">
      {nav}
      <a class="btn btn--yellow" href="{P}contact/"{book_current}>Book a visit</a>
    </nav>
  </div>
</header>

<main id="main">
{body.replace("{{P}}", P).strip()}
</main>

<footer class="site-footer">
  <svg class="wave" viewBox="0 0 1440 60" preserveAspectRatio="none" aria-hidden="true"><path d="M0 30 C 120 0, 240 60, 360 30 S 600 0, 720 30 S 960 60, 1080 30 S 1320 0, 1440 30 V 60 H 0 Z" fill="#B5EAD1"/></svg>
  <div class="wrap footer__grid">
    <div class="footer__brand">
      <img src="{P}images/duck-family.webp" alt="" width="480" height="260" loading="lazy">
      <p>Duckies Daycare &amp; Nursery<br>Braunton Road, Barnstaple, EX31 1LG</p>
    </div>
    <nav class="footer__col" aria-label="For parents">
      <h2>For parents</h2>
      <a href="{P}parents/#term-dates">Term dates</a>
      <a href="{P}a-day-at-duckies/#parent-app">Parent app</a>
      <a href="{P}parents/#policies">Policies &amp; procedures</a>
      <a href="{P}fees-and-funding/">Fees &amp; funding</a>
    </nav>
    <nav class="footer__col" aria-label="About Duckies">
      <h2>About Duckies</h2>
      <a href="{P}about/">About us</a>
      <a href="{P}about/#team">Our team</a>
      <a href="{P}careers/">Careers</a>
      <a href="{P}contact/">Book a visit</a>
    </nav>
    <nav class="footer__col" aria-label="Follow us">
      <h2>Follow us</h2>
      <a href="https://www.facebook.com/Duckies-Preschool-107787874511960" target="_blank" rel="noopener">Facebook</a>
      <a href="https://reports.ofsted.gov.uk/provider/16/2603373" target="_blank" rel="noopener">Ofsted report</a>
    </nav>
  </div>
  <div class="wrap footer__base">
    <span>© <span data-year>2026</span> Duckies Pre-school Ltd · Company no. 12276892</span>
    <span class="credit">Website by <a href="https://goneroguewebdesign.co.uk" target="_blank" rel="noopener">Gone Rogue</a></span>
    <nav aria-label="Legal"><a href="{P}privacy/">Privacy</a><a href="{P}cookies/">Cookies</a></nav>
  </div>
</footer>

<script src="{P}js/main.js?v={VER}" defer></script>
<script src="{P}js/forms.js?v={VER}" defer></script>
</body>
</html>
'''
    return page

# ---------------------------------------------------------------- shared bits
CONTACT_FORM = '''<form class="form-card" action="https://api.web3forms.com/submit" method="POST" data-web3forms novalidate>
      <div class="form-card__head"><h3>Book a visit</h3><p>It only takes a minute. We'll call or email you back.</p></div>
      <input type="hidden" name="access_key" value="YOUR_ACCESS_KEY_HERE">
      <input type="hidden" name="subject" value="New visit request — Duckies website">
      <input type="hidden" name="from_name" value="Duckies Daycare website">
      <input type="hidden" name="Form" value="__FORMNAME__">
      <input type="hidden" name="redirect" value="https://www.duckiespre-school.co.uk/thank-you/">
      <input type="checkbox" name="botcheck" class="visually-hidden" tabindex="-1" autocomplete="off" aria-hidden="true">
      <div class="field-row">
        <label class="field" for="f-name"><span>Your name <span class="req">*</span></span><input id="f-name" type="text" name="Name" autocomplete="name" required></label>
        <label class="field" for="f-phone"><span>Phone</span><input id="f-phone" type="tel" name="Phone number" autocomplete="tel"></label>
      </div>
      <label class="field" for="f-email"><span>Email <span class="req">*</span></span><input id="f-email" type="email" name="email" autocomplete="email" required></label>
      <div class="field-row">
        <label class="field" for="f-age"><span>Your child's age</span><input id="f-age" type="text" name="Child's age" placeholder="e.g. 14 months"></label>
        <label class="field" for="f-interest"><span>Interested in</span>
          <select id="f-interest" name="Interested in">
            <option>Nursery place</option>
            <option>Holiday club</option>
            <option>Not sure yet</option>
          </select>
        </label>
      </div>
      <label class="field" for="f-message"><span>Anything else we should know? <span class="req">*</span></span><textarea id="f-message" name="Message" rows="4" required placeholder="Days you're thinking of, start date, any questions…"></textarea></label>
      <button class="btn btn--yellow" type="submit">Send my request</button>
      <p class="form-status" role="status" aria-live="polite"></p>
    </form>'''

CONTACT_LIST = '''<dl class="contact__list">
        <div style="--c: #FFE27A"><span class="ic" aria-hidden="true">''' + icon("clock").replace(ICON["clock"], '<path d="M12 21s-6.5-5.6-6.5-11a6.5 6.5 0 0 1 13 0c0 5.4-6.5 11-6.5 11Z"/><circle cx="12" cy="10" r="2.3"/>') + '''</span><span><dt>Find us</dt><dd>Braunton Road, Barnstaple, EX31 1LG<br>Free parking on site<br><a href="https://www.google.com/maps/search/?api=1&amp;query=Duckies+Pre-school+Braunton+Road+Barnstaple+EX31+1LG" target="_blank" rel="noopener">Get directions</a></dd></span></div>
        <div style="--c: #FFB8D1"><span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M6.5 3.5h3l1.5 4-2 1.3a10 10 0 0 0 6.2 6.2l1.3-2 4 1.5v3a2 2 0 0 1-2.2 2A16.5 16.5 0 0 1 4.5 5.7a2 2 0 0 1 2-2.2Z"/></svg></span><span><dt>Call</dt><dd><a href="tel:+447534347346">07534 347346</a></dd></span></div>
        <div style="--c: #A8DAF5"><span class="ic" aria-hidden="true"><svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="5.5" width="18" height="13" rx="2.5"/><path d="m4 7 8 6 8-6"/></svg></span><span><dt>Email</dt><dd><a href="mailto:duckiespreschool@gmail.com">duckiespreschool@gmail.com</a></dd></span></div>
        <div style="--c: #B5EAD1"><span class="ic" aria-hidden="true">''' + icon("clock") + '''</span><span><dt>Open</dt><dd>Monday to Friday, 8am – 6pm<br>51 weeks a year</dd></span></div>
      </dl>'''

REVIEWS = [
 ("Paige", "#FFF1C2", -1.5, "I cannot recommend Duckies Daycare enough, they have done so much for our son he was super upset at 1st going in but they were so patient and welcoming and now he can't wait to go to nursery. he has come on leaps and bounds. The staff at Duckies Daycare are so knowledgeable. My son adores the team. Thank you so much for everything I highly recommend!!"),
 ("Robert", "#DDF4FF", 1, "Highly recommend Duckies Daycare! I have an 8 month old who goes twice a week and I get regular updates throughout the day of what she has been up to, how she is developing and what she has eaten that day via the parent app. The staff are so lovely and my little one loves attending. Thank you Duckies team"),
 ("Amy", "#EDE5FF", -0.5, "Absolutely lovely pre-school. My little boy has settled in so well and now loves it so much that as soon as he sees Kara his arms are flapping with excitement and he always blows them kisses! He’s very eager to say bye to mummy once that door is open, he’s so excited. The team are amazing. I’m so happy we found a happy and welcoming place for him to develop, learn and play."),
 ("Grandparent", "#D5F2E3", 1, "My Grandson goes here and loves it. Not only is he learning to be with other children but is also taught how to do simple things. Parents are kept well informed with what he is doing each day which I think is very good and would not hesitate to recommend."),
 ("Amy", "#FFE2D3", -1, "We can not thank Duckies Enough for the love, care and support they have given to our daughter during her time at Duckies. We are so grateful for the kindness, patience and encouragement they have shown everyday. They have helped create so many happy memories and an amazing start to our daughters learning journey."),
 ("Sophie", "#FFF1C2", 0.5, "Duckies has helped our daughter gain so much confidence and be ready for her transition to school. we cannot thank them enough!"),
]

TEAM = '''<div class="team__grid">
      <div class="person"><div class="person__face" style="--c: #FFE27A" aria-hidden="true">K</div><h3>Kara</h3><p>Nursery Manager &amp; Safeguarding Lead<br>10+ years</p></div>
      <div class="person"><div class="person__face" style="--c: #FFB8D1" aria-hidden="true">S</div><h3>Samantha</h3><p>Deputy Manager &amp; Deputy Safeguarding Lead<br>15+ years</p></div>
      <div class="person"><div class="person__face" style="--c: #B5EAD1" aria-hidden="true">N</div><h3>Natasha</h3><p>Assistant Deputy Manager<br>15 years</p></div>
      <div class="person"><div class="person__face" style="--c: #A8DAF5" aria-hidden="true">C</div><h3>Chris</h3><p>Pre-School Room Lead<br>20+ years</p></div>
      <div class="person"><div class="person__face" style="--c: #CDB8FF" aria-hidden="true">R</div><h3>Ruby C</h3><p>Baby Room Lead<br>2 years</p></div>
      <div class="person"><div class="person__face" style="--c: #FFE27A" aria-hidden="true">R</div><h3>Ruby Hi</h3><p>Practitioner<br>2 years</p></div>
      <div class="person"><div class="person__face" style="--c: #FFB8D1" aria-hidden="true">O</div><h3>Olivia</h3><p>Level 3 Apprentice</p></div>
      <div class="person"><div class="person__face" style="--c: #B5EAD1" aria-hidden="true">R</div><h3>Ruby Hu</h3><p>Level 3 Apprentice</p></div>
    </div>'''

def gallery(items):
    out = []
    for name, alt in items:
        w, h = dims(name)
        out.append(f'<img src="{{{{P}}}}images/{name}-600.webp" alt="{alt}" width="{w}" height="{h}" loading="lazy">')
    return '<div class="gallery">\n      ' + "\n      ".join(out) + "\n    </div>"

# ---------------------------------------------------------------- pages
PAGES = {}

PAGES["about/"] = ("About us | Duckies Daycare, Barnstaple",
 "Meet Duckies Daycare: a friendly, Ofsted Good nursery and pre-school in Barnstaple, North Devon, with an experienced team, a key person for every child and lots of happy families.",
 page_hero("About us", "welcome to our pond", "Taking your child under our wing",
   "Duckies is a family-run, home-from-home daycare and pre-school in Barnstaple. We're Ofsted registered and rated Good, and every child here is known, loved and encouraged to be curious.",
   photo("main-room", "Bright main playroom at Duckies with a giant giraffe, play kitchen and soft play shapes", "our big playroom", "#FFE27A", "#FFB8D1", 2, -12, lazy=False),
   '<a class="btn btn--yellow" href="{{P}}contact/">Come and visit us</a><a class="btn" href="#team">Meet the team</a>')
 + f'''
{WAVE_IN}
<section class="section section--tint">
  <div class="wrap">
    <div class="section-head section-head--center">
      <h2 class="section-title">What makes Duckies, Duckies</h2>
      <p class="section-lead">The little things that add up to happy days.</p>
    </div>
    <div class="cards">
      {card("heart", "#FFB8D1", "A home from home", "A warm, family feel where your child can relax, be themselves and make friends.")}
      {card("people", "#FFE27A", "A key person for every child", "Your child's key person gets to know them really well and tracks their needs and interests as they grow.")}
      {card("star", "#B5EAD1", "Learning through play", "We follow the Early Years Foundation Stage (EYFS) across all seven areas of learning, all through play.")}
      {card("shield", "#A8DAF5", "Safe and secure", "Ofsted registered and rated Good, with CCTV, coded entry and a designated safeguarding lead.")}
      {card("phone", "#CDB8FF", "Never miss a moment", "Our parent app shares your child's day with you in real time, from meals to milestones.")}
      {card("sun", "#FFE2D3", "Open when you need us", "Monday to Friday, 8am to 6pm, 51 weeks a year, with Government-funded hours available.")}
    </div>
  </div>
</section>
{WAVE_OUT}

<section class="section team" id="team">
  <div class="wrap">
    <h2 class="section-title">Meet the flock</h2>
    <p class="section-lead">More than 60 years of early years experience between us, and a lot of love.</p>
    {TEAM}
    <p class="team__more">Fancy joining the flock? <a href="{{{{P}}}}careers/">Careers at Duckies →</a></p>
  </div>
</section>

<section class="section" id="gallery" style="padding-top: 0">
  <div class="wrap">
    <div class="section-head section-head--center">
      <p class="note">have a peek</p>
      <h2 class="section-title">Take a look around</h2>
    </div>
    {gallery([("rocket", "Space corner with a toy rocket ship and dressing-up"),
              ("reading-octopus", "Giant purple octopus cushion in the reading area"),
              ("caterpillar-tunnel", "Bright caterpillar play tunnel"),
              ("soft-play-slide", "Soft play slide and ball pool"),
              ("mud-kitchen", "Mud kitchen in the garden"),
              ("messy-play", "Messy play tray with coloured rice and paint"),
              ("den", "Cosy sensory den with fairy lights"),
              ("craft-table", "Craft table and colourful learning displays")])}
  </div>
</section>

<section class="reviews section" id="reviews" style="padding-top: 0">
  <div class="wrap">
    <h2 class="section-title">Happy parents say…</h2>
    <div class="notes" style="grid-template-columns: repeat(auto-fill, minmax(min(100%, 300px), 1fr))">
      ''' + "\n      ".join(f'<figure class="sticky" style="--c: {c}; --tilt: {t}deg"><blockquote>“{html.escape(q)}”</blockquote><figcaption>{n}</figcaption></figure>' for n, c, t, q in REVIEWS) + f'''
    </div>
  </div>
</section>
''' + band("Come and see for yourself", "The best way to get a feel for Duckies is a visit. We'd love to show you around."))

PAGES["a-day-at-duckies/"] = ("A day at Duckies | Rooms, learning, food and parent app",
 "See inside Duckies Daycare in Barnstaple: our nursery and pre-school rooms, garden, soft play and sleep room, learning through the EYFS, home-cooked food and our parent app.",
 page_hero("A day at Duckies", "busy hands and full tummies", "A day at Duckies",
   "From cosy cuddles in the nursery to getting school-ready in pre-school, here's what your child's day looks like with us.",
   photo("room-preschool", "Pre-school room with a wooden train table and number line", "our pre-school room", "#A8DAF5", "#FFE27A", 3, 14, lazy=False),
   '<a class="btn btn--yellow" href="#rooms">Our rooms</a><a class="btn" href="#food">Food</a>')
 + f'''
<section class="section" id="rooms" style="padding-top: 8px">
  <div class="wrap">
    <div class="split">
      <div class="split__media">{photo("room-nursery", "Nursery room with soft toys, low shelves and baby-safe play areas", "the ducklings", "#FFB8D1", "#A8DAF5", 2, -10)}</div>
      <div class="split__text">
        <p class="note">3 months to 3 years</p>
        <h2 class="section-title">Nursery: the Ducklings</h2>
        <div class="prose"><p>A safe, secure, bright and stimulating space for our youngest children. Play is shaped around each child's needs and interests, with lots of adult interaction and sensory experiences to explore.</p></div>
      </div>
    </div>
    <div class="split split--flip">
      <div class="split__media">{photo("room-roleplay", "Pre-school role play area with dolls, cribs and a play kitchen", "role play time", "#FFE27A", "#FFB8D1", 1, 12)}</div>
      <div class="split__text">
        <p class="note">3 to 5 years</p>
        <h2 class="section-title">Pre-school: the Duckies</h2>
        <div class="prose"><p>A bright, spacious and interactive room, split into areas that cover the Early Years Foundation Stage. Our highly trained team help children grow in independence and confidence, so they're ready for school.</p></div>
      </div>
    </div>
  </div>
</section>

{WAVE_IN}
<section class="section section--tint">
  <div class="wrap">
    <div class="section-head section-head--center">
      <h2 class="section-title">Room to play, rest and explore</h2>
    </div>
    <div class="cards">
      <div class="card" style="padding: 0; overflow: hidden"><img src="{{{{P}}}}images/garden-600.webp" alt="Undercover garden with artificial grass, play kitchen and bikes" width="{dims('garden')[0]}" height="{dims('garden')[1]}" loading="lazy" style="width: 100%; aspect-ratio: 4 / 3; object-fit: cover"><div style="padding: 20px 22px 24px"><h3>The garden</h3><p>Our undercover garden has a mud kitchen, sand tray, books, arts and crafts and small-world toys. Rain or shine, you'll find us outside.</p></div></div>
      <div class="card" style="padding: 0; overflow: hidden"><img src="{{{{P}}}}images/soft-play-600.webp" alt="Large soft play frame with slide and ball pool" width="{dims('soft-play')[0]}" height="{dims('soft-play')[1]}" loading="lazy" style="width: 100%; aspect-ratio: 4 / 3; object-fit: cover"><div style="padding: 20px 22px 24px"><h3>Soft play</h3><p>A big soft play area with a slide, ball pool, indoor swing and indoor grass, great for building confidence.</p></div></div>
      <div class="card" style="padding: 0; overflow: hidden"><img src="{{{{P}}}}images/sleep-room-600.webp" alt="Calm sleep room with wooden cots" width="{dims('sleep-room')[0]}" height="{dims('sleep-room')[1]}" loading="lazy" style="width: 100%; aspect-ratio: 4 / 3; object-fit: cover"><div style="padding: 20px 22px 24px"><h3>Sleep room</h3><p>Wooden cots for little ones and sleep mats for older children. We follow your child's routine from home and check on them regularly.</p></div></div>
    </div>
    <div class="cards" style="margin-top: 20px">
      {card("camera", "#FFE27A", "CCTV", "The nursery is monitored by CCTV for extra peace of mind.")}
      {card("lock", "#FFB8D1", "Coded entry", "Coded access keeps our doors secure throughout the day.")}
      {card("car", "#B5EAD1", "Free parking", "Free parking on site makes drop-off and pick-up easy.")}
    </div>
  </div>
</section>
{WAVE_OUT}

<section class="section" id="learning">
  <div class="wrap split">
    <div class="split__text">
      <p class="note">our curriculum</p>
      <h2 class="section-title">Learning through play</h2>
      <div class="prose">
        <p>We follow the Early Years Foundation Stage (EYFS), which covers seven areas of learning. Everything is taught through play, so learning feels like fun.</p>
        <p>Every child has a key person who gets to know them really well, keeps track of their needs and interests, and helps them grow in confidence and independence.</p>
      </div>
    </div>
    <div class="split__media">{photo("messy-play", "Messy play tray with coloured rice, paints and handprints", "messy play", "#CDB8FF", "#FFE27A", 2, -18)}</div>
  </div>
</section>

<section class="section section--tint" id="food">
  <div class="wrap split split--flip">
    <div class="split__text">
      <p class="note">yummy and healthy</p>
      <h2 class="section-title">Food at Duckies</h2>
      <div class="prose">
        <p>Good food gives little brains and bodies the energy to learn and play. Our chef home cooks from scratch as much as possible, using fresh ingredients with low salt and sugar.</p>
        <ul>
          <li>Breakfast is available</li>
          <li>A freshly prepared, balanced hot lunch</li>
          <li>A picnic-style tea</li>
          <li>Healthy fruit snacks every morning and afternoon</li>
          <li>Dietary requirements and allergies catered for</li>
        </ul>
        <p>On the menu you might find roast chicken dinner, Quorn chilli with garlic bread, mac and cheese, or homemade sausage rolls. You're also welcome to send a packed lunch. <a href="{{{{P}}}}fees-and-funding/#food-package">See our food package</a>.</p>
      </div>
    </div>
    <div class="split__media">{photo("kitchen", "Clean nursery kitchen where meals are freshly prepared", "made fresh", "#FFE27A", "#B5EAD1", 3, 10)}</div>
  </div>
</section>

<section class="section" id="parent-app">
  <div class="wrap split">
    <div class="split__text">
      <p class="note">never miss a moment</p>
      <h2 class="section-title">Our parent app</h2>
      <div class="prose">
        <p>Our parent app keeps you in the loop all day, with real-time updates on your child's learning, toileting, meals and activities.</p>
        <p>You can also add special moments and things you've been up to at home, so we can share in them too. It's free for Duckies families on Google Play and the App Store, and we'll help you get set up when your child starts.</p>
      </div>
    </div>
    <div class="split__media">{photo("rocket", "Space-themed corner with a toy rocket and dressing-up costumes", "blast off!", "#A8DAF5", "#FFB8D1", 1, 20)}</div>
  </div>
</section>
''' + band("Want to see it for yourself?", "Book a visit and we'll show you around the rooms, garden and soft play."))

PAGES["holiday-club/"] = ("Holiday club for ages 2 to 8 | Duckies Daycare, Barnstaple",
 "School holiday club in Barnstaple for children aged 2 to 8 at Duckies Daycare: themed activities, meals available, and free use of Let's Go Bowling downstairs.",
 page_hero("Holiday club", "for ages 2 to 8", "Holiday club",
   "School's out? We're in! Our holiday club is for children aged 2 to 8 during the school holidays, with fun, carefully planned days they'll love.",
   photo("pirate-ship-front", "Wooden pirate ship play frame with a red sail and Jolly Roger flag", "all aboard!", "#FFB8D1", "#FFE27A", 1, -14, lazy=False),
   '<a class="btn btn--yellow" href="{{P}}contact/">Book holiday club</a><a class="btn" href="{{P}}parents/#term-dates">Term dates</a>')
 + f'''
{WAVE_IN}
<section class="section section--tint">
  <div class="wrap">
    <div class="section-head section-head--center">
      <h2 class="section-title">Holidays, sorted</h2>
    </div>
    <div class="cards">
      {card("star", "#FFE27A", "Themed activities", "Carefully planned activities built around the children's interests, fun themes and the time of year.")}
      {card("apple", "#B5EAD1", "Meals if you need them", "We can provide meals, or you're welcome to pack their lunch.")}
      {card("sun", "#FFB8D1", "Bowling included", "Children get free use of Let's Go Bowling, right downstairs from us.")}
    </div>
  </div>
</section>
{WAVE_OUT}

<section class="section">
  <div class="wrap">
    <div class="section-head section-head--center">
      <p class="note">so much to do</p>
      <h2 class="section-title">Plenty to explore</h2>
    </div>
    {gallery([("caterpillar-tunnel", "Bright caterpillar play tunnel"),
              ("soft-play-slide", "Soft play slide and ball pool"),
              ("garden-deck", "Outdoor deck with ride-on toys"),
              ("big-room", "Large playroom with ride-on caterpillar")])}
  </div>
</section>
''' + band("Book their holiday fun", "Places can fill up quickly. Get in touch to check dates and book.", ("Book holiday club", "contact/")))

FEES_T1 = [("Full day", "£105.00", "£80.00", "£70.00"), ("Morning, 8am – 1pm", "£52.50", "£40.00", "£35.00"),
           ("Afternoon, 1pm – 6pm", "£52.50", "£40.00", "£35.00"), ("School session, 9am – 3pm", "£63.00", "£48.00", "£42.00")]
FEES_T2 = [("Full day", "£115.00", "£90.00", "£80.00"), ("Morning", "£58.75", "£46.25", "£40.50"),
           ("Afternoon", "£57.75", "£45.25", "£39.50"), ("School session", "£70.00", "£55.00", "£49.00")]
def fee_table(caption, rows):
    body = "\n".join(f'<tr><td>{r[0]}</td><td class="num">{r[1]}</td><td class="num">{r[2]}</td><td class="num">{r[3]}</td></tr>' for r in rows)
    return f'''<div class="table-wrap"><table class="data-table">
      <caption>{caption}</caption>
      <thead><tr><th scope="col">Session</th><th scope="col" class="num">0 – 2 years</th><th scope="col" class="num">2 – 3 years</th><th scope="col" class="num">3 – 4 years</th></tr></thead>
      <tbody>{body}</tbody>
    </table></div>'''

PAGES["fees-and-funding/"] = ("Fees and funding | Duckies Daycare, Barnstaple",
 "Duckies Daycare fees for 2026: day and session prices by age, all-inclusive packages, Government-funded hours (15/30 term time or 11/22 stretched), food and hygiene packs.",
 page_hero("Fees &amp; funding", "no hidden extras", "Fees &amp; funding",
   "We want to be clear and transparent about our prices, so there are no hidden extras. Here are our 2026 fees, plus how funded hours work.",
   photo("craft-table", "Craft table and colourful learning displays", "", "#A8DAF5", "#FFE27A", 2, 8, lazy=False),
   '<a class="btn btn--yellow" href="{{P}}files/duckies-fee-list-2026.pdf" download>Download our fee list (PDF)</a>')
 + f'''
<section class="section" style="padding-top: 8px">
  <div class="wrap">
    <div class="section-head">
      <h2 class="section-title">Our prices</h2>
      <p class="section-lead">Prices per session, by your child's age. You can bring your own food and nappies, or add our food package or hygiene pack.</p>
    </div>
    {fee_table("Standard sessions", FEES_T1)}
    {fee_table("All-inclusive sessions (all food and hygiene pack included)", FEES_T2)}
    <p class="small-print">Sibling discount: 10% off, credited to the first child.</p>
  </div>
</section>

{WAVE_IN}
<section class="section section--tint" id="funding">
  <div class="wrap split">
    <div class="split__text">
      <p class="note">early years entitlement</p>
      <h2 class="section-title">Government-funded hours</h2>
      <div class="prose">
        <p>We offer funded hours term time only, or stretched across the year.</p>
        <ul>
          <li><strong>Term time:</strong> 15 or 30 hours a week</li>
          <li><strong>All year round (stretched):</strong> 11 or 22 hours a week</li>
        </ul>
        <p>Your invoice clearly shows your funded hours, plus any extra hours or items like food. You can split your funding with another setting, as long as it's no more than your weekly total across both. Just let us know where else your child goes.</p>
      </div>
    </div>
    <div class="split__media">{photo("playroom-corner", "Playroom corner with shelves, play mat and wall displays", "", "#B5EAD1", "#FFB8D1", 3, -10)}</div>
  </div>
</section>
{WAVE_OUT}

<section class="section" id="food-package">
  <div class="wrap">
    <div class="section-head">
      <h2 class="section-title">Food package and hygiene pack</h2>
      <p class="section-lead">Add these on if you'd like, or send your own. Please label anything you pack.</p>
    </div>
    <div class="table-wrap"><table class="data-table">
      <caption>Food package</caption>
      <thead><tr><th scope="col">Session</th><th scope="col">What's included</th><th scope="col" class="num">Cost</th></tr></thead>
      <tbody>
        <tr><td>Morning</td><td>Breakfast, healthy snack, hot lunch and dessert</td><td class="num">£5.00</td></tr>
        <tr><td>Afternoon</td><td>Healthy snack, tea and dessert</td><td class="num">£4.00</td></tr>
        <tr><td>Full day</td><td>Breakfast, 2 snacks, dinner and dessert, tea and dessert</td><td class="num">£9.00</td></tr>
      </tbody>
    </table></div>
    <div class="table-wrap"><table class="data-table">
      <caption>Hygiene pack</caption>
      <thead><tr><th scope="col">Age</th><th scope="col">What's included</th><th scope="col" class="num">Half day</th><th scope="col" class="num">Full day</th></tr></thead>
      <tbody>
        <tr><td>2 years</td><td>Nappies, wet wipes, suncream, Sudocrem, plus paracetamol if required</td><td class="num">£1.25</td><td class="num">£2.50</td></tr>
        <tr><td>3 years</td><td>Wet wipes, suncream, Sudocrem, plus paracetamol if required</td><td class="num">50p</td><td class="num">£1.00</td></tr>
      </tbody>
    </table></div>
    <p class="small-print">If your 3 year old still needs nappies, the 2 years price applies.</p>
  </div>
</section>

<section class="section section--tint">
  <div class="wrap">
    <div class="section-head section-head--center">
      <h2 class="section-title">Good to know</h2>
    </div>
    <div class="cards">
      {card("star", "#FFE27A", "Securing a place", "A £50 holding fee secures your place, refunded on your invoice after one month. The first month's fees are paid before your child starts.")}
      {card("clock", "#FFB8D1", "Paying fees", "Fees are paid monthly in advance by standing order, before the 1st of the month. Payments after the 4th have a £25 late charge.")}
      {card("sun", "#B5EAD1", "Holidays", "Give us a month's notice of holidays by email and get 50% off paid sessions, for up to 3 weeks a year.")}
      {card("heart", "#A8DAF5", "Absences", "Please call us if your child can't come in. Sessions missed through sickness aren't refunded.")}
      {card("doc", "#CDB8FF", "Giving notice", "One month's notice in writing is needed to reduce hours or leave Duckies.")}
      {card("download", "#FFE2D3", "The full details", 'Everything, including late collection charges, is in our <a href="{{P}}files/duckies-fee-list-2026.pdf" download>2026 fee list (PDF)</a>.')}
    </div>
  </div>
</section>
''' + band("Questions about fees or funding?", "Give us a ring or drop us an email and we'll happily talk you through it.", ("Get in touch", "contact/"), ("Call 07534 347346", "tel:+447534347346")))

POLICIES = [("Absent Child Policy", "absent-child-policy"), ("Animals in the Nursery Policy", "animals-in-nursery-policy"),
 ("Artificial Intelligence (AI) Policy", "artificial-intelligence-policy"), ("Attendance Policy", "attendance-policy"),
 ("CCTV Policy", "cctv-policy"), ("Complaints and Compliments Policy", "complaints-and-compliments-policy"),
 ("Digital Devices, AI and Data Protection Policy", "digital-devices-ai-and-data-protection-policy"),
 ("Food Safety Policy", "food-safety-policy"), ("Headlice Policy", "headlice-policy"), ("Medication Policy", "medication-policy"),
 ("Online Safety Policy", "online-safety-policy"), ("Safeguarding and Child Protection Policy", "safeguarding-and-child-protection-policy"),
 ("Safe Sleep Policy", "safe-sleep-policy"), ("Screen Time Policy", "screen-time-policy"), ("Sickness Policy", "sickness-policy"),
 ("Weaning Policy", "weaning-policy"), ("Whistleblowing Policy", "whistleblowing-policy")]
def policy_items():
    out = []
    for title, f in POLICIES:
        size = (ROOT / "files" / "policies" / f"{f}.docx").stat().st_size // 1024
        out.append(f'<li><a href="{{{{P}}}}files/policies/{f}.docx" download>{icon("doc")}<span>{title}</span><span class="meta">Word, {size} KB</span></a></li>')
    out.append(f'<li class="no-file"><span>{icon("doc")}Mobile Phone Policy: ask us for a copy</span></li>')
    return "\n        ".join(out)

PAGES["parents/"] = ("For parents: term dates and policies | Duckies Daycare",
 "Information for Duckies Daycare parents: 2026 to 2027 term dates for term-time children, closures, our parent app and all our policies and procedures to download.",
 page_hero("Parents", "handy info", "For parents",
   "Term dates, closures and all of our policies in one place. If you can't find what you need, just ask us.",
   "", '<a class="btn btn--yellow" href="#term-dates">Term dates</a><a class="btn" href="#policies">Policies</a>')
 + f'''
<section class="section" id="term-dates" style="padding-top: 8px">
  <div class="wrap">
    <div class="section-head">
      <h2 class="section-title">Term dates 2026 – 2027</h2>
      <p class="section-lead">For children who attend term time only.</p>
    </div>
    <div class="terms">
      <div class="term" style="--c: #FFE27A"><h3>Autumn term</h3><dl>
        <div><dt>Term starts</dt><dd>Monday 7 September 2026</dd></div>
        <div><dt>Half term</dt><dd>Monday 26 to Friday 30 October 2026</dd></div>
        <div><dt>Term ends</dt><dd>Friday 18 December 2026</dd></div></dl></div>
      <div class="term" style="--c: #A8DAF5"><h3>Spring term</h3><dl>
        <div><dt>Term starts</dt><dd>Monday 4 January 2027</dd></div>
        <div><dt>Half term</dt><dd>Monday 15 to Friday 19 February 2027</dd></div>
        <div><dt>Term ends</dt><dd>Thursday 25 March 2027</dd></div></dl></div>
      <div class="term" style="--c: #B5EAD1"><h3>Summer term</h3><dl>
        <div><dt>Term starts</dt><dd>Monday 12 April 2027</dd></div>
        <div><dt>Half term</dt><dd>Monday 31 May to Friday 4 June 2027</dd></div>
        <div><dt>Term ends</dt><dd>Friday 16 July 2027</dd></div></dl></div>
    </div>
    <p class="small-print"><strong>Closures:</strong> we're closed on bank holidays. For year-round children, we're closed over Christmas from Thursday 24 December 2026 to Monday 4 January 2027.</p>
  </div>
</section>

{WAVE_IN}
<section class="section section--tint" id="policies">
  <div class="wrap">
    <div class="section-head">
      <h2 class="section-title">Policies &amp; procedures</h2>
      <p class="section-lead">Download any of our policies below. They open in Word, Pages or Google Docs.</p>
    </div>
    <ul class="policy-list">
        {policy_items()}
    </ul>
  </div>
</section>
{WAVE_OUT}

<section class="section">
  <div class="wrap">
    <div class="cards">
      {card("phone", "#CDB8FF", "Parent app", 'Real-time updates on your child\'s day. <a href="{{P}}a-day-at-duckies/#parent-app">How it works</a>')}
      {card("doc", "#FFE27A", "Fees and funding", 'Our 2026 prices and funded hours. <a href="{{P}}fees-and-funding/">See fees</a>')}
      {card("shield", "#B5EAD1", "Ofsted report", 'We\'re rated Good. <a href="https://reports.ofsted.gov.uk/provider/16/2603373" target="_blank" rel="noopener">Read our report</a>')}
    </div>
  </div>
</section>
''')

PAGES["careers/"] = ("Careers | Work at Duckies Daycare, Barnstaple",
 "Work at Duckies Daycare in Barnstaple. We're always happy to hear from caring early years practitioners and apprentices who'd love to join our friendly team.",
 page_hero("Careers", "join the flock", "Careers at Duckies",
   "We're always happy to hear from kind, caring people who love working with little ones. If that sounds like you, we'd love to hear from you.",
   photo("big-room", "Large playroom with a ride-on caterpillar and play areas", "", "#B5EAD1", "#FFE27A", 1, 10, lazy=False),
   '<a class="btn btn--yellow" href="mailto:duckiespreschool@gmail.com?subject=Working%20at%20Duckies">Email us your CV</a>')
 + f'''
{WAVE_IN}
<section class="section section--tint">
  <div class="wrap">
    <div class="section-head section-head--center">
      <h2 class="section-title">Why work with us?</h2>
    </div>
    <div class="cards">
      {card("people", "#FFE27A", "A friendly team", "Join a close-knit team with more than 60 years of early years experience between us.")}
      {card("star", "#FFB8D1", "Room to grow", "We support apprentices working towards their Level 3, alongside experienced practitioners.")}
      {card("heart", "#B5EAD1", "Happy children", "A bright, well-equipped setting with soft play, a garden and plenty of space to play.")}
    </div>
  </div>
</section>
{WAVE_OUT}

<section class="section">
  <div class="wrap prose" style="margin-inline: auto; text-align: center">
    <h2 class="section-title">How to apply</h2>
    <p>We don't have any specific roles advertised right now, but we always welcome applications. Send your CV and a few lines about yourself to <a href="mailto:duckiespreschool@gmail.com?subject=Working%20at%20Duckies">duckiespreschool@gmail.com</a>, and we'll be in touch.</p>
  </div>
</section>
''')

PAGES["contact/"] = ("Contact us and book a visit | Duckies Daycare, Barnstaple",
 "Book a visit to Duckies Daycare on Braunton Road, Barnstaple. Call 07534 347346 or email duckiespreschool@gmail.com. Open Monday to Friday, 8am to 6pm, 51 weeks a year.",
 page_hero("Contact", "pop in and say hello", "Come and see us",
   "The best way to get a feel for Duckies is a visit. Pop your details in and we'll be in touch to arrange a time that suits you.")
 + f'''
<section class="contact" style="padding-top: 0">
  <div class="wrap" style="position: relative">
    <div class="contact__info">
      {CONTACT_LIST}
      <p class="small-print" style="margin-top: 18px">Nursery Manager: Miss Kara Lewis. We're closed on bank holidays and for one week over Christmas and New Year.</p>
    </div>
    {CONTACT_FORM.replace("__FORMNAME__", "Contact page — Book a visit")}
  </div>
</section>
''')

PRIVACY = (ROOT / "_build" / "privacy.txt").read_text() if (ROOT / "_build" / "privacy.txt").exists() else ""
def legal_html(txt):
    out = []; ul = False
    lines = [l.strip() for l in txt.splitlines()]
    for l in lines[2:]:  # skip the page title and date line (shown in the header)
        if not l:
            continue
        if l.startswith("- "):
            if not ul: out.append("<ul>"); ul = True
            out.append(f"<li>{html.escape(l[2:].rstrip(';').rstrip())}</li>")
            continue
        if ul: out.append("</ul>"); ul = False
        if l.endswith("?") and len(l) < 90:
            out.append(f"<h2>{html.escape(l)}</h2>")
        else:
            out.append(f"<p>{html.escape(l)}</p>")
    if ul: out.append("</ul>")
    return "\n".join(out)

PAGES["privacy/"] = ("Privacy policy | Duckies Daycare",
 "How Duckies Daycare collects, uses and protects personal information.",
 page_hero("Privacy", "the small print", "Privacy policy", "Our website data protection privacy statement, last updated January 2020.")
 + f'''
<section class="section legal" style="padding-top: 0">
  <div class="wrap prose">
{legal_html(PRIVACY)}
    <h2>Our website contact form</h2>
    <p>When you send us a message through the form on this website, the details you enter are sent to us by email using a service called Web3Forms. We only use them to reply to you.</p>
  </div>
</section>
''')

PAGES["cookies/"] = ("Cookie policy | Duckies Daycare",
 "How the Duckies Daycare website uses cookies.",
 page_hero("Cookies", "the small print", "Cookie policy", "A quick note about cookies on this website.")
 + '''
<section class="section legal" style="padding-top: 0">
  <div class="wrap prose">
    <p>Cookies are small files that websites can save on your device.</p>
    <p>This website doesn't use any cookies, and it doesn't use tracking or advertising tools. That's why you won't see a cookie banner.</p>
    <p>Our pages load fonts from Google Fonts. When they load, your browser connects to Google, which can see your IP address, but no cookies are set.</p>
    <p>If you follow a link to another website, such as Facebook or Google Maps, that website has its own cookie policy.</p>
    <p>Any questions? Email us at <a href="mailto:duckiespreschool@gmail.com">duckiespreschool@gmail.com</a>.</p>
  </div>
</section>
''')

# ---------------------------------------------------------------- write
def write(slug, html_text):
    out = ROOT / slug / "index.html" if slug else ROOT / "index.html"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(html_text)

home_body = (ROOT / "_build" / "pages" / "home.html").read_text()
write("", layout("", "Duckies Daycare | Nursery &amp; Pre-School in Barnstaple, North Devon",
      "Duckies is an Ofsted Good daycare and nursery in Barnstaple for children aged 3 months to 5 years, plus a holiday club for ages 2 to 8. Open 51 weeks a year, 8am to 6pm. Government funding accepted.",
      home_body))
for slug, (title, desc, body) in PAGES.items():
    write(slug, layout(slug, title, desc, body))

# sitemap
urls = [""] + list(PAGES.keys())
sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + \
     "".join(f"  <url><loc>{SITE}/{u}</loc><lastmod>2026-12-15</lastmod></url>\n" for u in urls) + "</urlset>\n"
(ROOT / "sitemap.xml").write_text(sm)

# old Squarespace addresses -> new pages (keeps Google rankings and old links working)
(ROOT / "_redirects").write_text("""/about-1 /about/ 301
/facilities /a-day-at-duckies/#rooms 301
/curriculum /a-day-at-duckies/#learning 301
/nutritian /a-day-at-duckies/#food 301
/parent-app /a-day-at-duckies/#parent-app 301
/fees /fees-and-funding/ 301
/gallery /about/#gallery 301
/reviews /about/#reviews 301
/policies-procedures /parents/#policies 301
/term-dates /parents/#term-dates 301
/privacy-policy /privacy/ 301
/new-page-1 /cookies/ 301
/our-partners / 301
/cart / 301
/s/Fee-list-2026.pdf /files/duckies-fee-list-2026.pdf 301
""")
print("built", len(urls), "pages")

# ---------------------------------------------------------------- homepage-only preview
# HOMEPAGE_ONLY = True hides the inner pages: the homepage links to its own sections,
# and deploy.sh leaves the inner page folders out of the repo. Set False to launch them.
HOMEPAGE_ONLY = True
if HOMEPAGE_ONLY:
    s = (ROOT / "index.html").read_text()
    R = [
     ('<a href="about/">About us</a>\n      <a href="a-day-at-duckies/">A day at Duckies</a>\n      <a href="holiday-club/">Holiday club</a>\n      <a href="fees-and-funding/">Fees &amp; funding</a>\n      <a href="parents/">Parents</a>',
      '<a href="#about">About us</a>\n      <a href="#days">A day at Duckies</a>\n      <a href="#team">Our team</a>\n      <a href="#holiday">Holiday club</a>\n      <a href="#fees">Fees &amp; funding</a>'),
     ('href="a-day-at-duckies/" style="--c: #FFE27A', 'href="#days" style="--c: #FFE27A'),
     ('href="holiday-club/" style="--c: #FFB8D1', 'href="#holiday" style="--c: #FFB8D1'),
     ('href="fees-and-funding/" style="--c: #A8DAF5', 'href="#fees" style="--c: #A8DAF5'),
     ('href="parents/" style="--c: #CDB8FF; --m: var(--splat-1); --tilt: 2deg"><h3>Parents</h3><p>Term dates &amp; info</p>',
      'href="#team" style="--c: #CDB8FF; --m: var(--splat-1); --tilt: 2deg"><h3>Our team</h3><p>Meet the flock</p>'),
     ('<a class="text-link" href="about/">More about us →</a>', ''),
     ('<a class="text-link" href="a-day-at-duckies/">See a day at Duckies →</a>', ''),
     ('<p class="team__more">Fancy joining the flock? <a href="careers/">Careers at Duckies →</a></p>', ''),
     ('<a class="btn" href="holiday-club/">About holiday club</a><a href="parents/#term-dates"><strong>See term dates</strong></a>',
      '<a class="btn" href="#contact">Ask about holiday club</a>'),
     ('<p style="text-align: center; margin-top: 28px"><a class="text-link" href="about/#reviews">Read more reviews →</a></p>', ''),
     ('<a class="btn btn--yellow" href="fees-and-funding/">See our fees</a>', '<a class="btn btn--yellow" href="#contact">Ask about fees</a>'),
     ('href="contact/"', 'href="#contact"'),
    ]
    for a, b in R:
        assert a in s, a[:60]
        s = s.replace(a, b)
    s = re.sub(r'<nav class="footer__col" aria-label="For parents">.*?</nav>\s*<nav class="footer__col" aria-label="About Duckies">.*?</nav>',
        '''<nav class="footer__col" aria-label="Explore">
      <h2>Explore</h2>
      <a href="#about">About us</a>
      <a href="#days">A day at Duckies</a>
      <a href="#holiday">Holiday club</a>
      <a href="#fees">Fees &amp; funding</a>
    </nav>
    <nav class="footer__col" aria-label="Get in touch">
      <h2>Get in touch</h2>
      <a href="tel:+447534347346">07534 347346</a>
      <a href="mailto:duckiespreschool@gmail.com">Email us</a>
      <a href="#contact">Book a visit</a>
    </nav>''', s, flags=re.S)
    s = re.sub(r'\s*<nav aria-label="Legal">.*?</nav>', '', s, flags=re.S)
    (ROOT / "index.html").write_text(s)
    (ROOT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n  <url><loc>{SITE}/</loc><lastmod>2026-12-15</lastmod></url>\n</urlset>\n')
    (ROOT / "_redirects").write_text("/about-1 / 302\n/facilities / 302\n/curriculum / 302\n/nutritian / 302\n/parent-app / 302\n/fees / 302\n/gallery / 302\n/reviews / 302\n/policies-procedures / 302\n/term-dates / 302\n/holiday-club / 302\n/careers / 302\n/contact / 302\n")
    print("homepage-only mode")
