"""Build the noindex EF Partners site in dist/ for Vercel and local previews."""

from html import escape
from pathlib import Path
from shutil import copytree, ignore_patterns
import json

from content import CAREER_PHOTOS, COV_PREVIEWS, CAREER_FILM, LEADERS, TEAM_FILM, FOUNDER_FILM, CAREER_OVERVIEW, PREMIUM_FILMS, TEAM_PHOTOS, TEAM_VOICES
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


def photo(key, alt, *, eager=False, css=""):
    if key in OFFICE_PORTRAITS:
        css = f"{css} staff-portrait {OFFICE_PORTRAITS[key]}-photo".strip()
    loading = 'fetchpriority="high"' if eager else 'loading="lazy"'
    decode = "auto" if eager else "async"
    return f'<img class="{css}" src="@/assets/{key}.webp" alt="{escape(alt)}" {loading} decoding="{decode}">'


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
    contact_href = "@/contact/"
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
          <div class="mobile-only">{social_links()}</div>
          <a class="mobile-only" href="{contact_href}"{' aria-current="page"' if slug == 'contact' else ''}>Get in Touch</a>
          <a href="https://www.efpartnersllc.com/agents">Agent Resources</a>
        </nav>
        <div class="header-actions">
          {social_links()}
          <a class="button contact-link" href="{contact_href}">Get in Touch</a>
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
            {link('our-story/', 'Our Story', '')}{link('our-team/', 'Our Team', '')}
            {link('careers/', 'Careers', '')}{link('agentspotlight/', 'Agent Spotlight', '')}
            {link('our-team/#office-staff', 'Office Staff', '')}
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
  <link rel="stylesheet" href="@/style.css">
  <noscript><style>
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
    # Draw the square independently so all four existing plan icons stay intact.
    frame = """
      <svg class="plan-outline" viewBox="0 0 80 80" aria-hidden="true" focusable="false">
        <path d="M1 79V1H79" pathLength="1"/>
        <path d="M79 1V79H1" pathLength="1"/>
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
        notes.append(f"""
        <figure data-panel="{key}">
          <div class="scene">{photo(image,title)}</div>
          <figcaption>{photo(person_photo(key,person),"")}
            <div><p>“{quote}”</p><p class="attribution">{link(key+'/',person['name'],'inline agent-name')} · <span class="agent-role">{person['role']}</span></p></div>
          </figcaption>
        </figure>""")
    return f"""
      <div class="career-team" role="region" aria-label="From the team" aria-roledescription="carousel" data-switcher data-cycle="7000">
        <div class="voice-stage" data-stage aria-atomic="true">{''.join(notes)}</div>
        {steps('team quote',len(notes))}
      </div>"""


def team_preview():
    members = {**LEADERS, **{key: TEAM[key] for key in OFFICE}}
    items = []
    for key, person in members.items():
        if person.get("placeholder"):
            continue
        path = key + "/" if key in TEAM else "our-team/#" + key
        items.append(f"""
          <a class="preview-person" href="@/{path}" data-panel="{key}">
            <div>{photo(person_photo(key, person),'')}</div>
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
        <h1 id="home-heading">Protection<br>for the life<br>you’ve built.</h1>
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
        {link('our-story/', 'More about us', 'button outline')}
      </div>
    </section>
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


def founder_portrait():
    return f'<div class="portrait">{photo("austin-nice", "Austin Nice, founder of Executive Financial Partners", eager=True)}</div>'


def company_story():
    return f"""
    <section class="wrap split section founder">
      <div class="copy">
        <h1>Our <em>story</em></h1>
        <p>Austin Nice got his start as a sales agent. In 2019, he founded Executive Financial Partners in Austin, Texas, to give others the chance to build a career helping families.</p>
        <p>One of the most rewarding parts of Austin’s job is watching agents grow into leaders. Before joining the team, {link('cienna/', 'Cienna Arrieta', 'inline')} spent two years coaching athletes at D1 Sports Performance. Today she’s a market director.</p>
        <p>{link('detlynd/', 'Detlynd Snow', 'inline')} joined in 2023 after earning a business degree at the University of Colorado. As a field director, he wants to give others the same chance to build a career helping families.</p>
        {link('austin/', 'Meet Austin Nice', 'text-link')}
      </div>
      {story_video(FOUNDER_FILM, "austin-nice", "The story of Executive") or founder_portrait()}
    </section>
    {purpose()}"""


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


