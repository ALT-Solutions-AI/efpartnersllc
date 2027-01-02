"""Build the noindex EF Partners site in dist/ for Vercel and local previews."""

from html import escape
from pathlib import Path
from shutil import copytree, ignore_patterns
import json
import re
from textwrap import indent
from hashlib import sha256

from careers import render_careers

from content import CAREER_PHOTOS, LEADERS, CAREER_OVERVIEW, TEAM_PHOTOS, TEAM_VOICES
from content import PLAN_PAGES, PLAN_TOPICS, PREMIUM_QUESTIONS, CAREER_QUESTIONS, FIELD_WORK
from content import ADDRESS, AGENTS, COMPANY, EMAIL, OFFICE, PHONE, PLANS, QUESTIONS, SPOTLIGHTS, TEAM, TESTIMONIALS, VALUES

OUTPUT = Path(__file__).parent / "dist"
PRODUCTS = {entry['slug']: key for key, entry in PLAN_PAGES.items()}
OFFICE_PORTRAITS = {TEAM[slug].get("photo", slug): slug for slug in OFFICE}
NAV = {
    "": "Home", "careers": "Careers", "our-team": "Our Team",
    "what-we-do": "What We Do", "agentspotlight": "Agent Spotlight",
}
LOGO = f'<img class="wordmark" src="@/assets/executive.png" alt="{COMPANY}" width="680" height="191">'
CONTACT = f"""
    <address>
      <a href="tel:+15129375135">{PHONE}</a>
      <a href="mailto:{EMAIL}">{EMAIL}</a>
      <span>3571 Far West Blvd #3135<br>Austin, TX 78731</span>
    </address>"""

# Original line artwork for the four plan shortcuts.
SYMBOLS = {
    "accident": """
        <rect x="4" y="13" width="40" height="29" rx="5"/>
        <path d="M16 13V9a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v4M9 14v27m30-27v27"/>
        <path class="tint" d="M21 20h6v5h5v5h-5v5h-6v-5h-5v-5h5z"/>""",
    "cancer": """
        <path d="M15 10c3-7 15-7 18 0l2 7c2 7-8 17-20 28l-6-6c8-7 22-21 24-29"/>
        <path d="M33 15c-4-4-14-4-18 0M24 37l9 8 6-6-10-10M19 29c-4-5-7-9-6-13l2-6c1 3 5 9 9 13"/>""",
    "heart": """
        <path d="M7 26C-3 9 15 1 24 13 34 0 51 10 41 26c-4 6-10 11-17 16-5-3-10-7-14-12"/>
        <path d="M3 25h12l4-8 6 15 5-12 3 5h12"/>""",
    "hospital": """
        <path d="M13 42V6h22v36M3 42h42M5 42V18h8m22 0h8v24M21 42v-9h6v9"/>
        <path class="tint" d="M22 11h4v4h4v4h-4v4h-4v-4h-4v-4h4z"/>
        <path d="M18 28h4m4 0h4M9 24v2m0 4v2m30-8v2m0 4v2"/>""",
}


# Offset fills for the homepage and Compare Plans. The original outlines render above them.
PLAN_FILLS = {
    "accident": "M9 13H39Q44 13 44 18V37Q44 42 39 42H9Q4 42 4 37V18Q4 13 9 13Z",
    "cancer": "M15 10c3-7 15-7 18 0l2 7c1 4-2 8-6 12l10 10-6 6-9-8-9 8-6-6 10-10c-4-5-7-9-6-13Z M18 13Q24 9 30 13Q28 18 24 23Q20 18 18 13Z",
    "heart": "M7 26C-3 9 15 1 24 13 34 0 51 10 41 26c-4 6-10 11-17 16-5-3-10-7-14-12Z",
    "hospital": "M5 42V18H13V6H35V18H43V42Z",
}


def icon(key, *, warm_tan=False):
    fill = (f'<path fill="#e2d3b6" stroke="none" fill-rule="evenodd" transform="translate(-3.5 3)" d="{PLAN_FILLS[key]}"/>'
            if warm_tan else "")
    return f'<svg class="plan-icon" viewBox="0 0 48 48" aria-hidden="true">{fill}{SYMBOLS[key]}</svg>'


def photo(key, alt, *, eager=False, css="", soften=False):
    if key in OFFICE_PORTRAITS:
        css = f"{css} staff-portrait {OFFICE_PORTRAITS[key]}-photo".strip()
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    decode = "auto" if eager else "async"
    attributes = 'style="filter:url(#portrait-denoise)"' if soften else f'class="{css}"'
    return f'<img {attributes} src="@/assets/{key}.webp" alt="{escape(alt)}" {loading} decoding="{decode}">'


def link(slug, label, css="button"):
    return f'<a class="{css}" href="@/{slug}">{label}</a>'


def social_links():
    return """
            <div class="socials">
              <a href="https://www.facebook.com/executivefinancialpartnersllc" aria-label="Facebook">
                <svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">
                  <path d="M14 22v-9h3l.5-3.5H14V7.4c0-1 .4-1.9 2-1.9h1.8V2.3c-.7-.12-1.9-.3-3-.3-3 0-5 1.9-5 5.2v2.3H6.5V13h3.3v9Z"/>
                </svg>
              </a>
              <a href="https://www.instagram.com/executivefinancialpartners/" aria-label="Instagram">
                <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8">
                  <rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.6" cy="6.6" r=".6" fill="currentColor"/>
                </svg>
              </a>
              <a href="https://www.linkedin.com/company/executivefinancial/" aria-label="LinkedIn">
                <svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">
                  <circle cx="4.6" cy="4.6" r="2.2"/>
                  <path d="M2.6 8.4h4v13h-4zM9.4 8.4h3.8v1.8a4.5 4.5 0 0 1 4-2.1c4.1 0 4.8 2.6 4.8 6v7.3h-4v-6.5c0-1.6 0-3.5-2.2-3.5s-2.5 1.7-2.5 3.4v6.6H9.4z"/>
                </svg>
              </a>
            </div>"""


def header(slug):
    current = "our-team" if slug in TEAM else "careers" if slug == "career-overview" else slug
    if slug in PRODUCTS or slug == "return-of-premium":
        current = "what-we-do"
    join_href = "#join" if slug == "careers" else "@/careers/#join"
    # Trace the border at the original wordmark's coordinates in the masthead only.
    brand = f"""
        <a href="@/" class="brand brand-intro">
          {LOGO}
          <svg class="brand-outline" viewBox="0 0 680 191" aria-hidden="true" focusable="false">
            <path d="M7.5 131.5V7.5H672.5" pathLength="1"/>
            <path d="M672.5 7.5v124H7.5" pathLength="1"/>
          </svg>
        </a>"""
    links = []
    for target, title in NAV.items():
        active = ' aria-current="page"' if target == current else ''
        href = f"@/{target}/" if target else "@/"
        links.append(f'<a href="{href}"{active}>{title}</a>')
    return f"""
    <a class="skip" href="#main">Skip to content</a>
    <header class="masthead dark" id="top">
      <div class="wrap mast-inner">
        {brand}
        <nav aria-label="Main" id="navigation">
          {''.join(links)}
          <a class="mobile-only" href="@/#testimonials">Testimonials</a>
          <div class="mobile-only">{social_links()}</div>
          <a class="mobile-only" href="{join_href}">Join Executive</a>
          <a href="https://www.efpartnersllc.com/agents">Agent Resources</a>
        </nav>
        <div class="header-actions">
          <a class="button contact-link" href="{join_href}">Join Executive</a>
          {social_links()}
        </div>
        <button class="menu-toggle" aria-controls="navigation" aria-expanded="false"><span>Menu</span><i></i></button>
      </div>
    </header>"""


