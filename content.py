"""Editorial content for the local Executive Financial Partners concept."""

COMPANY = "Executive Financial Partners"
PHONE = "512-937-5135"
EMAIL = "info@efpartnersllc.com"
ADDRESS = "3571 Far West Blvd #3135, Austin, TX 78731"

PLANS = {
    "accident": {
        "example": "Put benefits toward your deductible after an injury.",
        "label": "Accident",
        "question": "What if an injury keeps me out of work?",
        "copy": "After a covered accident, benefits are paid directly to you. You can put that money toward a deductible, groceries or bills that keep coming while you’re recovering.",
        "alt": "X-ray of a collarbone injury",
    },
    "cancer": {
        "example": "Pay for travel and lodging during treatment.",
        "label": "Cancer",
        "question": "What expenses can come up during cancer treatment?",
        "copy": "When treatment means traveling to appointments or taking time off work, the costs go beyond medical bills. You decide how to use the benefits paid for a covered cancer diagnosis or treatment.",
        "alt": "A child and an adult holding a gold awareness ribbon",
    },
    "heart": {
        "example": "Keep up with household bills while you recover.",
        "label": "Heart Attack & Stroke",
        "question": "How can my family manage expenses during recovery?",
        "copy": "Recovery after a heart attack or stroke can mean time away from work for you or someone caring for you. Benefits for a covered event can help with lost income and out-of-pocket expenses.",
        "alt": "A clinician checking a patient’s blood pressure",
    },
    "hospital": {
        "example": "Cover childcare costs during a hospital stay.",
        "label": "Intensive Care & Hospital",
        "question": "What if someone in my family is hospitalized?",
        "copy": "A covered hospital or intensive care stay can leave your family with unexpected expenses. You can use benefits for uncovered medical costs or everyday needs like meals, travel and childcare.",
        "alt": "A mother cradling her newborn in the hospital",
    },
}

QUESTIONS = [
    ("Why would I need supplemental insurance if I have health insurance?",
     "Health insurance helps pay your medical bills. If an accident or illness keeps you from working, you may still have a deductible, rent or a mortgage, and other household expenses. Supplemental benefits can help you meet those costs."),
    ("Who receives the money from a claim?",
     "For a covered claim, our supplemental policies pay benefits directly to you. You decide how to use the money, whether that means covering a deductible or replacing income while you’re away from work."),
    ("Can I keep my coverage if I change jobs?",
     "If your policy is portable, you can keep it when you change jobs. Ask your agent whether you need to update how you pay your premiums."),
    ("How does return of premium work?",
     "On a policy with a return of premium feature, you may receive eligible premiums back at the end of the specified term, less any claims paid. Your agent can walk you through the timing, eligibility requirements and terms of the policy."),
]

# Directory order. For a new portrait, replace "placeholder" with "photo".
# Add intro and bio for a profile, and an approved excerpt in SPOTLIGHTS for the carousel.
LEADERS = {
    "cienna": {
        "name": "Cienna Arrieta", "role": "Market Director", "photo": "cienna-arrieta",
        "background": "Strength and conditioning coach",
        "intro": "What a Strength Coach Brings to a Sales Team",
        "bio": [
            "I was born and raised in El Paso, Texas, and attended Texas A&M, where I played four years of soccer. I graduated with a degree in motor behavior and a minor in psychology. Before starting here, I worked as the head strength coach for D1 Sports Performance for two years.",
            "This career has tested me to truly figure out who I am and who I choose to present myself to others as every day. I’ve found a team worth fighting for while pursuing work that helps others.",
        ],
    },
    "detlynd": {
        "name": "Detlynd Snow", "role": "Field Director", "since": 2023,
        "background": "Business graduate",
        "intro": "Putting a Business Degree to Work in the Field",
        "bio": [
            "I earned a degree in business at the University of Colorado before joining Executive in 2023. I live in Fort Worth, Texas.",
            "What brought me to Executive was the opportunity to build a career through hard work and consistent effort. My goal is to continue protecting families while sharing that opportunity with others.",
            "Outside of work, you’ll likely find me on the golf course, in the gym or traveling.",
        ],
    },
    "chase-pulliam": {
        "name": "Chase Pulliam", "role": "Field Director", "photo": "chase-pulliam",
    },
    "hunter-cathey": {
        "name": "Hunter Cathey", "role": "Field Director", "photo": "hunter-cathey",
    },
    "hunter-willhoite": {
        "name": "Hunter Willhoite", "role": "Field Director", "photo": "hunter-willhoite",
    },
    "blake-beaver": {
        "name": "Blake Beaver", "role": "Field Director", "photo": "blake-beaver",
    },
    "chandlar-ifft": {
        "name": "Chandlar Ifft", "role": "Field Director", "photo": "chandlar-ifft",
    },
    "kait-schwan": {
        "name": "Kait Schwan", "role": "Field Director", "photo": "kait-schwan",
    },
}

