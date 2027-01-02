"""Careers sections for the EFP review site."""
from html import escape

from content import CAREER_QUESTIONS, COV_PREVIEWS, FIELD_WORK

play = '<svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 3L17 10L5 17Z"/></svg>'
arrow = '<svg viewBox="0 0 35 14" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M0 7H33M27 1L33 7L27 13"/></svg>'
banner = '''
<div class="career-mast">
  <div class="wrap">
    <div class="mast-title">Build a career</div>
    <div class="mast-sub">Leave a Legacy.</div>
  </div>
</div>'''

def still(image, alt="", high=False):
    load = 'fetchpriority="high"' if high else 'loading="lazy"'
    return f'<img src="../assets/{image}.webp" alt="{escape(alt)}" {load}>'

def photo_control(label):
    return f'<button class="ep-play" type="button" aria-label="Play {label} photo preview">{play}<span>Play preview</span></button><div class="ep-progress"></div>'

chapters = [
    ('Meet Austin Nice', 'austin-nice', 'team/0010'),
    ('Company History', 'pennybacker', 'awards'),
    ('The Perfect Fit', 'team/6323', 'team/0879'),
    ('What We Offer', 'austin-hero', 'family'),
]
frames, choices = [], []
for i, (label, poster, background) in enumerate(chapters):
    cover = (f'''<div class="ep-cover ep-austin">{still(poster,"Austin Nice",True)}
              <div class="ep-intro"><span>Meet</span><strong>Austin Nice</strong>
              <small>Founder, Executive Financial Partners</small></div></div>''' if i == 0 else
             f'<div class="ep-cover ep-scene">{still(poster)}<strong>{label}</strong></div>')
    frames.append(f'''<div class="ep-chapter" id="chapter-{i+1}" {'' if not i else 'hidden'}>
        {cover}
        <div class="ep-still" hidden>{still(background)}
          <div class="ep-words"><strong>{label}</strong><p>{escape(COV_PREVIEWS[i][2])}</p></div>
        </div>
      </div>''')
    selected = 'true' if i==0 else 'false'
    title = ('', '<b>Company</b><small>History</small>', 'The Perfect Fit', 'What We Offer')[i]
    caption = f'<span aria-hidden="true">{title}</span>' if title else ''
    choices.append(f'''<button type="button" aria-pressed="{selected}" aria-controls="chapter-{i+1}" data-pick="{i}" aria-label="{label}">
        {still(poster)}{caption}</button>''')
intro = f'''
<section id="company-overview" class="ep-cinema wrap" data-reel aria-label="Company overview photo previews">
  <div class="ep-screen">
    {"".join(frames)}
    {photo_control('company overview')}
  </div>
  <div class="ep-row" role="group" aria-label="Select a chapter">{"".join(choices)}</div>
  <div class="ep-nav"><span aria-live="polite">Photo previews</span><button type="button" data-next>Next {arrow}</button></div>
</section>
<section class="ep-story" aria-labelledby="impact">
  <div class="wrap">
    <div class="ep-message">
      <h2 id="impact">Real Stories.<br>Real People.<br><em>Real Impact.</em></h2>
      <a href="../return-of-premium/">Return of Premium varies by state.</a>
    </div>
    <div class="ep-video" id="field-film">
      <video playsinline controls preload="none" aria-label="Austin delivering Return of Premium checks"
             poster="../assets/return-of-premium.webp" src="media/efp-testimonial-16x9.mp4">
        <track default kind="captions" src="../assets/field-visit.vtt" srclang="en" label="English">
      </video>
      <button type="button" class="ep-cc" aria-label="Closed captions" aria-pressed="true" hidden><span>CC</span></button>
      <button type="button" class="ep-video-start" aria-label="Play Return of Premium with Austin Nice" hidden>
        {still('return-of-premium')}
        <span><b>Return of Premium</b><i>{play}</i></span>
      </button>
    </div>
  </div>
</section>'''
culture_frames = ''.join(f'<div class="ep-chapter" {"" if i==0 else "hidden"}>{still("team/"+pic,desc)}</div>'
    for i,(pic,desc) in enumerate([("8753","Teammates on the beach"),("0315","Team outing at the ballpark"),("2383","Team on the water"),("8119","Executive teammates by the lake")]))