def footer(slug):
    details = '<p>Austin, Texas</p>' if slug == "contact" else CONTACT
    products = "".join(link(PLAN_PAGES[k]["slug"] + "/", v["label"], "") for k, v in PLANS.items())
    return f"""
    <footer>
      <div class="wrap">
        <div class="foot-grid">
          <div class="foot-brand">
            <a href="@/" class="brand">{LOGO}</a>{details}
            {social_links()}
          </div>
          <nav aria-label="Company">
            <h2>Company</h2>
            {link('our-team/', 'Our Team', '')}
            {link('careers/', 'Careers', '')}{link('agentspotlight/', 'Agent Spotlight', '')}
            {link('our-team/#office-staff', 'Operations Staff', '')}
          </nav>
          <nav aria-label="Coverage"><h2>Coverage</h2>{products}{link('return-of-premium/', 'Return of Premium', '')}</nav>
          <nav aria-label="Resources">
            <h2>Resources</h2>
            {link('what-we-do/#plans', 'Compare Plans', '')}{link('what-we-do/#questions', 'Coverage Questions', '')}
            {link('#testimonials', 'Testimonials', '')}
            {link("contact/", 'Get in Touch', '')}
            <a href="https://www.efpartnersllc.com/agents">Agent Resources</a>
          </nav>
        </div>
        <div class="foot-base">
          <small>© 2026 {COMPANY} LLC</small>
        </div>
      </div>
    </footer>"""


CONTACT_LAYOUT = '''  <style>
    /* Keep the sunrise above the heading as the bridge crops to the contact panel. */
    @media (min-width: 721px) {
      #contact .contact-landscape { object-position: 43% 21%; }
      #contact::after { mask-image: linear-gradient(#0002 20%, #000d 29%, #000b 82%); }
    }
    @media (max-width: 720px) {
      #contact .contact-landscape { height: 484px; top: -64px; object-position: 36% top; }
      #contact::after {
        height: 420px;
        background: linear-gradient(#11110f11, #11110f22 9%, #11110fa6 19%, #141613a6 74%, #21221f);
      }
    }
  </style>
'''


def page_assets(slug):
    if slug == 'careers':
        return ['careers.css', '../word-rise.css', 'careers.js', '../word-rise.js']
    if slug == 'what-we-do':
        return ['premium-player.css', 'premium-player.js', 'compare.css', 'compare.js',
                '../word-rise.css', '../word-rise.js']
    if slug == 'return-of-premium':
        return ['../what-we-do/premium-player.css', '../what-we-do/premium-player.js',
                '../word-rise.css', '../word-rise.js']
    if slug in PRODUCTS:
        return ['../what-we-do/compare.css', '../plan-pages.css', '../what-we-do/compare.js']
    if slug == 'agentspotlight':
        return ['intro.css', '../word-rise.css', '../word-rise.js']
    return []


def asset_tag(slug, path):
    version = sha256((OUTPUT / slug / path).read_bytes()).hexdigest()[:12]
    url = f"{path}?v={version}"
    if path.endswith('.css'):
        return f'  <link rel="stylesheet" href="{url}">'
    if slug == 'agentspotlight':
        return f'  <script src="{url}" defer></script>'
    return f'  <script defer src="{url}"></script>'


def page(slug, title, description, content, share_image, kind="WebPage"):
    root = "../" if slug else "./"
    directory = OUTPUT / slug
    directory.mkdir(parents=True, exist_ok=True)
    full_title = f"{title} | {COMPANY}"
    agency = {
        "@type": "InsuranceAgency", "@id": "@/#agency", "name": COMPANY,
        "legalName": f"{COMPANY} LLC", "email": EMAIL, "telephone": "+1-512-937-5135",
        "url": "@/", "logo": "@/assets/executive.png",
        "address": {"@type": "PostalAddress", "streetAddress": "3571 Far West Blvd #3135",
                    "addressLocality": "Austin", "addressRegion": "TX", "postalCode": "78731",
                    "addressCountry": "US"},
    }
    webpage = {"@type": kind, "name": title, "description": description,
               "publisher": {"@id": "@/#agency"}}
    if slug in TEAM:
        person = TEAM[slug]
        webpage["mainEntity"] = {"@type": "Person", "name": person["name"], "jobTitle": person["role"],
                                 "worksFor": {"@id": "@/#agency"}}
    path = f"@/{slug}/" if slug else "@/"
    webpage.update({"@id": path + "#page", "url": path, "image": f"@/assets/{share_image}.webp"})
    def service(key):
        url = f"@/{PLAN_PAGES[key]['slug']}/"
        return {"@type": "Service", "@id": url + "#service", "name": PLAN_PAGES[key]["title"],
                "url": url, "provider": {"@id": "@/#agency"}}

    if slug in ("", "what-we-do"):
        webpage["about"] = [service(key) for key in PLANS]
    if slug in PRODUCTS:
        webpage["mainEntity"] = service(PRODUCTS[slug])
    faq = {"what-we-do": QUESTIONS, "return-of-premium": PREMIUM_QUESTIONS,
           "careers": CAREER_QUESTIONS}.get(slug)
    if slug in PRODUCTS:
        faq = PLAN_PAGES[PRODUCTS[slug]]["questions"]
    if faq:
        webpage["hasPart"] = [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq
        ]
    data = {"@context": "https://schema.org", "@graph": [agency, webpage]}
    includes = [asset_tag(slug, path) for path in page_assets(slug)]
    includes.insert(2 if slug == 'agentspotlight' else 0, '  <script src="@/site.js" defer></script>')
    head_assets = "\n".join(includes)
    doc = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex,nofollow">
  <title>{escape(full_title)}</title>
  <meta name="description" content="{escape(description)}">
  <meta property="og:title" content="{escape(full_title)}">
  <meta property="og:description" content="{escape(description)}">
  <meta property="og:type" content="website">
  <meta property="og:image" content="@/assets/{share_image}.webp">
  <meta property="og:site_name" content="{COMPANY}">
  <link rel="icon" href="@/assets/favicon.svg" type="image/svg+xml">
  <link rel="preload" href="@/assets/archivo-wide.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="@/assets/dm.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="@/style.css{'?v=2509ea3dcf28' if slug == 'agentspotlight' else ''}">
{CONTACT_LAYOUT if slug == 'contact' else ''}  <noscript><style>
    .menu-toggle, .playback, .agent-controls, .step-buttons {{ display:none }}
    .quotes figure + figure, .agent-panel + .agent-panel {{ margin-top:3rem }}
    @media (max-width:960px) {{
      :root {{ --mast-height:0px }}
      .masthead {{ position:relative }}
      .mast-inner {{ display:block; padding-block:1rem }}
      .mast-inner nav {{ display:block; position:static; max-height:none; padding:0; box-shadow:none }}
      .contact-link {{ display:none }}
    }}
  </style></noscript>
  <script type="application/ld+json">{json.dumps(data, ensure_ascii=False)}</script>
{head_assets}
</head>
<body class="{slug or 'home'}">
  {header(slug)}
  <main id="main">{content}</main>
  {footer(slug)}