def film_still(key, poster, label, title, summary, eager=True):
    """Preview the material while the film is pending. Never substitute an unrelated video."""
    return f"""
      <div class="film-still">
        {photo(poster, "", eager=eager)}
        <button type="button" class="preview-open" aria-haspopup="dialog" aria-controls="{key}"
                aria-label="Open written preview of {escape(title)}" hidden>
          <svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 3 21 12 6 21Z" fill="currentColor"/></svg>
        </button>
        <span class="still-label">{label} · Still preview</span>
        <dialog id="{key}" aria-labelledby="{key}-title">
          <form method="dialog"><button aria-label="Close preview" autofocus>×</button></form>
          <p class="film-note">Written preview · Film pending</p>
          <h2 id="{key}-title">{escape(title)}</h2>{summary}
        </dialog>
      </div>"""


def chapter_preview(index, title, poster, text):
    """The interim chapters open short written previews until the clips are ready."""
    key = f"part-{index}"
    return f"""
      <button type="button" class="chapter-cover preview-open" aria-haspopup="dialog"
              aria-controls="{key}" commandfor="{key}" command="show-modal"
              aria-label="Read preview of {escape(title)}">
        {photo(poster, "", eager=index == 1)}
        <span class="chapter-caption">
          <strong>{escape(title)}</strong>
          <span class="chapter-read">
            <svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linejoin="round" aria-hidden="true">
              <path d="M12 6c-3-2-6-2-10-1v14c4-1 7-1 10 1 3-2 6-2 10-1V5c-4-1-7-1-10 1v14"/>
            </svg>
            Read preview
          </span>
        </span>
      </button>
      <dialog id="{key}" aria-labelledby="{key}-title">
        <form method="dialog"><button aria-label="Close preview" autofocus>×</button></form>
        <h2 id="{key}-title">{escape(title)}</h2>
        <p>{escape(text)}</p>
      </dialog>"""


def company_overview():
    # One ordered set of supplied clips replaces the temporary chapters.
    clips = [(clip["title"], story_video(clip, "team-event", clip["title"])) for clip in CAREER_OVERVIEW]
    pending = not clips or not all(player for _, player in clips)
    if pending:
        clips = [(title, chapter_preview(i, title, poster, text))
                 for i, (title, poster, text) in enumerate(COV_PREVIEWS, 1)]
    panels, tiles = [], []
    for i, (title, player) in enumerate(clips, 1):
        panels.append(f'<div id="chapter-{i}" data-panel="part-{i}">{player}</div>')
        tiles.append(f'<button type="button" data-show="part-{i}" aria-controls="chapter-{i}" aria-pressed="{str(i == 1).lower()}"><span>{i:02d}</span>{escape(title)}</button>')
    return f"""
    <section class="wrap company-overview" id="company-overview" aria-labelledby="overview-title" data-switcher>
      <h2 id="overview-title">Company overview</h2>
      <div class="chapter-stage" data-stage>{''.join(panels)}</div>
      <div class="chapter-tiles" role="group" aria-label="Company overview chapters">{''.join(tiles)}</div>
    </section>"""