culture = f'''
<section class="ep-culture wrap" aria-labelledby="ep-culture-heading">
  <div class="ep-screen" data-reel aria-label="Team photo preview">
    {culture_frames}
    {photo_control('team')}
    <button type="button" data-next aria-label="Next team photo">{arrow}</button>
  </div>
  <div class="ep-slide">
    <h2 id="ep-culture-heading"><span>More than a career...</span>A culture.</h2>
    <a class="button" href="#meet-agents">Why We Do What We Do</a>
  </div>
</section>'''
callout = '''
<section class="ep-invitation wrap" aria-labelledby="invitation-title">
  <div>
    <h2 id="invitation-title">Could you see yourself here?</h2>
    <p>Think about a time you helped someone make a tough decision. As an agent, you’ll sit down with families, listen to what worries them and help them decide which coverage fits.</p>
    <ul><li>Work directly with families</li><li>Learn alongside other agents</li></ul>
  </div>
  <a class="button" href="#join">Join Executive</a>
</section>'''
# The illustrations use the same monochrome print style as the Executive wordmark.
def field_illustration(index):
    drawings = [
        """<g class="ep-dialogue">
          <path fill="#454545" stroke="#bdbdbd" stroke-width="2" d="M25 13H99Q115 13 115 29V59Q115 75 99 75H52L30 91V75H25Q9 75 9 59V29Q9 13 25 13Z"/>
          <g class="ep-wave" stroke="white" stroke-width="5">
            <path d="M26 42v5M98 42v5"/><path d="M35 36v17M89 36v17"/>
            <path d="M44 29v31M80 29v31"/><path d="M53 37v15M71 37v15"/>
            <path d="M62 24v41"/>
          </g>
        </g>
        <g class="ep-reply">
          <path fill="white" stroke="#151515" stroke-width="4" d="M91 57H135Q154 57 154 76V95Q154 112 137 112V127L116 112H91Q72 112 72 94V76Q72 57 91 57Z"/>
          <path fill="#181818" d="M113 101C103 93 94 87 94 79C94 68 107 65 113 74C119 65 132 68 132 79C132 87 123 93 113 101Z"/>
        </g>""",
        """<g class="ep-files">
          <rect x="26" y="17" width="79" height="102" rx="5" fill="#444" stroke="#aaa" stroke-width="1.7" transform="rotate(-10 65 71)"/>
          <path fill="#eee" stroke="#171717" stroke-width="3.5" d="M42 7H103L124 28V115H42Z"/>
          <path fill="#aaa" d="M102 9V30H122Z"/>
          <rect x="53" y="24" width="37" height="17" stroke="#171717" stroke-width="1.6"/>
          <path stroke="#171717" stroke-width="2" stroke-linecap="square" d="M64 29H59V36H64M59 32.5H63M69 36V29H74M69 32.5H73M79 36V29H84V33H79"/>
          <path d="M55 56H108M55 66H94M55 76H81M55 97H69" stroke="#555" stroke-width="3.5"/>
        </g>
        <g class="ep-seal">
          <path d="M118 56Q130 66 150 68V83Q150 112 118 128Q86 112 86 83V68Q106 66 118 56Z" stroke="#171717" stroke-width="6" fill="#171717"/>
          <path d="M118 56Q130 66 150 68V83Q150 112 118 128Q86 112 86 83V68Q106 66 118 56Z" stroke="white" stroke-width="3"/>
          <path class="ep-check" pathLength="1" d="M102 90L113 101L134 78" stroke="white" stroke-width="6"/>
        </g>""",
        """<g class="ep-date">
          <rect x="10" y="18" width="105" height="97" rx="8" fill="#3c3c3c" stroke="#aaa" stroke-width="2"/>
          <path fill="#eee" d="M10 44V26Q10 18 18 18H107Q115 18 115 26V44Z"/>
          <path d="M34 9V29M91 9V29" stroke="#161616" stroke-width="11"/>
          <path d="M34 9V29M91 9V29" stroke="#f5f5f5" stroke-width="5"/>
          <path d="M29 60h.1M51 60h.1M73 60h.1M95 60h.1M29 79h.1M51 79h.1M73 79h.1M29 98h.1M51 98h.1M73 98h.1" stroke="#ddd" stroke-width="5.5"/>
          <path class="ep-circle" pathLength="1" d="M58 69C44 64 36 75 40 84C45 96 64 90 63 78Q62 71 55 70" stroke="white" stroke-width="2.6"/>
        </g>
        <g class="ep-call">
          <path fill="white" stroke="#171717" stroke-width="4" d="M91 62L103 58Q108 57 110 63L116 77Q118 81 113 84L107 88Q112 99 124 105L129 98Q132 94 136 96L149 103Q154 105 152 111L148 121Q146 127 138 126Q92 120 85 74Q84 65 91 62Z"/>
          <path class="ep-ring" stroke="white" stroke-width="3.5" d="M125 68Q138 70 140 83M126 56Q149 59 152 82"/>
        </g>""",
    ]
    return f'<svg class="ep-illustration" viewBox="0 0 162 136" fill="none" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{drawings[index]}</svg>'