</body>
</html>
"""
    (directory / "index.html").write_text(doc.replace("@/", root), encoding="utf-8")


def plan_links():
    # Draw the square independently so all four existing plan icons stay intact.
    frame = """
      <svg class="plan-outline" viewBox="0 0 80 80" aria-hidden="true" focusable="false">
        <path d="M0 80V0H80"/>
        <path d="M80 0V80H0"/>
      </svg>"""
    links = "".join(f"""
        <a href="@/{PLAN_PAGES[key]['slug']}/">
          <span class="plan-frame">{frame}{icon(key, warm_tan=True)}</span>
          <span class="plan-title">{plan["label"]}</span>
          <span class="plan-example">{plan["example"]}</span>
          <span class="text-link">View plan</span>
        </a>""" for key, plan in PLANS.items())
    return f"""
    <section class="wrap benefits" id="coverage">
      <div class="chapter"><h2>Supplemental insurance</h2>{link('what-we-do/#plans','Compare Plans','text-link')}</div>
      <nav class="plan-row" aria-label="Explore coverage">{links}</nav>
    </section>"""


def purpose():
    values = "".join(f'<article><h3>{name}</h3><p>{body}</p></article>' for name, body in VALUES)
    return f"""
    <section class="purpose section">
      {photo('oaks', '', css='oak-image')}
      <div class="wrap">
        <div class="purpose-copy">
          <h2>Our mission</h2>
          <blockquote>“Creating financial independence through serving our clients with products that protect assets and livelihoods during accidents and illness.”</blockquote>
        </div>
        <div class="values">{values}</div>
      </div>
    </section>"""


def person_photo(slug, person):
    return person.get("photo") or person.get("placeholder") or slug


def steps(subject, count):
    if count < 2:
        return ""
    return '<div class="step-buttons">' + "".join(
        f'<button type="button" data-step="{step}" aria-label="{label} {subject}">'
        '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.65" aria-hidden="true">'
        '<path d="M4 12h16m-7-7 7 7-7 7"/></svg></button>'
        for label,step in (("Previous",-1),("Next",1))
    ) + '</div>'


def featured_agents():
    panels = []
    for slug in AGENTS:
        person = TEAM[slug]
        first = person['name'].split()[0]
        panels.append(f"""
        <article class="agent-panel" data-panel="{slug}">
          <div class="agent-image">{photo(person_photo(slug, person), person['name'])}</div>
          <div class="agent-copy">
            <h3>{person['intro']}</h3>
            <blockquote>“{SPOTLIGHTS[slug]}”</blockquote>
            <p><span class="agent-name">{person['name']}</span> · <span class="agent-role">{person['role']}</span></p>
            {link(slug + '/', 'Read ' + first + '’s Story', 'text-link')}
          </div>
        </article>""")
    if not panels:
        return ""
    return f"""
    <section id="meet-agents" class="featured career-why" aria-labelledby="career-why" aria-roledescription="carousel" data-switcher data-cycle="8000">
      <div class="wrap">
        <div class="chapter">
          <h2 id="career-why">Why Executive?</h2>
          <div class="agent-controls">{steps("agent story",len(panels))}</div>
        </div>
        <div class="agent-stage" data-stage aria-live="off" aria-atomic="true">{''.join(panels)}</div>
      </div>
    </section>"""


def team_quotes():
    notes = []
    for i, (key, quote) in enumerate(TEAM_VOICES.items()):
        person = TEAM[key]
        image, title = TEAM_PHOTOS[i % len(TEAM_PHOTOS)]
        scene = photo(image, title)
        if image == "home-team-event":
            scene = f"""<picture>
            <source type="image/avif" srcset="@/assets/{image}.avif 752w, @/assets/{image}-large.avif 1548w"
                    sizes="auto, (max-width: 720px) 88vw, min(46.3vw, 770px)">
            {scene}
          </picture>"""
        notes.append(f"""
        <figure data-panel="{key}">
          <div class="scene">{scene}</div>
          <figcaption>{photo(person_photo(key,person),"")}
            <div><p>“{quote}”</p><p class="attribution">{link(key+'/',person['name'],'inline agent-name')} · <span class="agent-role">{person['role']}</span></p></div>
          </figcaption>
        </figure>""")
    return f"""
      <div class="career-team" role="region" aria-label="From the team" aria-roledescription="carousel" data-switcher data-cycle="7000">
        <div class="voice-stage" data-stage aria-atomic="true">{''.join(notes)}</div>
        {steps('team quote',len(notes))}
      </div>"""


PORTRAIT_FILTER = '''<!-- Blend away small variations in tone while retaining high-contrast detail. -->
<svg width="0" height="0" aria-hidden="true" focusable="false" style="position:absolute">
  <defs>
    <filter id="portrait-denoise" x="0" y="0" width="100%" height="100%" color-interpolation-filters="sRGB">
      <feGaussianBlur stdDeviation="0.7" edgeMode="duplicate" result="soft"/>
      <feBlend in="SourceGraphic" in2="soft" mode="difference"/>
      <feColorMatrix values="0 0 0 0 0
                             0 0 0 0 0
                             0 0 0 0 0
                            -1.5 -3 -.5 .52 0" result="lowContrast"/>
      <feComposite in="soft" in2="lowContrast" operator="in"/>
      <feComposite in2="SourceGraphic" operator="over"/>
    </filter>
  </defs>
</svg>'''
SOFTEN_PORTRAITS = {"chandlar-ifft", "kait-schwan"}


def team_preview():
    members = {**LEADERS, **{key: TEAM[key] for key in OFFICE}}
    items = []
    for key, person in members.items():
        if person.get("placeholder"):
            continue
        path = key + "/" if key in TEAM else "our-team/#" + key
        items.append(f"""
          <a class="preview-person" href="@/{path}" data-panel="{key}">
            <div>{photo(person_photo(key, person),'', soften=key in SOFTEN_PORTRAITS)}</div>
            <h3>{person['name']}</h3><p>{person['role']}</p>
          </a>""")
    return f"""
    <section class="wrap featured team-preview" id="meet-agents" aria-labelledby="preview-title" aria-roledescription="carousel" data-switcher data-cycle="12000">
      <div class="chapter">
        <h2 id="preview-title">Meet our team</h2>
        <div class="team-navigation">
          {link("our-team/", "View Full Team", "text-link")}
          {steps('team member',len(items))}
        </div>
      </div>
{indent(PORTRAIT_FILTER, "      ")}
      <div class="agent-stage preview-strip" data-stage aria-atomic="true">{''.join(items)}</div>
    </section>"""


def founder_intro():
    return f"""
    <section class="wrap split section home-founder">
      <div class="founder-images">
        {photo("austin-nice", "Austin Nice, founder of Executive Financial Partners")}
        {photo("austin", "Austin wakesurfing on Lake Travis")}
      </div>
      <div class="copy">
        <h2>Meet our founder</h2>
        <p>Austin Nice started out in sales. In 2019, he founded Executive Financial Partners in Austin, Texas. Today, one of his favorite parts of the job is watching agents become leaders.</p>
        <blockquote>“I truly love serving our clients with a product that actually helps people.”</blockquote>
        {link("austin/", "Read Austin’s Story", "text-link")}
      </div>
    </section>"""


def quote_section():
    panels = []
    controls = []
    for i, (person, state, quote) in enumerate(TESTIMONIALS):
        panels.append(f"""
          <figure data-panel="quote-{i}" id="quote-{i}">
            <blockquote>“{quote}”</blockquote>
            <figcaption>{person}<span>{state}</span></figcaption>
          </figure>""")
        controls.append(f'<button type="button" data-show="quote-{i}" aria-controls="quote-{i}" aria-label="Read the story from {person} in {state}"></button>')
    return f"""
    <section class="quotes" id="testimonials" aria-labelledby="quote-heading" aria-roledescription="carousel" data-switcher data-cycle>
      {photo("pennybacker", "", css="lake-backdrop")}
      <div class="wrap quote-layout">
        <h2 id="quote-heading">Client <em>testimonials</em></h2>
        <div class="playback">
          <div class="quote-controls">{''.join(controls)}</div>
        </div>
        <div class="quote-stage" aria-live="off" aria-atomic="true">{''.join(panels)}</div>
      </div>
    </section>"""


def questions(entries, reveal=False):
    if reveal:
        return '<div class="questions">' + "".join(
            f'<details><summary><span data-rise>{title}</span></summary><p data-rise="answer">{answer}</p></details>'
            for title, answer in entries
        ) + '</div>'
    return '<div class="questions">' + "".join(
        f'<details><summary>{title}</summary><p>{answer}</p></details>'
        for title, answer in entries
    ) + '</div>'


def home():
    return f"""
    <div class="home-opening">
      <section class="hero" aria-labelledby="home-heading">
        <div class="hero-film">
          <picture aria-hidden="true">
            <source media="(max-width: 479px), (max-width: 720px) and (min-height: 601px)" srcset="@/assets/austin-small.webp">
            {photo("austin-hero", "", eager=True)}
          </picture>
          <video id="austin-film" muted loop playsinline preload="none" aria-hidden="true"
                 data-wide="@/assets/austin-hero.mp4" data-small="@/assets/austin-small.mp4"></video>
        </div>
        <div class="wrap hero-inner">
          <h1 id="home-heading"><span>Protection</span> <span>for the life</span> <span>you’ve built.</span></h1>
          {link('return-of-premium/', '<span>with return of premium</span>', 'hero-premium')}
          <div class="hero-links">
            <a href="#coverage" class="text-link">Our coverage</a>
            {link('careers/', 'Explore Careers', 'button white')}
          </div>
        </div>
      </section>
      <section class="intro" id="about" aria-labelledby="agency-heading">
        <div class="wrap agency-band">
          <h2 id="agency-heading">{COMPANY}</h2>
          <p>Our independent agency in Austin, Texas, offers supplemental insurance to families and business owners. Since 2019, we’ve helped agents build careers serving those families.</p>
        </div>
      </section>
    </div>
    {plan_links()}
    <section class="career-feature" aria-labelledby="career-heading">
      <div class="wrap split">
        <div class="copy">
          <h2 id="career-heading">Build a career.<br><em>Leave a legacy.</em></h2>
          <p>Cienna Arrieta coached athletes before joining Executive. Detlynd Snow came to us with a business degree. Today, they help families figure out how they’d cover the mortgage or pay for childcare if an injury kept a parent home for six weeks.</p>
          <div class="actions">{link('careers/', 'Explore Careers')}{link('agentspotlight/', 'Read Agent Stories', 'text-link')}</div>
        </div>
        {team_quotes()}
      </div>
    </section>
    {purpose()}
    {founder_intro()}
    {team_preview()}
    {quote_section()}
    <section class="career-close" id="contact" aria-labelledby="closing-title">
      {photo("team/6323", "The Executive team together outside the stadium", css="stadium-photo")}
      <div class="closing-copy">
        <h2 id="closing-title">Learn more about<br>a career with us.</h2>
        <p>Meet the team, see a day in the field, and tell us where you would like to work.</p>
        <div class="actions">{link("careers/", "Explore Careers", "button white")}{link("agentspotlight/", "Read agent stories", "text-link")}</div>
      </div>
    </section>"""


def story_video(media, poster, title):
    """An optional story is playable only when both local assets are present."""
    if not media or not all(media.get(k) for k in ("video", "captions")):
        return ""
    assets = Path(__file__).parent / "static" / "assets"
    if media.get('poster') and (assets / (media['poster'] + '.webp')).is_file():
        poster = media['poster']
    movie, captions = media["video"], media["captions"]
    if not all((assets / name).is_file() for name in (movie, captions)):
        return ""
    return f"""
        <video class="bio-video" controls playsinline preload="none" aria-label="{escape(title)}"
               poster="@/assets/{poster}.webp" src="@/assets/{escape(movie)}">
          <track default kind="captions" src="@/assets/{escape(captions)}" srclang="en" label="English">
        </video>"""


def career_gallery():
    panels = []
    total = len(CAREER_PHOTOS)
    for index, (key, alt, focus) in enumerate(CAREER_PHOTOS):
        image = photo("team/" + key, alt, eager=index == 0)
        if key == "5960":
            image = image.replace("@/assets/team/5960.webp", "media/5960-team.webp")
        panels.append(f'<div data-panel="{key}" style="--focus:{focus}%" role="group" aria-roledescription="slide" '
                      f'aria-label="{index + 1} of {total}">{image}</div>')
    return f"""
    <section class="wrap gallery" aria-label="Life at Executive" data-switcher data-cycle="5000">
      <div class="split career-lead">
        <div class="copy">
          <h1>Build a career.<br><em>Leave a legacy.</em></h1>
          <p>Every conversation is an opportunity to make a difference. As an outside sales agent at EFP, you’ll help families work through a practical question. If one paycheck stopped, how would they cover the bills?</p>
          <div class="actions">{link('careers/#join', 'Join Executive')}{link('agentspotlight/', 'Read Agent Stories', 'text-link')}</div>
        </div>
        <div class="gallery-frame" role="group" aria-roledescription="carousel" aria-label="Team photos">
          <div class="gallery-stage" data-stage aria-atomic="true">{''.join(panels)}</div>
          <div class="gallery-tools">
            {steps("team photo", total)}
            <label class="gallery-progress">
              <span data-current aria-hidden="true">01</span>
              <input type="range" min="1" max="{total}" value="1" aria-label="Choose a team photo">
              <span aria-hidden="true">{total:02}</span>
            </label>
            <button type="button" data-rotation aria-label="Pause slideshow" hidden>
              <svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">
                <path class="pause" d="M5 4h5v16H5zm9 0h5v16h-5z"/><path class="play" d="M6 3l14 9L6 21z"/>
              </svg>
            </button>
            <button type="button" data-expand aria-label="View full photo" aria-haspopup="dialog" hidden>
              <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M9 4H4v5m11-5h5v5M4 15v5h5m6 0h5v-5"/>
              </svg>
            </button>
          </div>
        </div>
      </div>
      <dialog class="full-photo" aria-label="Full team photo">
        <form method="dialog"><button aria-label="Close photo" autofocus>×</button></form>
      </dialog>
    </section>"""


def careers():
    join = f"""<section class="get-in-touch" id="join" aria-labelledby="join-title">
      {photo("austin-evening", "", css="contact-landscape")}
      <div class="wrap contact-layout">
        <div class="contact-info">
          <h2 id="join-title">Join our team</h2>
          <p>What would you like to bring from your last job into your next one? Tell us where you’d like to work and what you want to learn about the role.</p>
          <p>You can reach our team at <a class="inline" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
        </div>
        <div class="contact-form">{form(career=True)}</div>
      </div>
    </section>"""
    return render_careers(career_gallery().strip(), featured_agents().strip(), join)


def people_grid(keys):
    items = []
    for slug in keys:
        person = TEAM[slug]
        items.append(f"""
        <a href="@/{slug}/" class="person">
          <div>{photo(person.get('photo', slug), '')}</div>
          <h3>{person['name']}</h3><p>{person['role']}</p>
          <span class="person-story">{person['intro']}</span>
        </a>""")
    return f'<div class="people-grid">{"".join(items)}</div>'


def office_staff():
    return f"""
    <section class="roster staff-directory" id="office-staff">
      <h2>Operations Staff</h2>{people_grid(OFFICE)}
    </section>"""


def leader_photo(key, person):
    if person.get("placeholder"):
        initials = "".join(word[0] for word in person["name"].split())
        return f'<span class="initials" aria-hidden="true">{initials}</span>'
    return photo(person_photo(key, person), "")


def leader_directory():
    rows = []
    for key, person in LEADERS.items():
        since = f'<p class="leader-since">Since {person["since"]}</p>' if person.get("since") else ""
        filter_attr = ' style="filter:url(#portrait-denoise)"' if key in SOFTEN_PORTRAITS else ''
        rows.append(f"""
        <li id="{key}">
          <div class="directory-photo"{filter_attr}>{leader_photo(key, person)}</div>
          <h3>{person["name"]}</h3><p class="leader-role">{person["role"]}</p>{since}
        </li>""")
    return f'<ul class="directory">{"".join(rows)}</ul>'


def leader_grid():
    cards = []
    for slug in AGENTS:
        person = TEAM[slug]
        name = person["name"]
        background = person.get("background")
        prior = f'<dl class="leader-background"><dt>Background</dt><dd>{escape(background)}</dd></dl>' if background else ""
        film = ""
        player = story_video(person, person_photo(slug, person), name + "’s story")
        if player:
            film = f'<dialog id="watch-{slug}" aria-label="{escape(name)}’s story"><form method="dialog"><button aria-label="Close film" autofocus>×</button></form>{player}{link(slug+"/", "Read my story", "text-link")}</dialog>'
        tab = f"""
        <div class="story-link">
          <a class="button story-tab" href="@/{slug}/" aria-label="My Story, {escape(name)}" {"data-film=watch-"+slug if film else ""}>
            <span class="story-prompt" aria-hidden="true">Click Here!<svg viewBox="0 0 32 18" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round"><path d="M2 16Q8 4 29 5M23 1l6 4-6 5"/></svg></span>
            My Story
          </a>
        </div>"""
        cards.append(f"""
          <article class="leader-card" id="{slug}">
            <div class="leader-media">{leader_photo(slug, person)}</div>
            {tab}
            <div class="leader-details">
              <h2>{name}</h2>
              <p class="leader-role">{person["role"]}</p>
              {prior}
            </div>
            {film}
          </article>""")
    return f'<div class="leader-grid">{"".join(cards)}</div>'


def team():
    return f"""
    <div class="wrap">
      <section class="section split founder team-lead">
        <div class="copy">
          <h1>Our <em>team</em></h1>
          <blockquote>“One of the best aspects of the career is watching people break down their own belief barriers and grow and develop into the best versions of themselves.”</blockquote>
          <p class="role"><span class="agent-name">Austin Nice</span>, <span class="agent-role">Founder</span></p>
          {link('austin/', 'Read Austin’s Story', 'text-link')}
        </div>
        <div class="portrait">{photo('austin-nice', 'Austin Nice', eager=True)}</div>
      </section>
      <section class="roster" id="team-leaders">
        <div class="chapter"><h2>Team leaders</h2>{link('agentspotlight/', 'Agent Spotlight', 'text-link')}</div>
{indent(PORTRAIT_FILTER, "        ")}
        {leader_directory()}
      </section>
      {office_staff()}
    </div>"""


def profile_copy(slug, paragraphs):
    parts = []
    in_history = False
    for text in paragraphs:
        attr = ''
        if slug == "austin":
            if text.startswith("Austin Nice got his start"):
                attr = ' id="company-history"'
                in_history = True
            for agent in AGENTS:
                name = TEAM[agent]["name"]
                text = text.replace(name, link(agent + "/", name, "inline"))
        prefix = "\n        " if parts and in_history else ""
        parts.append(f"{prefix}<p{attr}>{text}</p>")
    return "".join(parts)


def profile(slug, person):
    # Optional authorized film and captions, added together when the agent supplies them.
    film = story_video(person, person_photo(slug, person), person['name'] + "’s story")
    lake_photo = (
        '<img class="lake-shot" src="@/assets/austin.webp" alt="Austin wakesurfing on the lake" '
        'width="780" height="1040" loading="lazy" decoding="async">'
    ) if slug == "austin" else ""
    identity = f"""<h1>{person['name']}</h1>
        <p class="role">{person['role']}</p>\n        """
    return f"""
    <article class="wrap profile section">
      <div class="profile-photos">
        {identity if slug == 'austin' else ''}<div class="profile-shot">{photo(person_photo(slug, person), '' if person.get('placeholder') else person['name'], eager=True)}</div>
        {lake_photo}
      </div>
      <div>
        {'' if slug == 'austin' else identity}<h2 class="profile-intro">{person["intro"]}</h2>
        {film}
        {profile_copy(slug, person['bio'])}
        <div class="actions">{link("our-team/", "Our Team")}{link("careers/", "Explore Careers", "text-link")}</div>
      </div>
    </article>"""


def spotlight():
    summary = "".join(
        f'<p>{link(key + "/", person["name"], "inline agent-name")}<br>{person["intro"]}</p>'
        for key, person in LEADERS.items() if key in AGENTS
    )
    return f"""
    <section class="stories">
      <div class="wrap spotlight-intro">
        <div class="spotlight-heading">
          <h1>Agent Spotlight</h1>
          <p class="spotlight-line">Real Stories. Real People. Real Impact.</p>
        </div>
        <img class="spotlight-photo" src="@/assets/awards.webp" alt="Executive team members at the 2026 Globe Life Annual Awards in Las Vegas" width="750" height="560" fetchpriority="high">
        <div class="spotlight-text">
          <p class="spotlight-copy" data-rise>Before coming to Executive, our professionals came from all walks of life: the corporate world, teachers, trades, first responders, musicians, and everything in between. These are their stories of purpose, passion, and transformation.</p>
          <button type="button" class="button preview-open" aria-haspopup="dialog" aria-controls="team-film" hidden>Meet the agents</button>
        </div>
        <dialog id="team-film" aria-labelledby="team-film-title">
          <form method="dialog"><button aria-label="Close preview" autofocus>×</button></form>
          <h2 id="team-film-title">Meet the Executive team</h2>{summary}
        </dialog>
      </div>
      <div class="stories-roster" id="agent-stories"><div class="wrap">{leader_grid()}</div></div>
    </section>"""


def premium_feature(destination="@/return-of-premium/"):
    return f"""\n      <div class="premium-feature" role="region" aria-label="Return of Premium">
        <div class="ep-video" id="field-film">
          <video playsinline controls preload="none" aria-label="Austin delivering Return of Premium checks"
                 poster="@/assets/return-of-premium.webp" src="@/careers/media/efp-testimonial-16x9.mp4">
            <track default kind="captions" src="@/assets/field-visit.vtt" srclang="en" label="English">
          </video>
          <button type="button" class="ep-cc" aria-label="Closed captions" aria-pressed="true" hidden><span>CC</span></button>
          <button type="button" class="ep-video-start" aria-label="Play Return of Premium with Austin Nice" hidden>
            <img src="@/assets/return-of-premium.webp" alt="" fetchpriority="high" decoding="auto">
            <span><b>Return of Premium</b><i><svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 3L17 10L5 17Z"/></svg></i></span>
          </button>
        </div>
        <a class="text-link" href="{destination}">How Return of Premium Works</a>
        <p class="film-note">Return of Premium varies by state.</p>
      </div>"""


def plan_icon(key, draw=False):
    symbol = icon(key, warm_tan=True).replace("\n", "\n  ")
    if draw:
        symbol = symbol.replace('class="plan-icon"', 'class="plan-icon drawing"')
        symbol = re.sub(r'<(path|rect) ', r'<\1 pathLength="1" ', symbol)
    return symbol


def coverage():
    plans = []
    for key, plan in PLANS.items():
        opened = " open" if not plans else ""
        plans.append(f"""          <details id="{key}" class="plan-detail" name="compare"{opened}>
            <summary>{plan_icon(key)}<span>{plan['label']}</span><small>{plan['example']}</small></summary>
            <div class="plan-content">
              <div><h3>{plan['question']}</h3><p>{plan['copy']}</p>
                <div class="actions"><a class="text-link" href="@/{PLAN_PAGES[key]['slug']}/">View Plan</a>
                  <a class="text-link" href="@/contact/?plan={key}">Ask About This Plan</a></div>
              </div>
            </div>
          </details>""")
    panels = "\n".join(plans)
    return f"""
    <section class="wrap split section coverage-intro">
      <div class="copy">
        <h1>How supplemental insurance <em>works</em></h1>
        <p>Health insurance helps pay doctors and hospitals. Our supplemental policies pay benefits directly to you for covered accidents and illnesses.</p>
        <p>You decide how to use the money, whether it’s for a high deductible, uncovered medical expenses or lost income.</p>
        <div class="actions">{link('what-we-do/#plans', 'Explore Plans')}{link("contact/?plan=coverage", "Talk With an Agent", "text-link")}</div>
      </div>
      {premium_feature()}
    </section>
    <section class="pale" id="plans">
      <div class="wrap section plans">
        <div class="plan-intro">
          <h2>Compare plans</h2>
          <p class="fine">Coverage, exclusions and benefits depend on the policy. An agent can review the terms and availability with you.</p>
        </div>
        <div class="plan-panels">
{panels}
        </div>
      </div>
    </section>
    <section class="wrap split section answers" id="questions">
      <div class="copy"><h2>Coverage questions</h2>
        <p><a class="inline" href="@/return-of-premium/">How Return of Premium Works</a></p>
      </div>
      {questions(QUESTIONS, reveal=True)}
      <svg class="coverage-mark" viewBox="0 0 430 132" fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">
        <g>
          <path d="M96 12H4V120H96"/>
          <path d="M96 16H8V116H96"/>
          <path d="M96 20H12V112H96"/>
          <path d="M96 24H16V108H96"/>
          <path d="M96 28H20V104H96"/>
          <path d="M20 58H87 M20 62H87 M20 66H87 M20 70H87 M20 74H87"/>
        </g>
        <g>
          <path d="M127 120V12H216"/>
          <path d="M131 120V16H216"/>
          <path d="M135 120V20H216"/>
          <path d="M139 120V24H216"/>
          <path d="M143 120V28H216"/>
          <path d="M143 58H207 M143 62H207 M143 66H207 M143 70H207 M143 74H207"/>
        </g>
        <g>
          <path d="M247 120V12H303C350 12 350 74 303 74H263"/>
          <path d="M251 120V16H303C344 16 344 70 303 70H263"/>
          <path d="M255 120V20H303C338 20 338 66 303 66H263"/>
          <path d="M259 120V24H303C332 24 332 62 303 62H263"/>
          <path d="M263 120V28H303C326 28 326 58 303 58H263"/>
        </g>
        <path class="coverage-pulse" d="M303 74H343L352 64 362 83 375 43 387 99 396 74H427"/>
      </svg>
    </section>"""


TOPIC_ART = {
    "calendar": '<svg class="topic-art" viewBox="0 0 120 96" aria-hidden="true"><rect x="8" y="17" width="86" height="69" rx="6" class="base"/><path d="M8 37h86M26 9v15m50-15v15"/><path d="M24 51h5m10 0h5m10 0h5M24 65h5m10 0h5m10 0h5" stroke-width="4"/><g class="accent"><circle cx="87" cy="66" r="23"/><path d="M87 52v15l10 5"/></g></svg>',
    "policy": '<svg class="topic-art" viewBox="0 0 120 96" aria-hidden="true"><path class="base" d="M16 9h51l17 17v59H16z"/><path d="M67 9v18h17M30 28h20M30 41h36M30 54h18M30 67h15"/><g class="accent"><path d="M83 32q14 10 27 11v13q0 21-27 34Q56 77 56 56V43q13-1 27-11z"/><path d="m71 59 9 9 16-18"/></g></svg>',
    "receipt": '<svg class="topic-art" viewBox="0 0 120 96" aria-hidden="true"><path class="base" d="M17 9l8 5 8-5 8 5 8-5 8 5 8-5 8 5 8-5v76l-8-5-8 5-8-5-8 5-8-5-8 5-8-5-8 5Z"/><path d="M30 29h38M30 42h16m13 0h9M30 55h16M30 67h14"/><g class="accent"><circle cx="84" cy="63" r="26"/><path d="M92 53c-10-8-22 3-12 8l8 3c12 5-2 17-13 8m9-25v31"/></g></svg>',
    "care": '<svg class="topic-art" viewBox="0 0 120 96" aria-hidden="true"><rect class="base" x="8" y="24" width="91" height="60" rx="8"/><path d="M39 24v-9q0-5 6-5h17q6 0 6 5v9M24 24v60m59-60v60"/><g class="accent"><path d="M76 39h14v14h14v14H90v14H76V67H62V53h14Z"/></g></svg>',
    "travel": '<svg class="topic-art" viewBox="0 0 120 96" aria-hidden="true"><path class="base" d="m10 28 30-11 30 11 34-11v58L70 86 40 75 10 86z"/><path d="M40 17v58M70 50v36M20 69q1-23 25-18t36 14" stroke-dasharray="4 6"/><g class="accent"><path d="M82 64Q60 40 60 27a22 22 0 0 1 44 0q0 13-22 37z"/><circle cx="82" cy="27" r="8"/></g></svg>',
    "recovery": '<svg class="topic-art" viewBox="0 0 120 96" aria-hidden="true"><path class="base" d="M19 43v41h69V43L54 14z"/><path d="m8 49 46-40 46 40M35 84V55h18v29"/><g class="accent"><path d="M85 55c-16-17-38 5 0 33 38-28 16-50 0-33Z"/></g></svg>',
    "hospital": '<svg class="topic-art" viewBox="0 0 120 96" aria-hidden="true"><path class="base" d="M12 56h95v21H12zM44 56V36h45q18 0 18 20z"/><path d="M12 22v65m95-27v27"/><circle cx="29" cy="43" r="9"/><g class="accent"><path d="M74 7h13v12h12v13H87v12H74V32H62V19h12Z"/></g></svg>',
}
PLAN_ARROW = '<svg class="plan-arrow" viewBox="0 0 32 20" width="32" height="20" fill="none" stroke="currentColor" stroke-width="1.7" aria-hidden="true"><path d="M1 10h29m-9-9 9 9-9 9"/></svg>'


def product_page(key):
    plan, detail = PLANS[key], PLAN_PAGES[key]
    answers = [(plan["question"], detail["scenario"]), *detail["questions"]]
    rows = []
    for (label, caption, art), (title, answer) in zip(PLAN_TOPICS[key], answers):
        opened = " open" if not rows else ""
        rows.append(f"""
        <details class="plan-detail" name="questions"{opened}>
          <summary><span>{label}</span><small>{caption}</small>
            {TOPIC_ART[art]}
          </summary>
          <div class="plan-content"><h2>{title}</h2>
            <p>{answer}</p>
          </div>
        </details>""")
    related = "".join(f"""
        <a href="@/{item['slug']}/">
          {plan_icon(k)}
          <span>{PLANS[k]['label']}</span>{PLAN_ARROW}
        </a>""" for k, item in PLAN_PAGES.items() if k != key)
    return f"""
    <section class="wrap section product plan-lead">
      {plan_icon(key, draw=True)}
      <div class="copy">
        <h1>{detail['title']}</h1>
        <p>{detail['lead']}</p>
        <div class="actions">{link('contact/?plan=' + key, 'Ask About This Plan')}
          {link('what-we-do/#plans', 'Compare Plans', 'text-link')}</div>
      </div>
    </section>
    <section class="wrap plan-topics" aria-label="Plan questions">
      <div class="plan-panels">{''.join(rows)}
      </div>
      <div class="plan-note">
          <p class="fine">Benefits, exclusions and availability depend on your policy and location.</p>
          <a class="text-link" href="@/return-of-premium/">How Return of Premium Works</a>
      </div>
    </section>
    <nav class="wrap more-plans" aria-label="Other coverage">
      <h2>Other plans</h2>
      <div class="plan-routes">{related}
      </div>
    </nav>
  """


def film_series(clips, label, fallback_poster):
    """Keep approved sequences complete. Selecting another film is always manual."""
    panels = []
    for index, clip in enumerate(clips):
        title = clip.get("title") or label
        player = story_video(clip, fallback_poster, title)
        if not player:
            return ""
        panels.append(f'<figure data-panel="clip-{index}">{player}<figcaption>{escape(title)}</figcaption></figure>')
    if not panels:
        return ""
    return f"""
      <div class="film-series" role="region" aria-label="{label}" data-switcher>
        <div data-stage>{''.join(panels)}</div>
        {steps("video", len(panels))}
      </div>"""


def career_overview():
    # Direct entry only. No unpublished interview content or scheduling links.
    media = film_series(CAREER_OVERVIEW, "Career overview", "team-event") or f"""
      <div class="scene event">{photo("team-event", "The Executive team at a Globe Life event", eager=True)}</div>"""
    return f"""
    <section class="wrap split section career-lead">
      <div class="copy">
        <h1>Career overview</h1>
        <p>Our sales agents meet with families to learn which expenses matter most to them, explain how supplemental insurance works and help them compare plans.</p>
        <div class="actions">{link('careers/#join', 'Join Executive')}{link('careers/', 'Explore Careers', 'text-link')}</div>
      </div>
      {media}
    </section>
    <section class="pale">
      <div class="wrap section split answers field-day">
        <div class="copy"><h2>A day in the field</h2>
          <p>Imagine a parent who needs six weeks off work after an injury. The family has a mortgage and two children in day care.</p>
          {link('agentspotlight/', 'Read Agent Stories', 'text-link')}
        </div>
        {questions(FIELD_WORK)}
      </div>
    </section>"""


def premium_page():
    return f"""
    <section class="wrap split section product">
      <div class="copy">
        <h1>What is return of premium?</h1>
        <p>Some policies let you receive eligible premiums back at the end of a specified term, less any claims paid. The amount and timing depend on the policy you choose.</p>
        {link('contact/?plan=premium', 'Ask About Return of Premium')}
      </div>
      {premium_feature("#policy-questions")}
    </section>
    <section class="pale" id="policy-questions"><div class="wrap section split answers">
      <div class="copy"><h2>What to check in your policy</h2>{link('what-we-do/#plans', 'Compare Plans', 'text-link')}</div>
      {questions(PREMIUM_QUESTIONS, reveal=True)}
    </div></section>"""


def form(career=False):
    extra = '<label>City and state<input required name="location" autocomplete="address-level2" maxlength="90"></label>'
    message = "What interests you about working with us?"
    if not career:
        options = "".join(f'<option value="{key}">{plan["label"]} coverage</option>' for key, plan in PLANS.items())
        extra = f"""<label>Topic<select name="topic"><option value="general">General inquiry</option>
            <option value="coverage">Insurance coverage</option><option value="careers">Career opportunities</option>
            <option value="policy">Existing policy</option>
            <optgroup label="Coverage options">{options}<option value="premium">Return of premium</option></optgroup></select></label>
            <label hidden class="career-location">City and state<input name="location" autocomplete="address-level2" maxlength="90" disabled></label>"""
        message = "Message"
    return f"""
    <form method="dialog" class="inquiry" aria-label="{'Career' if career else 'Contact'} inquiry">
      <div class="fields">
        <label>First name<input name="first" autocomplete="given-name" required maxlength="60" pattern=".*\\S.*"></label>
        <label>Last name<input name="last" autocomplete="family-name" required maxlength="60" pattern=".*\\S.*"></label>
        <label class="full">Email address<input name="email" autocomplete="email" required type="email" maxlength="150"></label>
        <div class="full">{extra}</div>
        <label class="full"><span class="message-label">{message}</span><textarea name="message" required rows="4" maxlength="1500"></textarea></label>
      </div>
      <p class="fine">Preview only. Please omit health and policy details.</p>
      <button class="button" type="submit" disabled>Preview Inquiry</button>
      <noscript>Enable JavaScript to review the form.</noscript>
      <div class="review" tabindex="-1" hidden>
        <h3>Inquiry preview</h3><dl></dl>
        <p>This is a preview. Nothing has been sent.</p>
        <div class="actions">
          <button type="button" class="button" data-edit>Edit Inquiry</button>
          <button type="button" class="text-link" data-clear>Clear Form</button>
        </div>
      </div>
    </form>"""


def contact():
    return f"""
    <section class="get-in-touch" id="contact" aria-labelledby="contact-title">
      {photo("pennybacker-overlook", "", css="contact-landscape", eager=True)}
      <div class="wrap contact-layout">
        <div class="contact-info">
          <h1 id="contact-title">Get in touch</h1>
          <p>Considering coverage or a career with us? Talk with our team in Austin.</p>
          <address>
            <a href="tel:+15129375135">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M7.5 3H4.8A1.8 1.8 0 0 0 3 5a18.2 18.2 0 0 0 16 16 1.8 1.8 0 0 0 2-1.8v-2.7c0-.8-.52-1.45-1.28-1.65l-3.15-.85a1.8 1.8 0 0 0-1.8.49l-1.15 1.15a15.4 15.4 0 0 1-5.26-5.26l1.15-1.15a1.8 1.8 0 0 0 .49-1.8l-.85-3.15A1.68 1.68 0 0 0 7.5 3Z"/></svg>
              {PHONE}
            </a>
            <a href="mailto:{EMAIL}">
              <svg viewBox="0 0 24 24" aria-hidden="true"><rect x="2" y="4.5" width="20" height="15" rx="2.25"/><path d="m3 6 9 7 9-7"/></svg>
              {EMAIL}
            </a>
            <a href="https://www.google.com/maps/search/?api=1&amp;query=3571+Far+West+Blvd+%233135%2C+Austin%2C+TX+78731">
              <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M20 10c0 5.3-8 12-8 12S4 15.3 4 10a8 8 0 0 1 16 0Z"/><circle cx="12" cy="10" r="2.8"/></svg>
              <span>3571 Far West Blvd #3135<br>Austin, TX 78731</span>
            </a>
          </address>
        </div>
        <div class="contact-form">
          <h2>How can we help?</h2>
          {form()}
        </div>
      </div>
    </section>"""


if __name__ == "__main__":
    copytree(Path(__file__).parent / "static", OUTPUT, dirs_exist_ok=True,
             ignore=ignore_patterns("carlea.webp", "christian.webp", "craig.webp", "kirstin.webp",
                                    ".DS_Store", "__pycache__", "*.pyc"))
    page("", "Supplemental Insurance & Careers in Austin, TX",
         "Explore a sales career with Executive Financial Partners in Austin, TX. Meet the team and compare supplemental insurance plans for your family.", home(), "austin-hero")
    # Bookmarks for the former story now open the corresponding section in Austin's bio.
    (OUTPUT / "our-story").mkdir(exist_ok=True)
    (OUTPUT / "our-story" / "index.html").write_text("""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="robots" content="noindex,nofollow">
  <meta http-equiv="refresh" content="0; url=../austin/#company-history">
  <title>Austin Nice | Executive Financial Partners</title>
