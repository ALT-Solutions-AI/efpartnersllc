"""Rebuild the local, noindex concept with Python 3. No packages or network needed."""

from html import escape
from pathlib import Path
from shutil import copytree, ignore_patterns
import json

from content import CAREER_FILM, LEADERS
from content import PLAN_PAGES, PREMIUM_QUESTIONS, CAREER_QUESTIONS, FIELD_WORK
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


def icon(key):
    return f'<svg class="plan-icon" viewBox="0 0 48 48" aria-hidden="true">{SYMBOLS[key]}</svg>'


def photo(key, alt, *, eager=False, css=""):
    if key in OFFICE_PORTRAITS:
        css = f"{css} staff-portrait {OFFICE_PORTRAITS[key]}-photo".strip()
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    decode = "auto" if eager else "async"
    return f'<img class="{css}" src="@/assets/{key}.webp" alt="{escape(alt)}" {loading} decoding="{decode}">'


def link(slug, label, css="button"):
    return f'<a class="{css}" href="@/{slug}">{label}</a>'


def header(slug):
    current = "our-team" if slug in TEAM else slug
    if slug in PRODUCTS or slug == "return-of-premium":
        current = "what-we-do"
    contact_href = "@/contact/" if slug else "#contact"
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
    <header class="masthead" id="top">
      <div class="wrap mast-inner">
        {brand}
        <nav aria-label="Main" id="navigation">
          {''.join(links)}
          <a class="mobile-only" href="@/#testimonials">Testimonials</a>
          <a class="mobile-only" href="@/our-story/"{' aria-current="page"' if slug == 'our-story' else ''}>Our Story</a>
          <a class="mobile-only" href="{contact_href}"{' aria-current="page"' if slug == 'contact' else ''}>Get in Touch</a>
          <a href="https://www.efpartnersllc.com/agents">Agent Resources</a>
        </nav>
        <a class="button contact-link" href="{contact_href}">Get in Touch</a>
        <button class="menu-toggle" aria-controls="navigation" aria-expanded="false"><span>Menu</span><i></i></button>
      </div>
    </header>"""


def footer(slug):
    details = '<p>Austin, Texas</p>' if slug in ("", "contact") else CONTACT
    products = "".join(link(PLAN_PAGES[k]["slug"] + "/", v["label"], "") for k, v in PLANS.items())
    contact_target = "contact/" if slug else "#contact"
    return f"""
    <footer>
      <div class="wrap">
        <div class="foot-grid">
          <div class="foot-brand">
            <a href="@/" class="brand">{LOGO}</a>{details}
            <div class="socials">
              <a href="https://www.instagram.com/executivefinancialpartners/" aria-label="Instagram">
                <svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8">
                  <rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4.2"/><circle cx="17.6" cy="6.6" r=".6" fill="currentColor"/>
                </svg>
              </a>
              <a href="https://www.facebook.com/executivefinancialpartnersllc" aria-label="Facebook">
                <svg viewBox="0 0 24 24" aria-hidden="true" fill="currentColor">
                  <path d="M14 22v-9h3l.5-3.5H14V7.4c0-1 .4-1.9 2-1.9h1.8V2.3c-.7-.12-1.9-.3-3-.3-3 0-5 1.9-5 5.2v2.3H6.5V13h3.3v9Z"/>
                </svg>
              </a>
            </div>
          </div>
          <nav aria-label="Company">
            <h2>Company</h2>
            {link('our-story/', 'Our Story', '')}{link('our-team/', 'Our Team', '')}
            {link('careers/', 'Careers', '')}{link('agentspotlight/', 'Agent Spotlight', '')}
            {link('our-team/#office-staff', 'Office Staff', '')}
          </nav>
          <nav aria-label="Coverage"><h2>Coverage</h2>{products}{link('return-of-premium/', 'Return of Premium', '')}</nav>
          <nav aria-label="Resources">
            <h2>Resources</h2>
            {link('what-we-do/#plans', 'Compare Plans', '')}{link('what-we-do/#questions', 'Coverage Questions', '')}
            {link('#testimonials', 'Testimonials', '')}
            {link(contact_target, 'Get in Touch', '')}
            <a href="https://www.efpartnersllc.com/agents">Agent Resources</a>
          </nav>
        </div>
        <div class="foot-base">
          <small>© 2026 {COMPANY} LLC</small>
          <a href="#top">Back to top</a>
        </div>
      </div>
    </footer>"""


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
    faq = {"": QUESTIONS, "what-we-do": QUESTIONS, "return-of-premium": PREMIUM_QUESTIONS,
           "careers": CAREER_QUESTIONS}.get(slug)
    if slug in PRODUCTS:
        faq = PLAN_PAGES[PRODUCTS[slug]]["questions"]
    if faq:
        webpage["hasPart"] = [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}}
            for q, a in faq
        ]
    data = {"@context": "https://schema.org", "@graph": [agency, webpage]}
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
  <link rel="preload" href="@/assets/serif.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="preload" href="@/assets/dm.woff2" as="font" type="font/woff2" crossorigin>
  <link rel="stylesheet" href="@/style.css">
  <noscript><style>
    .menu-toggle, .playback, .agent-controls {{ display:none }}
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
  <script src="@/site.js" defer></script>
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
    items = []
    for key, plan in PLANS.items():
        items.append(f"""
        <a href="@/{PLAN_PAGES[key]['slug']}/">
          <span class="plan-image">{photo(key, '')}</span>
          <span class="plan-title">{plan['label']}</span>
          <span class="plan-caption">{plan['example']}</span>
          <span class="plan-view">View plan</span>
        </a>""")
    return f"""
    <section class="wrap benefits" id="coverage">
      <div class="chapter"><h2>Supplemental insurance</h2>{link('what-we-do/#plans','Compare Plans','text-link')}</div>
      <nav class="plan-row" aria-label="Supplemental insurance plans">{''.join(items)}</nav>
      <div class="return-link"><p>What happens to your premiums if you never file a claim?</p>
        {link('return-of-premium/', 'How Return of Premium Works', 'text-link')}</div>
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