field_leads = [
    ("Listen", "Meet the family.", "What would you need to cover first?", ["Mortgage payments", "Day care for two children", "Bills due before the next paycheck"]),
    ("Explain", "Walk through the options.", "When would this policy pay?", ["What the policy covers", "Which exclusions apply", "How a benefit could help"]),
    ("Follow up", "Work with your team.", "What still needs an answer?", ["Check the policy details", "Talk with another agent", "Get back to the family"])
]
panels = []
for i,(title,short,lead,items) in enumerate(field_leads):
    panels.append(f'''<article class="ep-panel">
      <button type="button" aria-controls="field-{i}" aria-expanded="{'true' if not i else 'false'}">
        <span><b>{title}</b>{short}</span>{field_illustration(i)}
      </button>
      <div class="ep-detail" id="field-{i}">
        <h3>{lead}</h3><p>{FIELD_WORK[i][1]}</p>
        <ul>{''.join('<li>'+item+'</li>' for item in items)}</ul>
      </div>
    </article>''')
field = f'''
<section id="field-day" class="ep-field wrap" aria-labelledby="field-title">
  <div class="ep-field-title">
    <h2 id="field-title">A day in the field</h2>
    <div class="ep-scenario" data-rise="field">
      <p>Imagine a parent who needs six weeks off work after an injury. The family has a mortgage and two children in day care.</p>
      <p class="ep-question">Could you cover both on one paycheck?</p>
    </div>
  </div>
  <div class="ep-panels">{"".join(panels)}</div>
  <div class="actions"><a class="button" href="#field-film" data-watch>Watch Austin in the field</a>
    <a class="text-link" href="../what-we-do/">Explore Our Plans</a></div>
</section>'''
history = f'''
<section class="ep-history" aria-labelledby="history-title">
  <div class="wrap">
    <h2 id="history-title">Company history</h2>
    <div class="ep-depth">
    <div class="ep-card">
      <div class="ep-year">
        <strong>2019</strong>
        <h3>Austin, Texas</h3>
        <p>Austin Nice started in sales. He founded Executive Financial Partners in 2019 to give other agents a chance to build a career serving families.</p>
        <a href="../austin/#company-history" class="text-link">Read Austin’s Story</a>
      </div>
      <div class="ep-founder">{still('austin-nice','Austin Nice, founder of Executive Financial Partners')}</div>
    </div>
    </div>
  </div>
</section>'''
def answer(t):
    return t.replace("info@efpartnersllc.com",'<a href="mailto:info@efpartnersllc.com">info@efpartnersllc.com</a>').replace("512-937-5135",'<a href="tel:+15129375135">512-937-5135</a>')

faqs = ''.join(f'''<details name="career-faq" {'' if i else 'open'}>
    <summary><strong data-rise>{q}</strong></summary>
    <p data-rise="answer">{answer(a)}</p>
  </details>''' for i,(q,a) in enumerate(CAREER_QUESTIONS))
questions = f'''
<section id="career-questions" class="wrap ep-faq" aria-labelledby="faq-title">
  <div class="ep-faq-heading">
    <h2 id="faq-title">Career questions</h2>
    <a class="text-link" href="#join">Join Executive</a>
  </div>
  <div class="ep-faq-list">{faqs}</div>
</section>'''
def counter(num, before='', after=''):
    return f'<span data-number="{num}">{before}<span>{num:,}</span>{after}</span>'

awards = f'''
<section class="ep-awards" id="awards" aria-labelledby="awards-title">
  <div class="ep-wing"><img loading="lazy" src="media/5962.webp" alt="Austin Nice receiving his Chairman’s Club award in 2023"></div>
  <div class="ep-record">
    <h2 id="awards-title">Austin Nice</h2>
    <div>
      <h3>Agency Builder {counter(4,'#')}</h3>
      <strong>{counter(3737065,'$')}</strong>
      <p>{counter(15)} recruits <span aria-hidden="true">·</span> {counter(15,'','%')} growth</p>
    </div>
    <div>
      <h3>2023 Direct Recruiter {counter(2,'#')}</h3>
      <strong>{counter(948636,'$')}</strong>
      <p>{counter(22)} recruits</p>
    </div>
  </div>
  <div class="ep-wing"><img loading="lazy" src="media/8886.webp" alt="Austin Nice and fellow honorees on stage at the annual awards in Las Vegas"></div>
</section>'''


def render_careers(gallery, agents, join):
    return '\n'.join([banner, intro, gallery, awards, culture, agents, callout, field,
                      history, questions, join])