# Only complete profiles have routes. Keep Austin's supplied figures in his biography.
TEAM = {
    "austin": {
        "name": "Austin Nice", "role": "Founder", "photo": "austin-nice",
        "intro": "From the Field to Founding Executive Financial Partners",
        "bio": [
            "Austin lives in Austin, TX, and began his career with Family Heritage in July 2019. A graduate of Augustana College with a Bachelor of Science in Finance and Marketing, Austin was also a four-year collegiate athlete (football)—an experience that helped shape the discipline, competitiveness, and work ethic he brings to his career today.",
            "Austin chose this career for the opportunity to achieve financial independence, build long-term residual income, and create a future driven by performance. He values the flexibility he has earned, being rewarded for the value he creates, and representing products that make a meaningful difference for individuals, families, and businesses.",
            "Austin has sold more than $1.7 million in personal premium and currently ranks 38th All-Time in Top First-Year sales performance. In 2023, he finished as the #2 recruiter in the company and has consistently developed top talent, with more than half of his team ranking among the top 140 producers nationwide each year.",
            "Austin Nice got his start as a sales agent. In 2019, he founded Executive Financial Partners in Austin, Texas, to give others the chance to build a career helping families.",
            "Today, Austin serves as a Regional Director and leads the Executive team, a top-performing sales team and one of the top three teams company-wide. What makes the Executive team especially unique is that the majority of its agents have no prior background in sales or insurance, a testament to the strength of its culture, training, and commitment to developing people. One of Austin’s greatest passions is helping others reach their full potential while achieving greater freedom and financial independence through their careers.",
            "One of the most rewarding parts of Austin’s job is watching agents grow into leaders. Before joining the team, Cienna Arrieta spent two years coaching athletes at D1 Sports Performance. Today she’s a market director.",
            "Detlynd Snow joined in 2023 after earning a business degree at the University of Colorado. As a field director, he wants to give others the same chance to build a career helping families.",
            "Austin is married to his wife Ashley and together they have a daughter named Harper. Outside of work, he enjoys working out, spending time with friends and family, and wake surfing on Lake Travis.",
        ],
    },
    **{key: person for key, person in LEADERS.items() if person.get("bio") and person.get("intro")},
    "haley": {
        "name": "Haley Bowlin", "role": "Operations Manager",
        "intro": "From Travel Nursing to Agency Operations",
        "bio": [
            "I’m originally from Central Illinois, where I received my Bachelor of Science in Nursing from Illinois State University. I worked as a registered nurse in Colorado and then as a travel nurse in Washington, Arizona and Texas.",
            "I started working with Executive in 2022. My favorite part about the Executive team is the lifelong friendships I’ve made. I love working alongside such a disciplined group of people and helping them achieve their goals every day.",
        ],
    },
    "ashley": {
        "name": "Ashley P.", "role": "HR Manager",
        "intro": "An Unexpected Path Through Real Estate and Education",
        "bio": [
            "I live in a small town just outside Austin, Texas, with my husband and three kids. I earned a bachelor’s degree in business administration, majoring in marketing and management. I spent six years in real estate and also worked in education before joining Executive.",
            "My favorite things about Executive are what the company stands for and the people I’m surrounded by. When I’m not working, you can find me by a ball field cheering on my kids or doing yoga with my friends.",
        ],
    },
    "chase": {
        "name": "Chase W.", "role": "Executive Recruiter", "photo": "chase-white-31adb796",
        "intro": "Finding a Place in Recruiting After Studying Biology",
        "bio": [
            "I graduated from Texas State University in 2022 with a bachelor’s degree in biology. As an undergraduate, I planned to pursue medicine. I began working with Executive in 2022.",
            "I chose Executive for the culture, work-life balance and opportunities to grow. My favorite part about this team is that it truly feels like family and everyone wants what’s best for you.",
        ],
    },
}