def featured_agents(*, founder_portrait=False):
    panels, tabs = [], []
    for slug in AGENTS:
        quote = SPOTLIGHTS[slug]
        person = TEAM[slug]
        image = "austin" if slug == "austin" and not founder_portrait else person_photo(slug, person)
        name = person["name"].split()[0]
        # Keep the two Hunters distinct even when only one story is available.
        shared = any(key != slug and item["name"].startswith(name + " ") for key, item in LEADERS.items())
        compact = person["name"] if shared else name
        tabs.append(f"""
            <button type="button" data-show="story-{slug}" aria-controls="story-{slug}" aria-label="{person['name']}">
              <span>{person['name']}</span><span class="compact">{compact}</span>
            </button>""")
        panels.append(f"""
        <article class="agent-panel" id="story-{slug}" data-panel="story-{slug}">
          <div class="agent-image">{photo(image, '' if person.get('placeholder') else person['name'])}</div>
          <div class="agent-copy">
            <h3>{person['intro']}</h3>
            <blockquote>“{quote}”</blockquote>
            <p>{person['name']} · {person['role']}</p>
            {link(slug + '/', 'Read ' + compact + '’s Story', 'text-link')}
          </div>
        </article>""")
    return f"""
    <section id="meet-agents" class="featured" aria-label="Agent stories" aria-roledescription="carousel" data-switcher data-cycle>
      <div class="wrap">
        <div class="chapter">
          <h2>Meet our agents</h2>
          <div class="agent-controls">{''.join(tabs)}</div>
        </div>
        <div class="agent-stage" aria-live="off" aria-atomic="true">{''.join(panels)}</div>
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


def questions(entries):
    return '<div class="questions">' + "".join(
        f'<details><summary>{title}</summary><p>{answer}</p></details>'
        for title, answer in entries
    ) + '</div>'


def home():
    return f"""
    <section class="hero" aria-labelledby="home-heading">
      <picture aria-hidden="true">
        <source media="(max-width: 720px)" srcset="@/assets/austin-small.webp">
        {photo("austin-hero", "", eager=True)}
      </picture>
      <video id="austin-film" muted loop playsinline preload="none" aria-hidden="true"
             data-wide="@/assets/austin-hero.mp4" data-small="@/assets/austin-small.mp4"></video>
      <div class="wrap hero-inner">
        <h1 id="home-heading">Protection for the<br><em>life you’ve built.</em></h1>
        <div class="hero-links">
          {link('return-of-premium/', '<span>Explore Return of Premium</span>', 'hero-premium')}
          <div class="actions">
            {link('what-we-do/', 'Explore Coverage', 'button white')}
            {link('careers/', 'Explore Careers', 'button outline')}
          </div>
        </div>
      </div>
      <button class="film-toggle paused" type="button" aria-controls="austin-film" aria-label="Play background video" hidden>
        <svg class="film-progress" viewBox="0 0 44 44" aria-hidden="true"><circle cx="22" cy="22" r="21" pathLength="1"/></svg>
        <svg viewBox="0 0 20 20" aria-hidden="true">
          <path class="pause" d="M5 4h3v12H5zM12 4h3v12h-3z"/>
          <path class="play" d="M6 3l11 7-11 7z"/>
        </svg>
      </button>
    </section>
    <p class="wrap hero-summary">Supplemental insurance for families and career opportunities for the people who help protect them.</p>
    <section class="wrap intro split" id="about">
      <h2>Executive<br>Financial Partners</h2>
      <div class="copy">
        <p>Since 2019, our independent agency in Austin, Texas, has helped families plan for the bills that keep coming when an injury or illness means time away from work.</p>
        <p>Our agents explain how supplemental insurance works alongside your health plan. If you’d like to help families make those decisions, we’d love to meet you.</p>
        <div class="actions">{link('our-story/', 'Our Story', 'text-link')}{link('our-team/', 'Meet the Team', 'text-link')}</div>
      </div>
    </section>
    {plan_links()}
    <section class="career-feature" aria-labelledby="career-heading">
      <div class="wrap split">
        <div class="copy">
          <h2 id="career-heading">Build a career.<br><em>Leave a legacy.</em></h2>
          <p>Cienna Arrieta coached athletes before she joined EFP. Detlynd Snow came to the team with a business degree. Today, both help families plan for the cost of an unexpected illness or injury.</p>
          <div class="actions">{link('careers/', 'Explore Careers')}{link('careers/#join', 'Join Our Team', 'text-link')}</div>
        </div>
        <figure class="career-team">
          <div class="scene">{photo("team-event", "Executive Financial Partners team members at a Globe Life event")}</div>
          <figcaption>
            {photo("haley", "")}
            <p><strong>{link('haley/', 'Haley B.', 'inline')}, Operations Manager</strong><br>“My favorite part about the Executive team is the lifelong friendships I’ve made.”</p>
          </figcaption>
        </figure>
      </div>
    </section>
    {purpose()}
    {featured_agents(founder_portrait=True)}
    {office_staff()}
    {quote_section()}
    <section class="wrap split section answers home-answers" aria-labelledby="coverage-questions">
      <div class="copy">
        <h2 id="coverage-questions">Questions about <em>coverage</em></h2>
        {link('#contact', 'Talk With an Agent', 'text-link')}
      </div>
      {questions(QUESTIONS)}
    </section>
    {contact(on_home=True)}"""


def company_story():
    return f"""
    <section class="wrap split section founder">
      <div class="copy">
        <h1>Our <em>story</em></h1>
        <p>Austin Nice got his start as a sales agent. In 2019, he founded Executive Financial Partners in Austin, Texas, to give others the chance to build a career helping families.</p>
        <p>One of the most rewarding parts of Austin’s job is watching agents grow into leaders. Before joining the team, {link('cienna/', 'Cienna Arrieta', 'inline')} spent two years coaching athletes at D1 Sports Performance. Today she’s a market director.</p>
        <p>{link('detlynd/', 'Detlynd Snow', 'inline')} joined in May 2023 after earning a business degree at the University of Colorado. As a field director, he wants to give others the same chance to build a career helping families.</p>
        {link('austin/', 'Meet Austin Nice', 'text-link')}
      </div>
      <div class="portrait">{photo("austin-nice", "Austin Nice, founder of Executive Financial Partners", eager=True)}</div>
    </section>
    {purpose()}"""


def story_video(media, poster, title):
    """An optional story is playable only when both local assets are present."""
    if not media or not all(media.get(k) for k in ("video", "captions")):
        return ""
    assets = Path(__file__).parent / "static" / "assets"
    movie, captions = media["video"], media["captions"]
    if not all((assets / name).is_file() for name in (movie, captions)):
        return ""
    return f"""
        <video class="bio-video" controls playsinline preload="none" aria-label="{escape(title)}"
               poster="@/assets/{poster}.webp" src="@/assets/{escape(movie)}">
          <track default kind="captions" src="@/assets/{escape(captions)}" srclang="en" label="English">
        </video>"""


def careers():
    film = story_video(CAREER_FILM, "team-event", "Careers at Executive Financial Partners")
    return f"""
    <section class="wrap split section career-lead">
      <div class="copy">
        <h1>Build a career.<br><em>Leave a legacy.</em></h1>
        <p>Every conversation is an opportunity to make a difference. As an outside sales agent at EFP, you’ll help families work through a practical question. If one paycheck stopped, how would they cover the bills?</p>
        <div class="actions">{link('careers/#join', 'Join Our Team')}{link('agentspotlight/', 'Read Agent Stories', 'text-link')}</div>
      </div>
      <div class="scene event">{photo("team-event", "Our team gathered at a Globe Life event", eager=True)}</div>
    </section>
    <section class="pale">
      <div class="wrap section split career-why">
        <div class="scene awards">{photo("awards", "EF team members at a Family Heritage event in Las Vegas")}</div>
        <div class="copy">
          <h2>Why Executive <em>Financial Partners?</em></h2>
          <p>Cienna Arrieta played four years of soccer at Texas A&amp;M, then worked as a head strength coach. When she moved into insurance, she found another team she wanted to be part of.</p>
          <p>Now a market director, Cienna describes what kept her here. “I’ve found a team worth fighting for while pursuing work that helps others.”</p>
          {link('cienna/', 'Read Cienna’s Story', 'text-link')}
        </div>
      </div>
    </section>
    <section class="wrap section split answers field-day">
      <div class="copy">
        <h2>A day in <em>the field</em></h2>
        <p>Imagine a parent who needs six weeks off work after an injury. The family has a mortgage and two children in day care.</p>
        {link('what-we-do/', 'Explore Our Plans', 'text-link')}
        {film}
      </div>
      {questions(FIELD_WORK)}
    </section>
    {featured_agents()}
    {office_staff()}
    <section class="wrap split section founder career-history">
      <div class="copy">
        <h2>Company <em>history</em></h2>
        <p>Austin Nice started in sales. In 2019, he founded Executive Financial Partners in Austin, Texas, to give other agents a chance to build a career serving families.</p>
        {link('our-story/', 'Read Our Story', 'text-link')}
      </div>
      <div class="portrait">{photo("austin-nice", "Austin Nice, founder of Executive Financial Partners")}</div>
    </section>
    <section class="wrap split section answers recruiting">
      <div class="copy"><h2>Career questions</h2>{link('careers/#join', 'Contact Recruiting', 'text-link')}</div>
      {questions(CAREER_QUESTIONS)}
    </section>
    <section class="pale" id="join">
      <div class="wrap section split form-layout">
        <div class="copy">
          <h2>Join our team</h2>
          <p>What would you like to bring from your last job into your next one? Tell us where you’d like to work and what you want to learn about the role.</p>
          <p>You can reach our team at <a class="inline" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
        </div>
        {form(career=True)}
      </div>
    </section>"""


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


def office_staff(directory=False):
    if directory:
        return f"""
        <section class="roster staff-directory" id="office-staff">
          <h2>Office staff</h2>{people_grid(OFFICE)}
        </section>"""
    cards = []
    for slug in OFFICE:
        member = TEAM[slug]
        cards.append(f"""
        <a class="staff-bio" href="@/{slug}/" aria-label="Read bio for {member['name']}, {member['role']}">
          <div class="staff-photo">{photo(member.get('photo', slug), '')}</div>
          <div><h3>{member['name']}</h3><p>{member['role']}</p><span>Read bio</span></div>
        </a>""")
    return f"""
    <section class="wrap office" id="office-staff">
      <div class="chapter"><h2>Office staff</h2>{link('our-team/', 'View Full Team', 'text-link')}</div>
      <div class="staff-row">{''.join(cards)}</div>
    </section>"""


def leader_grid(*, spotlight=False):
    cards = []
    heading = "h2" if spotlight else "h3"
    for slug, person in LEADERS.items():
        name = person["name"]
        background = person.get("background")
        prior = f'<dl class="leader-background"><dt>Background</dt><dd>{escape(background)}</dd></dl>' if background else ""
        initials = "".join(word[0] for word in name.split())
        monogram = f'<span class="monogram" aria-hidden="true">{initials}</span>' if person.get("placeholder") else ""
        tab = ""
        if slug in TEAM:
            tab = f"""<a class="button story-tab" href="@/{slug}/" aria-label="My Story, {escape(name)}">
              My Story
              <small aria-hidden="true">Click Here</small>
            </a>"""
        cards.append(f"""
          <article class="leader-card" id="{slug}">
            <div class="leader-media">
              {photo(person_photo(slug, person), "", eager=spotlight and not cards)}
              {monogram}
            </div>
            {tab}
            <div class="leader-details">
              <{heading}>{name}</{heading}>
              <p class="leader-role">{person["role"]}</p>
              {prior}
            </div>
          </article>""")
    return f'<div class="leader-grid">{"".join(cards)}</div>'


def team():
    return f"""
    <div class="wrap">
      <section class="section split founder team-lead">
        <div class="copy">
          <h1>Our <em>team</em></h1>
          <blockquote>“One of the best aspects of the career is watching people break down their own belief barriers and grow and develop into the best versions of themselves.”</blockquote>
          <p class="role">Austin Nice, Founder</p>
          {link('austin/', 'Read Austin’s Story', 'text-link')}
        </div>
        <div class="portrait">{photo('austin-nice', 'Austin Nice', eager=True)}</div>
      </section>
      <section class="roster" id="team-leaders">
        <h2>Team leaders</h2>
        {leader_grid()}
      </section>
      {office_staff(directory=True)}
    </div>"""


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
        {''.join(f'<p>{para}</p>' for para in person['bio'])}
        <div class="actions">{link("our-team/", "Our Team")}{link("careers/", "Explore Careers", "text-link")}</div>
      </div>
    </article>"""