</head>
<body>
  <a href="../austin/#company-history">Read Austin’s Story</a>
</body>
</html>
""", encoding="utf-8")
    page("careers", "Insurance Sales Careers", "Learn what our supplemental insurance agents do, meet our founder and explore a sales career at Executive Financial Partners.", careers(), "team-event")
    page("career-overview", "Career Overview", "Explore the work of a supplemental insurance sales agent at Executive Financial Partners and connect with recruiting.", career_overview(), "team-event")
    page("our-team", "Our Team", "Meet the field leaders and operations staff who work with families and support our agents at Executive Financial Partners.", team(), "team-event", "CollectionPage")
    page("what-we-do", "Supplemental Insurance Plans", "See how accident, cancer, heart attack, stroke, intensive care and hospital coverage work alongside your primary health insurance.", coverage(), "austin-small")
    page("agentspotlight", "Agent Spotlight", "Meet the market and field directors at Executive Financial Partners and read how Cienna Arrieta and Detlynd Snow got started in insurance sales.", spotlight(), "team-event")
    page("contact", "Contact Our Team in Austin, TX", f"Contact Executive Financial Partners at {PHONE} or {EMAIL} with questions about coverage and careers. Our office is at {ADDRESS}.", contact(), "sunrise", "ContactPage")
    for key, detail in PLAN_PAGES.items():
        page(detail["slug"], detail["title"], detail["lead"], product_page(key), "austin-small")
    page("return-of-premium", "How Return of Premium Works",
         "Learn how claims, policy terms and eligibility affect return of premium on supplemental insurance. Explore questions to ask your agent.", premium_page(), "austin-small")
    for key, member in TEAM.items():
        page(key, f"{member['name']}, {member['role']}", f"Meet {member['name']} at {COMPANY}. {member['intro']}.", profile(key, member), person_photo(key, member), "ProfilePage")
    print(f"Built {9 + len(TEAM) + len(PLAN_PAGES)} static pages in {OUTPUT}")