# Optional local media, relative to static/assets. Supply both files together.
# Films use {title, video, captions, poster}. Respect the supplied clip order.
CAREER_FILM = {
    "title": "Return of Premium with Austin", "video": "field-visit.mp4",
    "poster": "field-visit", "captions": "field-visit.vtt",
}
TEAM_FILM = None
FOUNDER_FILM = None
CAREER_OVERVIEW = []
# Preview copy only. The supplied chapter sequence supersedes these stills.
COV_PREVIEWS = [
    ("Who we are", "team-event", "At Executive Financial Partners, we help families and business owners understand how supplemental insurance works alongside a health plan."),
    ("Company history", "awards", "Austin Nice started in sales. In 2019, he founded Executive Financial Partners in Austin, Texas, to give other agents a chance to build a career serving families."),
    ("The perfect fit", "austin-lake", "Cienna coached athletes before she joined Executive. Detlynd came to the team with a business degree. Both now lead agents who work directly with families."),
    ("What we offer", "austin-hero", "Our agents explain accident, cancer, heart attack and stroke coverage, as well as intensive care and hospital benefits. They help families compare plans and decide what fits."),
]
PREMIUM_FILMS = []
TEAM_PHOTOS = [("home-team-event", "Executive Financial Partners at a Globe Life event")]
TEAM_VOICES = {
    "haley": "My favorite part about the Executive team is the lifelong friendships I’ve made.",
    "cienna": "I’ve found a team worth fighting for while pursuing work that helps others.",
    "detlynd": "My goal is to continue protecting families while sharing that opportunity with others.",
}
OFFICE = ["haley", "ashley", "chase"]
SPOTLIGHTS = {
    "austin": "I truly love serving our clients with a product that actually helps people.",
    "detlynd": "What brought me to Executive Financial Partners was the opportunity to build a career through hard work and consistent effort.",
    "cienna": "Day in and day out I approach each business with a fire in my belly and love in my heart to be there for them on their worst day.",
}
AGENTS = [key for key in LEADERS if key in TEAM and SPOTLIGHTS.get(key)]
TESTIMONIALS = [
    ("Karen D.", "Colorado", "Purchasing this cancer insurance policy was the smartest move I've ever made. My disability policy ran out long ago, yet my illness and treatments continue. These benefits have truly meant the difference between bankruptcy and survival."),
    ("Michelle H.", "Michigan", "My husband thought this insurance was unnecessary since I was active duty military and our Tricare covered everything. […] we had to make an ICU claim when our twins were born over 3 months premature and were in the NICU for 85 days."),
    ("Jesse J.", "Texas", "I just got my refund of all my premiums paid after 11 years of owning my cancer and intensive care policies. Thankfully, I never had to file a claim on these policies."),
]
VALUES = [
    ("Ownership", "“It is my responsibility.” We create and follow our plans. We hold ourselves and each other accountable for the work we commit to."),
    ("Growth", "“Progress, not perfection.” We set goals that challenge us, both at work and in our personal lives, and hold ourselves accountable for the steps it takes to reach them."),
    ("Service", "“How can I help others?” We come prepared to serve our clients and generously share our time, knowledge and resources with each other."),
]

# Keep routes and the short list of plan options stable across the site.
PLAN_PAGES = {
    "accident": {
        "slug": "accident-insurance", "title": "Accident insurance",
        "lead": "A fall can mean a trip to the emergency room and time away from work. Supplemental accident insurance pays a benefit directly to you for injuries or services covered by your policy.",
        "scenario": "Suppose you break your wrist and need follow-up visits. Your health plan may pay part of the bill. You could use an accident benefit for your share of the cost or for rides to appointments while you can’t drive.",
        "questions": [
            ("Does every injury qualify?", "The policy defines the accidents, injuries and treatments it covers. Ask about exclusions and whether you need to receive treatment within a certain time after the accident."),
            ("How much would I receive?", "Ask an agent to show you the benefit schedule for a specific injury and any limits on follow-up care. Your medical bill alone won’t tell you the amount of a benefit."),
        ],
    },
    "cancer": {
        "slug": "cancer-insurance", "title": "Cancer insurance",
        "lead": "Supplemental cancer insurance can help with expenses that come with a covered diagnosis or treatment, including costs your health plan may leave to you.",
        "scenario": "If the closest treatment center is hours from home, you might need a hotel near the clinic or someone to pick up your children. You decide whether to put a benefit toward those expenses or your medical bills.",
        "questions": [
            ("When would a cancer policy pay?", "That depends on the diagnosis, the treatment and the terms of your policy. Ask an agent which events qualify and whether there is a waiting period."),
            ("Can I use the money for travel?", "Yes. Once you receive a benefit for a covered claim, you can use it for travel or lodging. The trip itself does not establish eligibility for a claim."),
        ],
    },
    "heart": {
        "slug": "heart-attack-stroke-insurance", "title": "Heart attack and stroke insurance",
        "lead": "A covered heart attack or stroke can interrupt more than one paycheck if a family member takes time off to help. Supplemental benefits can help with bills while you recover.",
        "scenario": "If a spouse takes unpaid leave to drive you to rehabilitation appointments, your household income may drop for a few weeks. A benefit paid directly to you could help with the mortgage or groceries during that time.",
        "questions": [
            ("Which heart conditions are covered?", "Policies have specific definitions for a qualifying heart attack or stroke. Ask to see those definitions and any exclusions before choosing coverage."),
            ("Can I put a benefit toward rehabilitation?", "You can choose to put a payment toward rehabilitation expenses or use it for other household needs. Ask your agent which events trigger payment under the plan."),
        ],
    },
    "hospital": {
        "slug": "hospital-indemnity-insurance", "title": "Hospital and intensive care insurance",
        "lead": "A hospital stay can bring extra costs even with health insurance. Ask about supplemental benefits for a covered hospital admission or time in an intensive care unit.",
        "scenario": "If your child stays in the hospital, you may need to take time off work and arrange care for other children at home. You can put a benefit toward childcare, parking or meals near the hospital.",
        "questions": [
            ("Are hospital and intensive care benefits the same?", "The terms can differ. Ask the agent to compare what qualifies as a hospital admission with what qualifies as an intensive care stay under each plan."),
            ("Does an emergency room visit count as admission?", "An emergency room visit may not meet a policy’s admission requirement. Ask how the plan treats observation, inpatient admission and intensive care, and whether any time limits apply."),
        ],
    },
}