def spotlight():
    return f"""
    <section class="wrap stories">
      <div class="page-intro"><h1>Agent <em>spotlight</em></h1>
        <p>Meet our market and field directors. Read how Cienna Arrieta and Detlynd Snow found their way into insurance.</p>
      </div>
      {leader_grid(spotlight=True)}
    </section>"""


def coverage():
    plans = []
    for key, plan in PLANS.items():
        plans.append(f"""
        <details id="{key}" class="plan-detail">
          <summary>{icon(key)}<span>{plan['label']}</span><small>{plan['example']}</small></summary>
          <div class="plan-content">
            <div><h3>{plan['question']}</h3><p>{plan['copy']}</p>
              <div class="actions">{link(PLAN_PAGES[key]['slug'] + '/', 'View Plan', 'text-link')}
                {link('contact/?plan=' + key, 'Ask About This Plan', 'text-link')}</div>
            </div>
            {photo(key, plan['alt'])}
          </div>
        </details>""")
    return f"""
    <section class="wrap split section coverage-intro">
      <div class="copy">
        <h1>How supplemental insurance <em>works</em></h1>
        <p>Health insurance helps pay doctors and hospitals. Our supplemental policies pay benefits directly to you for covered accidents and illnesses.</p>
        <p>You decide how to use the money, whether it’s for a high deductible, uncovered medical expenses or lost income.</p>
        <div class="actions">{link('what-we-do/#plans', 'Explore Plans')}{link("contact/?plan=coverage", "Talk With an Agent", "text-link")}</div>
      </div>
      <div class="scene">{photo("hospital", "A mother holding her newborn in the hospital", eager=True)}</div>
    </section>
    <section class="pale" id="plans">
      <div class="wrap section plans">
        <h2>Compare plans</h2>
        {''.join(plans)}
        <p class="fine">Coverage, exclusions and benefits depend on the policy. An agent can review the terms and availability with you.</p>
      </div>
    </section>
    <section class="wrap split section answers" id="questions">
      <div class="copy"><h2>Coverage questions</h2>
        <p>{link("return-of-premium/", "How Return of Premium Works", "inline")}</p>{link("contact/?plan=coverage", "Talk With an Agent", "text-link")}</div>
      {questions(QUESTIONS)}
    </section>"""