def career_gallery():
    panels = []
    total = len(CAREER_PHOTOS)
    for index, (key, alt, focus) in enumerate(CAREER_PHOTOS):
        panels.append(f'<div data-panel="{key}" style="--focus:{focus}%" role="group" aria-roledescription="slide" '
                      f'aria-label="{index + 1} of {total}">{photo("team/"+key, alt, eager=index == 0)}</div>')
    return f"""
    <section class="wrap gallery" aria-label="Life at Executive" data-switcher data-cycle="7000">
      <div class="split career-lead">
        <div class="copy">
          <h1>Build a career.<br><em>Leave a legacy.</em></h1>
          <p>Every conversation is an opportunity to make a difference. As an outside sales agent at EFP, you’ll help families work through a practical question. If one paycheck stopped, how would they cover the bills?</p>
          <div class="actions">{link('careers/#join', 'Join Our Team')}{link('agentspotlight/', 'Read Agent Stories', 'text-link')}</div>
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


def field_dialog():
    film = story_video(CAREER_FILM, "field-visit", "Austin delivering Return of Premium checks")
    if not film:
        return ""
    return f"""
      <dialog class="field-player" id="field-film" aria-label="Return of Premium with Austin">
        <form method="dialog"><button aria-label="Close video" autofocus>×</button></form>
        {film}
        <p>Return of Premium varies by state.</p>
      </dialog>"""


def careers():
    dialog = field_dialog()
    watch = '<button class="button" type="button" data-film="field-film" aria-haspopup="dialog" hidden>Watch Austin in the field</button>' if dialog else ""
    return f"""
    {career_gallery()}
    {company_overview()}
    {featured_agents()}
    <section class="wrap section split answers field-day" id="field-day">
      <div class="copy">
        <h2>A day in <em>the field</em></h2>
        <p>Imagine a parent who needs six weeks off work after an injury. The family has a mortgage and two children in day care.</p>
        <div class="actions">{watch}{link('what-we-do/', 'Explore Our Plans', 'text-link')}</div>
        {dialog}
      </div>
      {questions(FIELD_WORK)}
    </section>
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
    <section class="get-in-touch" id="join" aria-labelledby="join-title">
      {photo("sunrise", "", css="contact-landscape")}
      <div class="wrap contact-layout">
        <div class="contact-info">
          <h2 id="join-title">Join our team</h2>
          <p>What would you like to bring from your last job into your next one? Tell us where you’d like to work and what you want to learn about the role.</p>
          <p>You can reach our team at <a class="inline" href="mailto:{EMAIL}">{EMAIL}</a>.</p>
        </div>
        <div class="contact-form">{form(career=True)}</div>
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