FIELD_WORK = [
    ("Meeting a family", "Ask which bills would be hardest to cover on one paycheck. Give the family time to talk it over. Their answer sets the direction for the rest of the conversation."),
    ("Explaining the options", "Using their example, walk through a policy together. Point out when it pays, what it excludes and how the family could use a benefit."),
    ("Working with the team", "If a question gives you pause, bring it back to the team. Talk through how a colleague would approach it, then follow up with the family."),
]
CAREER_QUESTIONS = [
    ("What kind of sales role is this?", "Our outside sales agents meet with people to discuss supplemental insurance and help them compare plans. They explain what a policy covers and how the benefits could help a family."),
    ("Have agents joined from other fields?", "Yes. Cienna Arrieta spent two years as a head strength coach before joining Executive. She’s now a market director."),
    ("How do I find out about licensing, training and pay?", "Tell our recruiting team where you’d like to work. Ask which license you’d need, what training is available and how you’d be paid for the role you’re considering."),
    ("How can I talk to someone on the team?", "Email info@efpartnersllc.com or call 512-937-5135 and ask for recruiting. Include your city and state so the team knows where you’d like to work."),
]

PREMIUM_QUESTIONS = [
    ("How do claims affect the amount?", "A policy may subtract benefits already paid from eligible premiums. Ask for examples with and without a claim so you can see how the calculation works."),
    ("What if I cancel or change coverage?", "Check the policy term and any conditions for keeping the benefit. Ask what would happen if you changed coverage or ended the policy early."),
    ("Is this available on every plan?", "Availability and conditions vary by policy and location. An agent can show you whether the feature is included in the plan you’re considering."),
]

# Slideshow order and vertical focus. The last photo also flanks the opening slide.
CAREER_PHOTOS = [
    ("0010", "The Executive team dressed for an evening out", 54),
    ("2383", "Colleagues together on a boat in the sunshine", 50),
    ("5960", "The Executive team on stage at the Annual Awards Ceremony", 50),
    ("6323", "The team outside the stadium entrance", 54),
    ("0879", "Teammates on the water with the city skyline behind them", 54),
    ("8886", "President’s Club award presentation in Las Vegas", 56),
    ("9253", "Colleagues in front of a blue star backdrop", 33),
    ("group", "Team members under a red, white and blue balloon arch", 48),
    ("8417", "Two team members at a Texas Rangers game", 36),
    ("5962", "Chairman’s Club presentation at the 2023 Annual Awards Ceremony", 56),
    ("7626", "Two colleagues dressed for an evening event", 17),
    ("6905", "The team inside the stadium concourse", 50),
    ("2395", "Two colleagues on a boat at sunset", 27),
    ("5569", "The audience watching the awards presentation", 56),
    ("1054", "Austin Nice recognized on stage", 45),
    ("0315", "Team members in red at a baseball game", 52),
    ("8119", "The team gathered on a terrace overlooking the hills at sunset", 75),
    ("8753", "Teammates joining hands on a beach volleyball court", 50),
]


# Short headings and illustration keys for the three panels on each plan.
PLAN_TOPICS = {
    "accident": [
        ('Time off', 'After an injury', 'calendar'),
        ('Coverage', 'Qualifying injuries', 'policy'),
        ('Benefits', 'Amounts and limits', 'receipt'),
    ],
    "cancer": [
        ('Treatment', 'Costs away from home', 'care'),
        ('Coverage', 'When a policy pays', 'policy'),
        ('Travel', 'Trips to the clinic', 'travel'),
    ],
    "heart": [
        ('Recovery', 'Household expenses', 'recovery'),
        ('Coverage', 'Qualifying conditions', 'policy'),
        ('Rehab', 'Care after treatment', 'care'),
    ],
    "hospital": [
        ('A hospital stay', 'Costs for your family', 'hospital'),
        ('Benefits', 'Hospital and ICU care', 'receipt'),
        ('Admission', 'Emergency room visits', 'care'),
    ],
}