def product_page(key):
    plan, detail = PLANS[key], PLAN_PAGES[key]
    related = "".join(link(item["slug"] + "/", PLANS[k]["label"], "text-link")
                      for k, item in PLAN_PAGES.items() if k != key)
    return f"""
    <section class="wrap split section product">
      <div class="copy">
        <h1>{detail['title']}</h1>
        <p>{detail['lead']}</p>
        <div class="actions">{link('contact/?plan=' + key, 'Ask About This Plan')}
          {link('what-we-do/#plans', 'Compare Plans', 'text-link')}</div>
      </div>
      <div class="scene">{photo(key, plan['alt'], eager=True)}</div>
    </section>
    <section class="pale">
      <div class="wrap section split answers">
        <div class="copy"><h2>{plan['question']}</h2><p>{detail['scenario']}</p></div>
        <div>{questions(detail['questions'])}
          <p class="fine">Benefits, exclusions and availability depend on your policy and location.</p>
          {link('return-of-premium/', 'How Return of Premium Works', 'text-link')}
        </div>
      </div>
    </section>
    <nav class="wrap more-plans" aria-label="Other coverage"><h2>Other plans</h2>
      <div class="actions">{related}</div></nav>"""


def premium_page():
    return f"""
    <section class="wrap split section product">
      <div class="copy">
        <h1>What is return of premium?</h1>
        <p>Some policies let you receive eligible premiums back at the end of a specified term, less any claims paid. The amount and timing depend on the policy you choose.</p>
        {link('contact/?plan=premium', 'Ask About Return of Premium')}
      </div>
      <div class="scene">{photo('family-mobile', 'Parents walking with their daughter', eager=True)}</div>
    </section>
    <section class="pale"><div class="wrap section split answers">
      <div class="copy"><h2>What to check in your policy</h2>{link('what-we-do/#plans', 'Compare Plans', 'text-link')}</div>
      {questions(PREMIUM_QUESTIONS)}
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


def contact(on_home=False):
    heading = "h2" if on_home else "h1"
    subheading = "h3" if on_home else "h2"
    return f"""
    <section class="get-in-touch" id="contact" aria-labelledby="contact-title">
      {photo("sunrise", "", css="contact-landscape", eager=not on_home)}
      <div class="wrap contact-layout">
        <div class="contact-info">
          <{heading} id="contact-title">Get in <em>touch</em></{heading}>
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
          <{subheading}>How can we help?</{subheading}>
          {form()}
        </div>
      </div>
    </section>"""


if __name__ == "__main__":
    # Archived portraits stay in the source collection, outside the public build.
    copytree(Path(__file__).parent / "static", OUTPUT, dirs_exist_ok=True,
             ignore=ignore_patterns("carlea.webp", "christian.webp", "craig.webp", "kirstin.webp"))
    page("", "Supplemental Insurance & Careers in Austin, TX",
         "Explore supplemental insurance for accidents, cancer, heart attack, stroke and hospital stays. Talk with our Austin, TX team about coverage or a career.", home(), "austin-hero")
    page("our-story", "Our Story", "Learn how Austin Nice founded Executive Financial Partners in 2019 and how our team approaches growth, ownership and service.", company_story(), "austin-nice", "AboutPage")
    page("careers", "Insurance Sales Careers", "Learn what our supplemental insurance agents do, meet our founder and explore a sales career at Executive Financial Partners.", careers(), "team-event")
    page("our-team", "Our Team", "Meet the field leaders and office staff who work with families and support our agents at Executive Financial Partners.", team(), "team-event", "CollectionPage")
    page("what-we-do", "Supplemental Insurance Plans", "See how accident, cancer, heart attack, stroke, intensive care and hospital coverage work alongside your primary health insurance.", coverage(), "hospital")
    page("agentspotlight", "Agent Spotlight", "Meet the market and field directors at Executive Financial Partners and read how Cienna Arrieta and Detlynd Snow got started in insurance sales.", spotlight(), "awards")
    page("contact", "Contact Our Team in Austin, TX", f"Contact Executive Financial Partners at {PHONE} or {EMAIL} with questions about coverage and careers. Our office is at {ADDRESS}.", contact(), "sunrise", "ContactPage")
    for key, detail in PLAN_PAGES.items():
        page(detail["slug"], detail["title"], detail["lead"], product_page(key), key)
    page("return-of-premium", "How Return of Premium Works",
         "Learn how claims, policy terms and eligibility affect return of premium on supplemental insurance. Explore questions to ask your agent.", premium_page(), "family-mobile")
    for key, member in TEAM.items():
        page(key, f"{member['name']}, {member['role']}", f"Meet {member['name']} at {COMPANY}. {member['intro']}.", profile(key, member), person_photo(key, member), "ProfilePage")
    print(f"Built {8 + len(TEAM) + len(PLAN_PAGES)} static pages in {OUTPUT}")