def office_staff():
    return f"""
    <section class="roster staff-directory" id="office-staff">
      <h2>Office staff</h2>{people_grid(OFFICE)}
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
        rows.append(f"""
        <li id="{key}">
          <div class="directory-photo">{leader_photo(key, person)}</div>
          <h3>{person["name"]}</h3><p class="leader-role">{person["role"]}</p>{since}
        </li>""")
    return f'<ul class="directory">{"".join(rows)}</ul>'


def leader_grid():
    cards = []
    for slug, person in LEADERS.items():
        name = person["name"]
        background = person.get("background")
        prior = f'<dl class="leader-background"><dt>Background</dt><dd>{escape(background)}</dd></dl>' if background else ""
        tab = film = ""
        if slug in TEAM:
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
        {leader_directory()}
      </section>
      {office_staff()}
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
    summary = "".join(
        f'<p>{link(key + "/", person["name"], "inline agent-name")}<br>{person["intro"]}</p>'
        for key, person in LEADERS.items() if key in TEAM
    )
    film = story_video(TEAM_FILM, "awards", "Meet the Executive team") or film_still(
        "team-film", "awards", "Team film", "Meet the Executive team", summary)
    return f"""
    <section class="stories">
      <div class="wrap spotlight-intro">
        <p class="spotlight-line">Real Stories. Real People. Real Impact.</p>
        <h1>Agent Spotlight</h1>
        <div class="team-film">{film}</div>
        <p class="spotlight-copy">Before coming to Executive, our professionals came from all walks of life: the corporate world, teachers, trades, first responders, musicians, and everything in between. These are their stories of purpose, passion, and transformation.</p>
      </div>
      <div class="stories-roster"><div class="wrap">{leader_grid()}</div></div>
    </section>"""


def premium_feature():
    dialog = field_dialog()
    preview = ""
    if dialog:
        preview = f"""
          <button type="button" class="premium-video" data-film="field-film"
                  commandfor="field-film" command="show-modal" aria-haspopup="dialog"
                  aria-label="Play Return of Premium with Austin, 1 minute 25 seconds">
            {photo("return-of-premium", "", eager=True)}
            <span class="premium-caption">
              <span class="premium-play" aria-hidden="true">
                <svg viewBox="0 0 24 24" fill="currentColor"><path d="M6 3 21 12 6 21Z"/></svg>
              </span>
              <strong>Return of Premium</strong>
              <span class="premium-duration">1:25</span>
            </span>
          </button>"""
    return f"""
      <div class="premium-feature" role="region" aria-label="Return of Premium">
        {preview}
        {link("return-of-premium/", "How Return of Premium Works", "text-link")}
        <p class="film-note">Return of Premium varies by state.</p>
        {dialog}
      </div>"""


def coverage():
    plans = []
    for key, plan in PLANS.items():
        plans.append(f"""
        <details id="{key}" class="plan-detail">
          <summary>{icon(key, warm_tan=True)}<span>{plan['label']}</span><small>{plan['example']}</small></summary>
          <div class="plan-content">
            <div><h3>{plan['question']}</h3><p>{plan['copy']}</p>
              <div class="actions">{link(PLAN_PAGES[key]['slug'] + '/', 'View Plan', 'text-link')}
                {link('contact/?plan=' + key, 'Ask About This Plan', 'text-link')}</div>
            </div>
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
      {premium_feature()}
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
        <p>{link("return-of-premium/", "How Return of Premium Works", "inline")}</p></div>
      {questions(QUESTIONS)}
    </section>"""


def product_page(key):
    plan, detail = PLANS[key], PLAN_PAGES[key]
    related = "".join(link(item["slug"] + "/", PLANS[k]["label"], "text-link")
                      for k, item in PLAN_PAGES.items() if k != key)
    return f"""
    <section class="wrap section product plan-lead">
      {icon(key)}
      <div class="copy">
        <h1>{detail['title']}</h1>
        <p>{detail['lead']}</p>
        <div class="actions">{link('contact/?plan=' + key, 'Ask About This Plan')}
          {link('what-we-do/#plans', 'Compare Plans', 'text-link')}</div>
      </div>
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
        <div class="actions">{link('careers/#join', 'Join Our Team')}{link('careers/', 'Explore Careers', 'text-link')}</div>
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
    media = film_series(PREMIUM_FILMS, "Return of premium", "family-mobile") or f"""
      <div class="scene">{photo('austin-small', 'Parents walking with their children', eager=True)}</div>"""
    return f"""
    <section class="wrap split section product">
      <div class="copy">
        <h1>What is return of premium?</h1>
        <p>Some policies let you receive eligible premiums back at the end of a specified term, less any claims paid. The amount and timing depend on the policy you choose.</p>
        {link('contact/?plan=premium', 'Ask About Return of Premium')}
      </div>
      {media}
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


def contact():
    return f"""
    <section class="get-in-touch" id="contact" aria-labelledby="contact-title">
      {photo("sunrise", "", css="contact-landscape", eager=True)}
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
    # Archived portraits stay in the source collection, outside the public build.
    copytree(Path(__file__).parent / "static", OUTPUT, dirs_exist_ok=True,
             ignore=ignore_patterns("family.webp", "carlea.webp", "christian.webp", "craig.webp", "kirstin.webp",
                                    *(key + ".webp" for key in PLANS if key != "hospital")))
    page("", "Supplemental Insurance & Careers in Austin, TX",
         "Explore a sales career with Executive Financial Partners in Austin, TX. Meet the team and compare supplemental insurance plans for your family.", home(), "austin-hero")
    page("our-story", "Our Story", "Learn how Austin Nice founded Executive Financial Partners in 2019 and how our team approaches growth, ownership and service.", company_story(), "austin-nice", "AboutPage")
    page("careers", "Insurance Sales Careers", "Learn what our supplemental insurance agents do, meet our founder and explore a sales career at Executive Financial Partners.", careers(), "team-event")
    page("career-overview", "Career Overview", "Explore the work of a supplemental insurance sales agent at Executive Financial Partners and connect with recruiting.", career_overview(), "team-event")
    page("our-team", "Our Team", "Meet the field leaders and office staff who work with families and support our agents at Executive Financial Partners.", team(), "team-event", "CollectionPage")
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
