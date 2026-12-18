"""Seed the database with the English SVPCET Technex 2026 knowledge base."""

from app.database import Base, SessionLocal, engine
from app.models import ConversationLog, KnowledgeCategory, KnowledgeEntry

CATEGORIES = [
    ("Greetings", "Welcome messages, bot capabilities, and farewells"),
    ("Technex Overview", "General Technex 2026 dates, venue, college info, and registration"),
    ("Events List", "Overview of all 13 events and event categories"),
    ("Event Details", "Detailed descriptions, team sizes, fees, and prizes for each event"),
    ("Venues & Rounds", "Venue, format, and total rounds for every Technex event"),
    ("Mentors & Faculty", "Leadership, faculty coordinators, and student mentors"),
    ("Core Team & Portfolios", "Technex organizing portfolios, heads, co-heads, members, branches, and years"),
    ("Event Coordinators", "Student coordinators and contact info for each event"),
    ("Workshops & Sponsors", "Workshops, partners, sponsors, and distinguished guests"),
    ("Redirects", "Polite redirection for non-Technex college or off-topic questions"),
]

ENTRIES = [
    # -------------------------------------------------------------------------
    # GREETINGS & HELP
    # -------------------------------------------------------------------------
    {
        "category": "Greetings",
        "question": "Hello, who are you and what can you do?",
        "answer_en": (
            "Hello! I am the voice assistant for Technex 2026 at St. Vincent Pallotti College of Engineering and Technology, Nagpur. "
            "Technex takes place on 19 and 20 December 2026. You can ask me in English about all 13 events, "
            "their venues and total rounds, registration fees, prize pools, or our mentors, faculty, and student coordinators."
        ),
        "keywords": (
            "hello, hi, hey, good morning, good afternoon, good evening, who are you, what can you do, help, introduce yourself"
        ),
    },
    {
        "category": "Greetings",
        "question": "Thank you, goodbye!",
        "answer_en": "You're welcome! Best of luck for Technex 2026 at SVPCET Nagpur. Feel free to ask anytime!",
        "keywords": "thank you, thanks, bye, goodbye",
    },

    # -------------------------------------------------------------------------
    # TECHNEX OVERVIEW & COLLEGE INFO
    # -------------------------------------------------------------------------
    {
        "category": "Technex Overview",
        "question": "What is Technex 2026?",
        "answer_en": (
            "Technex 2026 is the 20th edition of the flagship National Level Annual Technical Festival of "
            "St. Vincent Pallotti College of Engineering and Technology, Nagpur. Started in 2007, it is Central India's "
            "largest science and technology fest, featuring 13 mega events across hardware, software, AI, robotics, "
            "cybersecurity, esports, design, and entrepreneurship, with over 3,000 participants nationwide."
        ),
        "keywords": (
            "what is technex, technex, technex 2026, technex 26, about technex, 20th edition, tech fest, technical festival"
        ),
    },
    {
        "category": "Technex Overview",
        "question": "When is Technex 2026 scheduled?",
        "answer_en": (
            "The main Technex 2026 festival is scheduled for 19 and 20 December 2026 at SVPCET Nagpur. "
            "APEX CTF Round 1 online qualifier was scheduled for 9 and 10 December, and Coastal Clash 3.0 was scheduled for 18 and 19 December. "
            "DesignX Studio has a 6-day format consisting of a 4-day workshop and a 2-day competition."
        ),
        "keywords": (
            "when is technex, technex dates, event dates, schedule, 19 december, 20 december, 19-20 dec"
        ),
    },
    {
        "category": "Technex Overview",
        "question": "Where is the venue of Technex 2026 and SVPCET campus?",
        "answer_en": (
            "Technex 2026 is hosted at St. Vincent Pallotti College of Engineering and Technology, "
            "located at Gavsi Manapur, Wardha Road, Nagpur, 441108, Maharashtra. "
            "Some events also conduct their Round 1 qualifiers online or in hybrid mode before the on-campus rounds."
        ),
        "keywords": (
            "where is technex, technex venue, venue, campus address, college address, college location, svpcet address, svpcet location, wardha road, gavsi manapur, nagpur"
        ),
    },
    {
        "category": "Technex Overview",
        "question": "Tell me about St. Vincent Pallotti College of Engineering and Technology",
        "answer_en": (
            "St. Vincent Pallotti College of Engineering and Technology, or SVPCET, was established in 2004 by the Nagpur Pallottine Society. "
            "Located on Wardha Road, Nagpur, it is a NAAC A Grade accredited institution affiliated with Rashtrasant Tukadoji Maharaj Nagpur University "
            "and approved by AICTE and DTE Mumbai. Its vision is to develop a knowledge-based society with clarity of thoughts and charity at heart."
        ),
        "keywords": (
            "svpcet, st vincent pallotti, pallotti college, about college, college info, college history, naac grade, rtmnu, vision, mission"
        ),
    },
    {
        "category": "Technex Overview",
        "question": "How can I register for Technex 2026 events and what is the website?",
        "answer_en": (
            "You can register through the official website technexsvpcet.com. "
            "Four events—Hack The Hardware, Hackathon, APEX CTF, and Agentic Arena—have registration links on Unstop, "
            "while the other nine events—Envision, Vortex, Gamers Conquest 3.0, BIZCON, Coastal Clash, Robo Sumo, Overdrive, TECHQUEST, and DesignX Studio—use direct on-site registration at technexsvpcet.com."
        ),
        "keywords": (
            "register, registration, how to register, registration link, official website, unstop, portal, technexsvpcet, apply for technex"
        ),
    },
    {
        "category": "Technex Overview",
        "question": "How can I contact the Technex 2026 organizing team?",
        "answer_en": (
            "You can email the Technex team at technex@stvincentngp.edu.in or visit the contact page on technexsvpcet.com. "
            "You can also reach the main student coordinators: Lalit Rathod at 74989 46090, or Kevin Fernandes at 75592 55606."
        ),
        "keywords": (
            "contact technex, technex email, technex phone, helpline, contact info, contact details, how to contact"
        ),
    },

    # -------------------------------------------------------------------------
    # EVENTS LIST & CATEGORIES
    # -------------------------------------------------------------------------
    {
        "category": "Events List",
        "question": "What are all the events being organized in Technex 2026?",
        "answer_en": (
            "Technex 2026 features 13 major events across diverse tech arenas: "
            "Hack The Hardware, Hackathon, Envision, Vortex, Gamers Conquest 3.0, APEX CTF, "
            "BIZCON 2026, Coastal Clash 3.0, Robo Sumo, Overdrive, TECHQUEST 2k26, Agentic Arena, and DesignX Studio."
        ),
        "keywords": (
            "all events, events list, what events, events organized, competitions, 13 events, arenas, list of events"
        ),
    },
    {
        "category": "Events List",
        "question": "What coding, AI, cybersecurity, and software events are in Technex 2026?",
        "answer_en": (
            "For coding, AI, and cybersecurity enthusiasts, Technex 2026 has five events: "
            "Hackathon (24-hour software hackathon), Agentic Arena (24-hour Agentic AI hackathon), "
            "Envision (4-round AI and Data Science datathon), APEX CTF (cybersecurity Capture The Flag with a 5 lakh rupee prize pool), "
            "and TECHQUEST 2k26 (a technical QR treasure hunt and coding breakout)."
        ),
        "keywords": (
            "coding events, software events, ai events, cybersecurity events, datathon, programming events"
        ),
    },
    {
        "category": "Events List",
        "question": "What robotics, hardware, and marine events are in Technex 2026?",
        "answer_en": (
            "For robotics and hardware builders, Technex 2026 offers four events: "
            "Hack The Hardware (national hardware innovation challenge with IEEE), "
            "Robo Sumo (robot versus robot arena combat), "
            "Overdrive (multi-terrain robotics racing), "
            "and Coastal Clash 3.0 (RC boat designing and water racing with an included workshop and kit)."
        ),
        "keywords": (
            "robotics events, hardware events, marine events, robot events, racing events"
        ),
    },
    {
        "category": "Events List",
        "question": "What gaming, esports, design, and business events are in Technex 2026?",
        "answer_en": (
            "For gaming, business, and design, Technex 2026 includes: "
            "Vortex (5v5 Valorant esports tournament), "
            "Gamers Conquest 3.0 (BGMI squad battle royale and Real Cricket 24, with free entry), "
            "BIZCON 2026 (startup conclave and entrepreneurship challenge), "
            "and DesignX Studio (6-day Autodesk Revit and Fusion BIM and 3D visualization workshop and competition)."
        ),
        "keywords": (
            "gaming events, esports events, business events, startup events, design events"
        ),
    },
    {
        "category": "Events List",
        "question": "What are the prize pools across Technex 2026 events?",
        "answer_en": (
            "Technex 2026 offers huge prize pools across all 13 events, led by APEX CTF with 5 lakh rupees, "
            "Hackathon and Overdrive with 80,000 rupees each, Hack The Hardware and Gamers Conquest 3.0 with 70,000 rupees each, "
            "Vortex and Coastal Clash with up to 60,000 rupees, Envision, BIZCON, and Robo Sumo with 50,000 rupees each, "
            "Agentic Arena with 40,000 rupees, TECHQUEST with 30,000 rupees, and DesignX Studio with 20,000 rupees."
        ),
        "keywords": (
            "prize pool, total prize, prize money, winning amount, rewards, cash prize"
        ),
    },

    # -------------------------------------------------------------------------
    # MENTORS, FACULTY, LEADERSHIP & CORE TEAM
    # -------------------------------------------------------------------------
    {
        "category": "Mentors & Faculty",
        "question": "Who are the Director and Principal of SVPCET?",
        "answer_en": (
            "Dr. Fr. Paul Chandrankunnel is the Director of St. Vincent Pallotti College of Engineering and Technology, "
            "and Dr. Prashant B. Maheshwary is the Principal of SVPCET."
        ),
        "keywords": (
            "principal, director, college principal, svpcet principal, svpcet director, head of college, paul chandrankunnel, prashant maheshwary"
        ),
    },
    {
        "category": "Mentors & Faculty",
        "question": "Who are the faculty coordinators and faculty mentors for Technex 2026?",
        "answer_en": (
            "The Technex 2026 faculty coordinators are: "
            "Prof. Shankar G. Gadhve as Faculty Coordinator, email sgadve@stvincentngp.edu.in; "
            "Dr. Deepali K. Borakhede as Junior Technex Faculty Coordinator, email dborakhade@stvincentngp.edu.in; "
            "and Dr. Suyog U. Dhote as Faculty Co-coordinator, email sdhote@stvincentngp.edu.in."
        ),
        "keywords": (
            "faculty, faculty members, faculty coordinators, faculty mentors, teachers, professors, shankar gadhve, deepali borakhede, suyog dhote"
        ),
    },
    {
        "category": "Mentors & Faculty",
        "question": "Who are the student mentors for Technex 2026?",
        "answer_en": (
            "The student mentors for Technex 2026 are Vaibhav Varma, Kartik Rao Barnala, Gunjan Dhore, "
            "Bhumika Verma, Kelvin Cherian, and Om Gawande, who serves as the Media Mentor."
        ),
        "keywords": (
            "mentors, student mentors, technex mentors, vaibhav varma, kartik rao, gunjan dhore, bhumika verma, kelvin cherian, om gawande"
        ),
    },
    {
        "category": "Mentors & Faculty",
        "question": "Who are the overall lead coordinators and core team of Technex 2026?",
        "answer_en": (
            "The Technex 2026 Lead Team includes overall Coordinators Lalit Rathod and Kevin Fernandes; "
            "Co-Coordinators Dhanshri Wanjari and Swadhin Upadhyay; "
            "and Operations and People Strategist Lead Yug Thakur with Co-Lead Vedant Ghatole."
        ),
        "keywords": (
            "lead team, overall coordinators, main coordinators, student coordinators, core team, lalit rathod, kevin fernandes, dhanshri wanjari, swadhin upadhyay, yug thakur, vedant ghatole"
        ),
    },
    {
        "category": "Mentors & Faculty",
        "question": "Who is in the Technex 2026 website team?",
        "answer_en": (
            "Website portfolio: Nikita Bhushanwar (Head, CSE, 3rd year), "
            "Ved Korde (Co-Head, CSE CS, 3rd year), "
            "Harsh Selsurkar (Member, IT, 3rd year), "
            "Preshit Dhiraj Borkar (Member, CSE, 2nd year), "
            "and Harsh Lokhande (Member, CSE DS, 2nd year)."
        ),
        "keywords": (
            "website team, web team, developers, website head, nikita bhushanwar, ved korde, harsh selsurkar, harsh lokhande, preshit borkar"
        ),
    },

    # -------------------------------------------------------------------------
    # WORKSHOPS, SPONSORS & DISTINGUISHED GUESTS
    # -------------------------------------------------------------------------
    {
        "category": "Workshops & Sponsors",
        "question": "Are there any workshops in Technex 2026?",
        "answer_en": (
            "On the official website, the standalone Workshops page is marked Coming Soon. "
            "However, three events already include dedicated workshops: DesignX Studio features a 4-day hands-on Autodesk Revit and Fusion workshop, "
            "Coastal Clash 3.0 includes an RC boat building and ESP-32 electronics workshop, and BIZCON 2026 includes Business and Marketing Strategy workshops."
        ),
        "keywords": "workshops, workshop, bootcamp, masterclass, training",
    },
    {
        "category": "Workshops & Sponsors",
        "question": "Who are the sponsors and partners of Technex 2026?",
        "answer_en": (
            "The main Technex sponsors page is currently marked Coming Soon, with sponsorship inquiries open. "
            "For APEX CTF specifically, the confirmed partners and sponsors are CTF7, TryHackMe, dot xyz, ThunderCipher, Campfire Security, Abakus, and Simi Electronic. "
            "Also, Hack The Hardware collaborates with IEEE Nagpur Sub-Section, Hackathon with CSI SVPCET, and APEX CTF with ACM SVPCET."
        ),
        "keywords": "sponsors, partners, collaborators, ieee, csi, acm, tryhackme, ctf7",
    },
    {
        "category": "Workshops & Sponsors",
        "question": "Who are the previous distinguished guests of Technex?",
        "answer_en": (
            "Previous editions of Technex have welcomed distinguished guests including Dr. Shankar S Mantha, Former AICTE Chairman; "
            "Dr. Kavi Arya, Founder of E-Yantra and Professor at IIT Bombay; Dr. Pratap Khanwilkar, CEO of Ignition Key USA; "
            "and Dr. Ravinder Singhal, Additional Director General of Police."
        ),
        "keywords": "guests, distinguished guests, chief guest, past guests, speakers",
    },

    # -------------------------------------------------------------------------
    # EVENT 01: HACK THE HARDWARE
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about Hack The Hardware",
        "answer_en": (
            "Hack The Hardware is a national hardware innovation challenge organized in collaboration with IEEE Nagpur Sub-Section. "
            "Teams of 2 to 4 members build solutions using embedded systems, robotics, automation, agriculture, or disaster safety. "
            "Round 1 is free, Round 2 costs 500 rupees per team, and the prize pool is 70,000 rupees. Registration is on Unstop."
        ),
        "keywords": (
            "hack the hardware, hardware challenge, hardware hackathon, hardware event, ieee event, hack the hardware fee, hack the hardware prize"
        ),
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Hack The Hardware?",
        "answer_en": (
            "Hack The Hardware has 2 rounds in hybrid mode. Round 1 is an online screening where teams submit a PPT or PDF with a simulation or demo video. "
            "Round 2 is held on-campus at SVPCET Nagpur on 19 and 20 December 2026, where shortlisted teams receive industry problem statements about 5 days prior and defend a working prototype before the jury."
        ),
        "keywords": (
            "hack the hardware rounds, hack the hardware total rounds, hack the hardware venue, how many rounds in hack the hardware, where is hack the hardware, hack hardware rounds, hack hardware venue"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Hack The Hardware?",
        "answer_en": (
            "The coordinators for Hack The Hardware are Arpit Kharwade at 9156867498, "
            "Shravani Bobde at 8530080205, and Vedant Bhaganagare at 8999078014."
        ),
        "keywords": (
            "hack the hardware coordinators, hack the hardware coordinator, hack hardware coordinator, arpit kharwade, shravani bobde, vedant bhaganagare"
        ),
    },

    # -------------------------------------------------------------------------
    # EVENT 02: HACKATHON
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about the Hackathon event",
        "answer_en": (
            "The Technex Hackathon, organized with the CSI SVPCET Student Chapter, is a national-level 24-hour software hackathon "
            "for undergraduate students in teams of 3 to 5 members. Domains include AI and ML, Sustainability, HealthTech, EdTech, Cybersecurity, and Open Innovation. "
            "Round 1 is free, Round 2 costs 600 rupees per team, and the prize pool is 80,000 rupees. Register on Unstop."
        ),
        "keywords": (
            "hackathon, software hackathon, csi hackathon, 24 hour hackathon, hackathon fee, hackathon prize"
        ),
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Hackathon?",
        "answer_en": (
            "The Hackathon has 3 stages. Round 1 is an online PPT ideation submission, where the top 50 teams qualify. "
            "Round 2 is the 24-hour on-campus hackathon at SVPCET Nagpur on 19 and 20 December 2026, where teams build a working prototype on an industry problem statement. "
            "Round 3 is the final evaluation and live presentation before the judging panel."
        ),
        "keywords": (
            "hackathon rounds, hackathon total rounds, hackathon venue, hackathon stages, how many rounds in hackathon, where is hackathon"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Hackathon?",
        "answer_en": (
            "The coordinators for Hackathon are Arpit Tiwari at 8390218889 and Tanushri Kalaskar at 9764027188."
        ),
        "keywords": "hackathon coordinators, hackathon coordinator, arpit tiwari, tanushri kalaskar",
    },

    # -------------------------------------------------------------------------
    # EVENT 03: ENVISION
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about Envision",
        "answer_en": (
            "Envision is a hybrid AI and Data Science datathon challenge for teams of 2 to 4 members. "
            "The entry fee is 350 rupees for a duo, 400 rupees for a trio, and 450 rupees for a squad of four, with a prize pool of 50,000 rupees. "
            "Note that Kaggle, pre-trained data, and pre-trained models are strictly prohibited. Register on technexsvpcet.com."
        ),
        "keywords": (
            "envision, datathon, data science challenge, envision fee, envision prize"
        ),
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Envision?",
        "answer_en": (
            "Envision runs in hybrid mode at SVPCET Nagpur with a total of 4 rounds: "
            "Round 1 is Data Scraping and Exploratory Data Analysis; Round 2 is Data Visualization with a GitHub repo and report; "
            "Round 3 is building Deep Learning models and AI solutions with a Jupyter notebook and PPT; "
            "and Round 4 is the Final Jury Evaluation and live demonstration."
        ),
        "keywords": (
            "envision rounds, envision total rounds, envision venue, how many rounds in envision, where is envision"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Envision?",
        "answer_en": "The coordinators for Envision are Abhinav Singh at 7887387652 and Yash Lute at 7387091508.",
        "keywords": "envision coordinators, envision coordinator, abhinav singh, yash lute",
    },

    # -------------------------------------------------------------------------
    # EVENT 04: VORTEX
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about Vortex",
        "answer_en": (
            "Vortex is Technex 2026's 5-versus-5 Valorant esports tournament held on 19 and 20 December 2026. "
            "Each team needs 5 players with an entry fee of 500 rupees per team, competing for a 60,000 rupee prize pool. "
            "Register at technexsvpcet.com."
        ),
        "keywords": "vortex, valorant, valorant tournament, vortex fee, vortex prize",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Vortex?",
        "answer_en": (
            "Vortex is hosted at SVPCET Nagpur across 4 single-elimination stages: "
            "Round 1 Knockout Stage among around 56 teams, Round 2 Knockout Progression, Semi-Finals, "
            "and the Grand Finale on 20 December 2026 with live streaming."
        ),
        "keywords": (
            "vortex rounds, vortex total rounds, vortex venue, valorant rounds, valorant venue, how many rounds in vortex, where is vortex"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Vortex?",
        "answer_en": "The coordinators for Vortex are Alan Biju at 9643728841 and Sneha Agrawal at 8080550340.",
        "keywords": "vortex coordinators, vortex coordinator, valorant coordinator, alan biju, sneha agrawal",
    },

    # -------------------------------------------------------------------------
    # EVENT 05: GAMERS CONQUEST 3.0
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about Gamers Conquest 3.0",
        "answer_en": (
            "Gamers Conquest 3.0 is Technex's mobile esports flagship on 19 and 20 December 2026 featuring BGMI for 4-player squads "
            "and Real Cricket 24 for solo 1-versus-1 players. Entry is completely free for both games, with a total prize pool of 70,000 rupees. "
            "Participants must bring their own charged mobile devices and valid ID."
        ),
        "keywords": (
            "gamers conquest, gamer conquest, bgmi, real cricket 24, rc24, mobile gaming"
        ),
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Gamers Conquest 3.0?",
        "answer_en": (
            "Gamers Conquest 3.0 takes place over 2 main stages on 19 and 20 December at SVPCET Nagpur. "
            "On Day 1, 19 December, BGMI holds online and offline qualifiers to pick the top 16 squads, while Real Cricket 24 plays 2-over knockout rounds. "
            "On Day 2, 20 December, the top 16 BGMI squads play 6 offline Grand Finals matches at SVPCET across Erangel, Rondo, and Miramar, alongside the RC24 Semi-Finals and Final."
        ),
        "keywords": (
            "gamers conquest rounds, gamers conquest venue, bgmi rounds, bgmi venue, rc24 rounds, how many rounds in gamers conquest, where is gamers conquest"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Gamers Conquest 3.0?",
        "answer_en": "The coordinators for Gamers Conquest 3.0 are Yug Meshram at 9921143282 and Shreyash Tiwari at 9623719736.",
        "keywords": "gamers conquest coordinators, bgmi coordinator, yug meshram, shreyash tiwari",
    },

    # -------------------------------------------------------------------------
    # EVENT 06: APEX CTF
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about APEX CTF",
        "answer_en": (
            "APEX CTF, organized with the ACM SVPCET Student Chapter, is a multi-domain cybersecurity Capture The Flag competition "
            "covering Cryptography, Web Security, Reverse Engineering, Binary Exploitation, OSINT, Digital Forensics, Android, and Hardware. "
            "Teams of 2 to 4 members compete for a massive 5 lakh rupee prize pool. Round 1 is free and Round 2 costs 300 rupees per team on Unstop."
        ),
        "keywords": (
            "apex ctf, ctf, capture the flag, cybersecurity event, cyber event, acm ctf, apex ctf fee, apex ctf prize"
        ),
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for APEX CTF?",
        "answer_en": (
            "APEX CTF has 2 rounds. Round 1 is an 8-hour online qualifier on the CTF7 platform from 6 PM on 9 December to 2 AM on 10 December 2026. "
            "Round 2 is a 24-hour offline Final Arena at SVPCET Nagpur starting 11 AM on 19 December until 11 AM on 20 December 2026."
        ),
        "keywords": (
            "apex ctf rounds, apex ctf total rounds, apex ctf venue, ctf rounds, ctf venue, how many rounds in apex ctf, where is apex ctf"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for APEX CTF?",
        "answer_en": "The coordinators for APEX CTF are Rishi Walokar at 9373334727 and Zubiya Khushgil Khan at 8668260665.",
        "keywords": "apex ctf coordinators, ctf coordinator, rishi walokar, zubiya khushgil khan",
    },

    # -------------------------------------------------------------------------
    # EVENT 07: BIZCON 2026
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about BIZCON 2026",
        "answer_en": (
            "BIZCON 2026 is a national-level startup conclave and entrepreneurship competition on 19 and 20 December 2026, "
            "including Business and Marketing Strategy workshops and Investor Connect opportunities. "
            "Teams of 2 to 4 members are required; solo entry is not allowed. The fee is 299 rupees for 2 members, 349 for 3, and 399 for 4, with a 50,000 rupee prize pool."
        ),
        "keywords": "bizcon, startup conclave, entrepreneurship, shark tank, bizcon fee, bizcon prize",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for BIZCON 2026?",
        "answer_en": (
            "BIZCON 2026 is held at SVPCET Nagpur across 3 rounds: "
            "Round 1 is Product Marketing and Brand Advertising where teams create a brand ad video; "
            "Round 2 is the Business Situation Round testing market decision-making; "
            "and Round 3 is the Final Business Evaluation pitch before an expert jury."
        ),
        "keywords": (
            "bizcon rounds, bizcon total rounds, bizcon venue, how many rounds in bizcon, where is bizcon"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for BIZCON 2026?",
        "answer_en": "The coordinators for BIZCON 2026 are Abel Koshy at 9284996092 and Vishwesh Shanware at 8999134352.",
        "keywords": "bizcon coordinators, bizcon coordinator, abel koshy, vishwesh shanware",
    },

    # -------------------------------------------------------------------------
    # EVENT 08: COASTAL CLASH 3.0
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about Coastal Clash 3.0",
        "answer_en": (
            "Coastal Clash 3.0 is an offline RC Boat Designing and Racing competition on 18 and 19 December 2026 for engineering and junior college students. "
            "Teams of 1 to 4 members pay 399 rupees per team, which includes a hands-on workshop and a boat-building kit with motors, propellers, and an ESP-32. "
            "The prize pool is up to 60,000 rupees, and registration is on technexsvpcet.com."
        ),
        "keywords": (
            "coastal clash, rc boat, boat racing, marine event, coastal clash fee"
        ),
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Coastal Clash 3.0?",
        "answer_en": (
            "Coastal Clash 3.0 is held offline at SVPCET Nagpur on 18 and 19 December 2026 and consists of 2 rounds: "
            "Round 1, The Gauntlet, is a head-to-head knockout race through water hurdles where the top 20 advance; "
            "and Round 2, Time Attack, is the solo finale against the clock on a challenging obstacle track."
        ),
        "keywords": (
            "coastal clash rounds, coastal clash total rounds, coastal clash venue, how many rounds in coastal clash, where is coastal clash"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Coastal Clash 3.0?",
        "answer_en": "The coordinators for Coastal Clash 3.0 are Dewanshu Patle at 7721808480 and Laksh Bhure at 8799910297.",
        "keywords": "coastal clash coordinators, coastal clash coordinator, dewanshu patle, laksh bhure",
    },

    # -------------------------------------------------------------------------
    # EVENT 09: ROBO SUMO
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about Robo Sumo",
        "answer_en": (
            "Robo Sumo is a remotely controlled robot-versus-robot arena battle on 19 and 20 December 2026 where the goal is to push "
            "the opponent's robot completely beyond the red boundary. Teams of 1 to 4 members can join for 500 rupees per team, "
            "competing for a 50,000 rupee prize pool. Magnets, suction cups, and vacuum mechanisms are prohibited."
        ),
        "keywords": "robo sumo, robosumo, sumo robot, robot battle, robo sumo fee, robo sumo prize",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Robo Sumo?",
        "answer_en": (
            "Robo Sumo takes place at SVPCET Nagpur over 2 main stages on 19 and 20 December 2026. "
            "Day 1 on 19 December features Qualifier Rounds where each match has two 90-second rounds, and Day 2 on 20 December features Knockout Rounds and the Championship match."
        ),
        "keywords": (
            "robo sumo rounds, robo sumo total rounds, robo sumo venue, robosumo rounds, robosumo venue, how many rounds in robo sumo, where is robo sumo"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Robo Sumo?",
        "answer_en": "The coordinators for Robo Sumo are Kartikeya Shivankar at 9356635146 and R. Bhavya Naidu at 8459884596.",
        "keywords": "robo sumo coordinators, robosumo coordinator, kartikeya shivankar, bhavya naidu",
    },

    # -------------------------------------------------------------------------
    # EVENT 10: OVERDRIVE
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about Overdrive",
        "answer_en": (
            "Overdrive is a two-day multi-terrain robotics racing competition for teams of 2 to 4 members. "
            "The entry fee is 450 rupees per team, with a prize pool up to 80,000 rupees. "
            "Robots must weigh at most 5 kilograms and fit within 30 by 30 by 30 centimeters, using wired or wireless control."
        ),
        "keywords": "overdrive, robo racing, robot racing, multi terrain racing, overdrive fee, overdrive prize",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Overdrive?",
        "answer_en": (
            "Overdrive is hosted at SVPCET Nagpur across 2 rounds following technical inspection. "
            "Round 1 on Day 1 is a 1-versus-1 head-to-head time-based maze qualifier, and Round 2 on Day 2 is an individual time-based challenge on a tougher multi-terrain obstacle track."
        ),
        "keywords": (
            "overdrive rounds, overdrive total rounds, overdrive venue, how many rounds in overdrive, where is overdrive"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Overdrive?",
        "answer_en": "The coordinators for Overdrive are Rishika Appa at 8329225243 and Akash Bhanuse at 7499652092.",
        "keywords": "overdrive coordinators, overdrive coordinator, rishika appa, akash bhanuse",
    },

    # -------------------------------------------------------------------------
    # EVENT 11: TECHQUEST 2k26
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about TECHQUEST 2k26",
        "answer_en": (
            "TECHQUEST 2k26 is a three-round technical treasure hunt and coding adventure for teams of 2 to 5 members. "
            "Entry fees are 100 rupees for 2 members, 150 for 3, 200 for 4, and 250 for 5 members, with a 30,000 rupee prize pool. "
            "It tests C++, Python, Data Structures, AI, logical puzzles, debugging, and cryptography."
        ),
        "keywords": "techquest, tech quest, treasure hunt, techquest fee, techquest prize",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for TECHQUEST 2k26?",
        "answer_en": (
            "TECHQUEST 2k26 is held at SVPCET Nagpur with 3 rounds: "
            "Round 1 is an outdoor campus QR Coding Hunt; Round 2 is a computer-based fast-paced Technical Quiz on C++, Python, DSA, AI, and reasoning; "
            "and Round 3 is the Grand Mix Tech Quiz breakout challenge with live code fixes and cipher decryption."
        ),
        "keywords": (
            "techquest rounds, techquest total rounds, techquest venue, how many rounds in techquest, where is techquest"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for TECHQUEST 2k26?",
        "answer_en": "The coordinators for TECHQUEST 2k26 are Raj Kubde at 9284221610 and Devansh Yadav at 7057555407.",
        "keywords": "techquest coordinators, techquest coordinator, raj kubde, devansh yadav",
    },

    # -------------------------------------------------------------------------
    # EVENT 12: AGENTIC ARENA
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about Agentic Arena",
        "answer_en": (
            "Agentic Arena is a 24-hour Agentic AI hackathon where teams of 2 to 4 members build autonomous goal-driven AI agents "
            "across domains like Biotechnology, SpaceTech, Cognitive Systems, Robotics, and Cybersecurity. "
            "Round 1 is free, Round 2 onwards costs 200 rupees per team, and the prize pool is 40,000 rupees. Register on Unstop."
        ),
        "keywords": "agentic arena, agentic ai, ai hackathon, agentic arena fee, agentic arena prize",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Agentic Arena?",
        "answer_en": (
            "Agentic Arena has 3 stages, culminating in a 24-hour offline hackathon at SVPCET Nagpur. "
            "First is the Preliminary online abstract screening on Unstop; next is Round 1 where teams build and present an agentic AI prototype; "
            "and Round 2 is 'Break Your Opponent's Agent' adversarial testing followed by the top 10 final jury pitches."
        ),
        "keywords": (
            "agentic arena rounds, agentic arena total rounds, agentic arena venue, how many rounds in agentic arena, where is agentic arena"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Agentic Arena?",
        "answer_en": "The coordinators for Agentic Arena are Kaushik Khodke at 8806275531 and Anushree Khobe at 9503334551.",
        "keywords": "agentic arena coordinators, agentic arena coordinator, kaushik khodke, anushree khobe",
    },

    # -------------------------------------------------------------------------
    # EVENT 13: DESIGNX STUDIO
    # -------------------------------------------------------------------------
    {
        "category": "Event Details",
        "question": "Tell me about DesignX Studio",
        "answer_en": (
            "DesignX Studio is a 6-day BIM and 3D Visualization event featuring a 4-day hands-on workshop on Autodesk Revit and Autodesk Fusion, "
            "followed by a 2-day competition. Participation is solo (up to 2 members allowed for the Revit challenge) with an entry fee of 200 rupees per person "
            "and a 20,000 rupee prize pool. Register on technexsvpcet.com."
        ),
        "keywords": "designx, designx studio, design x, revit, autodesk fusion, bim, 3d visualization, cad",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for DesignX Studio?",
        "answer_en": (
            "DesignX Studio is held at SVPCET Nagpur over 6 days: a 4-day hands-on workshop followed by 2 competition rounds. "
            "Competition Day 1 is the 3-hour Revit Architecture Challenge to design a compact community library or building, "
            "and Competition Day 2 is the 4-hour solo Fusion Render Studio to recreate a real photograph as a photorealistic 3D scene."
        ),
        "keywords": (
            "designx rounds, designx total rounds, designx venue, designx studio rounds, how many rounds in designx, where is designx"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for DesignX Studio?",
        "answer_en": "The coordinators for DesignX Studio are Waniya Margo at 7796042936 and Shivam Pote at 7057394594.",
        "keywords": "designx coordinators, designx coordinator, waniya margo, shivam pote",
    },

    # -------------------------------------------------------------------------
    # POLITE REDIRECT FOR NON-TECHNEX COLLEGE INQUIRIES
    # -------------------------------------------------------------------------
    {
        "category": "Redirects",
        "question": "What about college admissions, hostel, placements, or regular courses?",
        "answer_en": (
            "I am the voice assistant specifically for Technex 2026 at St. Vincent Pallotti College of Engineering and Technology, "
            "so I don't handle general college admissions, fees, hostel, or placement queries. For college admissions, please visit stvincentngp.edu.in. "
            "Would you like to know about Technex 2026 events, venues, rounds, or coordinators instead?"
        ),
        "keywords": (
            "admission, admissions, admission process, college admission, btech admission, eligibility, tuition fee, scholarship, hostel, library timings, bus facility, transport, placement, placements, courses offered"
        ),
    },
    {
        "category": "Core Team & Portfolios",
        "question": 'Who are the members of the Operations and People Strategy portfolio?',
        "answer_en": 'Operations & People Strategy: Vidhi Nandanwar (Member, CSBS, 3rd year), Soyal Binu (Member, CSE, 2nd year), and Mandar Ambagade (Member, CSBS, 2nd year).',
        "keywords": 'operations, people strategy, portfolio, core team, members, vidhi nandanwar, soyal binu, mandar ambagade',
    },
    {
        "category": "Core Team & Portfolios",
        "question": 'Who are the members of the Registration portfolio?',
        "answer_en": 'Registration portfolio: Tushar Tiple (Head, CSE, 3rd year), Tanmay Dhote (Co-Head, IT, 3rd year), Shubhranshu Sahu (Member, CSE, 2nd year), Sanjivani Dhavas (Member, ETC, 2nd year), Devansh Navghare (Member, CSBS, 2nd year), Anushka Mankar (Member, CSE DS, 2nd year), Parth Warhekar (Member, CSBS, 2nd year), Nidhika Dhakne (Member, CSBS, 2nd year), and Trisha Manoj (Member, CSE, 2nd year).',
        "keywords": 'registration, portfolio, core team, head, co-head, members, tushar tiple, tanmay dhote, shubhranshu sahu, sanjivani dhavas, devansh navghare, anushka mankar, parth warhekar, nidhika dhakne, trisha manoj',
    },
    {
        "category": "Core Team & Portfolios",
        "question": 'Who are the members of the Documentation portfolio?',
        "answer_en": 'Documentation portfolio: Shravani Bante (Head, IT, 3rd year), Sakshi Bute (Co-Head, IT, 3rd year), Hariom Shrinath (Member, ETC, 3rd year), Pari Krishna Chaple (Member, CSE, 2nd year), Prajakta Misal (Member, CSE, 2nd year), Om Zalke (Member, CSE, 2nd year), Yash Yadav (Member, CSE DS, 2nd year), and Prachi Nandekar (Member, CSE, 2nd year).',
        "keywords": 'documentation, portfolio, core team, head, co-head, members, shravani bante, sakshi bute, hariom shrinath, pari krishna chaple, prajakta misal, om zalke, yash yadav, prachi nandekar',
    },
    {
        "category": "Core Team & Portfolios",
        "question": 'Who are the members of the Website portfolio?',
        "answer_en": 'Website portfolio: Nikita Bhushanwar (Head, CSE, 3rd year), Ved Korde (Co-Head, CSE CS, 3rd year), Harsh Selsurkar (Member, IT, 3rd year), Preshit Dhiraj Borkar (Member, CSE, 2nd year), and Harsh Lokhande (Member, CSE DS, 2nd year).',
        "keywords": 'website, web, portfolio, core team, head, co-head, members, nikita bhushanwar, ved korde, harsh selsurkar, preshit dhiraj borkar, harsh lokhande',
    },
    {
        "category": "Core Team & Portfolios",
        "question": 'Who are the members of the Decoration portfolio?',
        "answer_en": 'Decoration portfolio: Aarya Purohit (Head, AI, 3rd year), Asmita Barman (Co-Head, CSBS, 3rd year), Janhvi Kshirsagar (Member, CSBS, 3rd year), Neha Bhute (Member, CSBS, 2nd year), Nayan Ramchandra Maske (Member, CSE, 2nd year), Swity Nagaevte (Member, CSE, 2nd year), Khushita Parate (Member, IT, 2nd year), Ajita Gupta (Member, CSBS, 2nd year), Shriya Mandale (Member, CSBS, 2nd year), Lakshita Bisen (Member, IT, 2nd year), Sanjivani Dhavas (Member, ETC, 2nd year), Sanyukta Shahare (Member, CV, 2nd year), and Anushka Sherekar (Member, CSE DS, 2nd year).',
        "keywords": 'decoration, decor, portfolio, core team, head, co-head, members, aarya purohit, asmita barman, janhvi kshirsagar, neha bhute, nayan ramchandra maske, swity nagaevte, khushita parate, ajita gupta, shriya mandale, lakshita bisen, sanjivani dhavas, sanyukta shahare, anushka sherekar',
    },
    {
        "category": "Core Team & Portfolios",
        "question": 'Who are the members of the Requirement portfolio?',
        "answer_en": 'Requirement portfolio: Sujal Ukunde (Head, AI, 3rd year), Ninad Wankhede (Co-Head, CV, 3rd year), Nitin Sukhdeve (Member, CSE DS, 2nd year), Vedant Kalbande (Member, CSE DS, 2nd year), Radhey Mahalle (Member, IT, 2nd year), Sujal Nahane (Member, CSE DS, 2nd year), Atharva Bhavik (Member, CSE, 2nd year), and Soumya Tarone (Member, CSE, 2nd year).',
        "keywords": 'requirement, requirements, portfolio, core team, head, co-head, members, sujal ukunde, ninad wankhede, nitin sukhdeve, vedant kalbande, radhey mahalle, sujal nahane, atharva bhavik, soumya tarone',
    },
    {
        "category": "Core Team & Portfolios",
        "question": 'Who are the members of the Sponsorship and Outreach portfolio?',
        "answer_en": 'Sponsorship and Outreach portfolio: Punit Nimbalkar (Sponsorship Head, IIoT, 3rd year), Purva Mohature (Outreach Head, CSE DS, 3rd year), Mayur Patre (Member, CSE CS, 2nd year), Aditya Devikar (Member, CSE CS, 2nd year), Tanmay Gudadhe (Member, CSE DS, 2nd year), Gautam Wahane (Member, CSE CS, 2nd year), Hardik Baraskar (Member, ETC, 2nd year), and Prankul Tembhare (Member, CSE CS, 2nd year).',
        "keywords": 'sponsorship, outreach, sponsors, portfolio, core team, heads, members, punit nimbalkar, purva mohature, mayur patre, aditya devikar, tanmay gudadhe, gautam wahane, hardik baraskar, prankul tembhare',
    },
    {
        "category": "Core Team & Portfolios",
        "question": 'Who are the members of the Media portfolio?',
        "answer_en": 'Media portfolio: Om Tikle (Head, CSBS, 3rd year), Vinit Manoj Paturkar (Co-Head, AI, 2nd year), Nandani Kohad (Member, IT, 2nd year), Devansh Girhe (Member, CSBS, 2nd year), Dnyanesh Walthare (Member, CSBS, 2nd year), Tapasya Nikaju (Member, CSE, 2nd year), and Ruhi Chaudhari (Member, CSBS, 2nd year).',
        "keywords": 'media, portfolio, core team, head, co-head, members, om tikle, vinit manoj paturkar, nandani kohad, devansh girhe, dnyanesh walthare, tapasya nikaju, ruhi chaudhari',
    },
    {
        "category": "Core Team & Portfolios",
        "question": 'Who are the members of the Inauguration, Valedictory and Hospitality portfolio?',
        "answer_en": 'Inauguration, Valedictory & Hospitality portfolio: Shantanu Bhure (Tech Head, IIoT, 3rd year), Jennifer Joseph (Non-Tech Head, IT, 3rd year), Siona Mary Babu (Member, IT, 3rd year), Sharon Wankar (Member, CSE, 2nd year), Erin Singh (Member, CSE, 2nd year), Aakansha Barapatre (Member, CSE CS, 2nd year), Vedanti Balpande (Member, CSE DS, 2nd year), Jai Sagulale (Member, AI, 2nd year), Siddhi Potey (Member, ETC, 2nd year), Sayli Awari (Member, ETC, 2nd year), Mansi Kolhe (Member, ETC, 2nd year), Sanchita Bambole (Member, ETC, 2nd year), Krishna Atkar (Member, ETC, 2nd year), and Chinmay Sambare (Member, ETC, 2nd year).',
        "keywords": 'inauguration, valedictory, hospitality, portfolio, core team, tech head, non-tech head, members, shantanu bhure, jennifer joseph, siona mary babu, sharon wankar, erin singh, aakansha barapatre, vedanti balpande, jai sagulale, siddhi potey, sayli awari, mansi kolhe, sanchita bambole, krishna atkar, chinmay sambare',
    },
    {
        "category": "Core Team & Portfolios",
        "question": 'Who are the members of the Promotion portfolio?',
        "answer_en": 'Promotion portfolio: Shreya Bhagat (Outhouse Head, CSBS, 3rd year), Mohit Meena (Outhouse Co-Head, EE, 3rd year), Vaiga Nair (Inhouse Head, ETC, 3rd year), Aryaman Vilas Lokhande (Member, EE, 3rd year), Gaytri Khurpade (Member, B.voc, 3rd year), Neelam Lashkare (Member, CSE, 3rd year), Mrunali Sawarkar (Member, CSE, 2nd year), Astha Domde (Member, CSE, 2nd year), Sheron Masih (Member, CSE DS, 2nd year), Jai Sagulale (Member, AI, 2nd year), Ratika Nagrikar (Member, CSE, 2nd year), Suhani Harne (Member, CSE, 2nd year), Raj Mahadeorao Kubde (Member, IT, 2nd year), Yash Murmadkar (Member, CSE CS, 2nd year), Yugal Nandlal Hatwar (Member, IT, 2nd year), Ved Nair (Member, CSE DS, 2nd year), Madhura Wadyalkar (Member, CSE, 2nd year), and Prerna Patil (Member, AI, 2nd year).',
        "keywords": 'promotion, promotions, inhouse, outhouse, portfolio, core team, heads, members, shreya bhagat, mohit meena, vaiga nair, aryaman vilas lokhande, gaytri khurpade, neelam lashkare, mr unali sawarkar, astha domde, sheron masih, jai sagulale, ratika nagrikar, suhani harne, raj mahadeorao kubde, yash murmadkar, yugal nandlal hatwar, ved nair, madhura wadyalkar, prerna patil',
    },

]


def run_seed(reset: bool = False) -> None:
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        if reset:
            # Clear stale sample data so only fresh Technex 2026 entries remain
            db.query(KnowledgeEntry).delete()
            db.query(KnowledgeCategory).delete()
            db.query(ConversationLog).delete()
            db.flush()

        cat_map: dict[str, KnowledgeCategory] = {}
        for name, desc in CATEGORIES:
            existing = (
                db.query(KnowledgeCategory)
                .filter(KnowledgeCategory.category_name == name)
                .first()
            )
            if not existing:
                existing = KnowledgeCategory(category_name=name, description=desc)
                db.add(existing)
                db.flush()
            cat_map[name] = existing

        added = 0
        updated = 0
        for item in ENTRIES:
            category = cat_map[item["category"]]
            entry = db.query(KnowledgeEntry).filter(
                KnowledgeEntry.question == item["question"]
            ).first()
            if entry:
                entry.category_id = category.id
                entry.answer_en = item["answer_en"]
                entry.keywords = item["keywords"]
                entry.status = "active"
                updated += 1
            else:
                db.add(KnowledgeEntry(
                    category_id=category.id,
                    question=item["question"],
                    answer_en=item["answer_en"],
                    answer_hi="",
                    keywords=item["keywords"],
                    status="active",
                ))
                added += 1

        db.commit()
        print(
            f"[Seed] Done. Added {added} and updated {updated} Technex 2026 entries "
            f"across {len(CATEGORIES)} categories."
        )
    finally:
        db.close()


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--reset",
        action="store_true",
        help="Explicitly delete existing knowledge and logs before re-seeding.",
    )
    args = parser.parse_args()
    run_seed(reset=args.reset)
