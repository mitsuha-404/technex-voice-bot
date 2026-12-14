"""Seed the database with SVPCET Technex 2026 knowledge base in English and Hindi."""

from app.database import Base, SessionLocal, engine
from app.models import ConversationLog, KnowledgeCategory, KnowledgeEntry

CATEGORIES = [
    ("Greetings", "Welcome messages, bot capabilities, and farewells"),
    ("Technex Overview", "General Technex 2026 dates, venue, college info, and registration"),
    ("Events List", "Overview of all 13 events and event categories"),
    ("Event Details", "Detailed descriptions, team sizes, fees, and prizes for each event"),
    ("Venues & Rounds", "Venue, format, and total rounds for every Technex event"),
    ("Mentors & Faculty", "Leadership, faculty coordinators, student mentors, and core team"),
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
            "Technex is happening on 19 and 20 December 2026. You can ask me in English or Hindi about all 13 events, "
            "their venues and total rounds, registration fees, prize pools, or our mentors, faculty, and student coordinators."
        ),
        "answer_hi": (
            "नमस्ते! मैं सेंट विंसेंट पलोटी कॉलेज ऑफ इंजीनियरिंग एंड टेक्नोलॉजी, नागपुर के टेकनेक्स 2026 का वॉइस असिस्टेंट हूँ। "
            "टेकनेक्स 19 और 20 दिसंबर 2026 को आयोजित हो रहा है। आप मुझसे हिंदी या अंग्रेजी में सभी 13 इवेंट्स, "
            "उनके वेन्यू और कुल राउंड्स, रजिस्ट्रेशन फीस, प्राइज पूल, और मेंटर्स, फैकल्टी व कोऑर्डिनेटर्स के बारे में पूछ सकते हैं।"
        ),
        "keywords": (
            "hello, hi, hey, namaste, good morning, good afternoon, good evening, who are you, "
            "what can you do, help, introduce yourself, aap kaun hai, tum kaun ho, kya kar sakte ho, "
            "नमस्ते, हेलो, आप कौन हैं, क्या कर सकते हैं, मदद"
        ),
    },
    {
        "category": "Greetings",
        "question": "Thank you, goodbye!",
        "answer_en": "You're welcome! Best of luck for Technex 2026 at SVPCET Nagpur. Feel free to ask anytime!",
        "answer_hi": "आपका स्वागत है! एसवीपीसीईटी नागपुर में टेकनेक्स 2026 के लिए शुभकामनाएँ। आप कभी भी फिर पूछ सकते हैं!",
        "keywords": "thank you, thanks, bye, goodbye, dhanyawad, shukriya, alvida, धन्यवाद, शुक्रिया, बाय",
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
        "answer_hi": (
            "टेकनेक्स 2026, सेंट विंसेंट पलोटी कॉलेज ऑफ इंजीनियरिंग एंड टेक्नोलॉजी, नागपुर के राष्ट्रीय स्तर के वार्षिक तकनीकी महोत्सव का 20वां संस्करण है। "
            "2007 में शुरू हुआ यह मध्य भारत का सबसे बड़ा विज्ञान और प्रौद्योगिकी फेस्ट है, जिसमें हार्डवेयर, सॉफ्टवेयर, एआई, रोबोटिक्स, "
            "साइबर सिक्योरिटी, ई-स्पोर्ट्स, डिज़ाइन और एंटरप्रेन्योरशिप से जुड़े 13 मेगा इवेंट्स और देशभर से 3,000 से अधिक प्रतिभागी शामिल होते हैं।"
        ),
        "keywords": (
            "what is technex, technex, technex 2026, technex 26, about technex, 20th edition, "
            "tech fest, technical festival, technex kya hai, टेकनेक्स, टेकनेक्स क्या है"
        ),
    },
    {
        "category": "Technex Overview",
        "question": "When is Technex 2026 scheduled?",
        "answer_en": (
            "The main Technex 2026 festival takes place on 19 and 20 December 2026 at SVPCET Nagpur. "
            "A few events also have earlier schedules: APEX CTF Round 1 online qualifier runs on 9 and 10 December, "
            "Coastal Clash 3.0 runs on 18 and 19 December, and DesignX Studio runs for 6 days including a 4-day workshop and 2-day competition."
        ),
        "answer_hi": (
            "मुख्य टेकनेक्स 2026 महोत्सव 19 और 20 दिसंबर 2026 को एसवीपीसीईटी नागपुर में आयोजित हो रहा है। "
            "कुछ इवेंट्स के पहले के शेड्यूल भी हैं: एपेक्स सीटीएफ का पहला ऑनलाइन राउंड 9 और 10 दिसंबर को है, "
            "कोस्टल क्लैश 3.0 18 और 19 दिसंबर को है, और डिज़ाइनएक्स स्टूडियो 6 दिनों का है जिसमें 4 दिन की वर्कशॉप और 2 दिन की प्रतियोगिता शामिल है।"
        ),
        "keywords": (
            "when is technex, technex dates, event dates, schedule, 19 december, 20 december, 19-20 dec, "
            "technex kab hai, kab hoga, tarikh, तारीख, कब है, शेड्यूल, टेकनेक्स कब है, टेकनेक्स की तारीख"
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
        "answer_hi": (
            "टेकनेक्स 2026 का मुख्य वेन्यू सेंट विंसेंट पलोटी कॉलेज ऑफ इंजीनियरिंग एंड टेक्नोलॉजी है, "
            "जो गवसी मानापुर, वर्धा रोड, नागपुर 441108, महाराष्ट्र में स्थित है। "
            "कुछ इवेंट्स का पहला राउंड ऑनलाइन या हाइब्रिड मोड में भी होता है, जिसके बाद कैंपस में मुख्य राउंड्स होते हैं।"
        ),
        "keywords": (
            "where is technex, technex venue, venue, campus address, college address, college location, "
            "svpcet address, svpcet location, wardha road, gavsi manapur, nagpur, technex kahan hai, kahan hoga, "
            "वेन्यू, पता, जगह, कहाँ है, कैंपस, टेकनेक्स कहाँ है"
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
        "answer_hi": (
            "सेंट विंसेंट पलोटी कॉलेज ऑफ इंजीनियरिंग एंड टेक्नोलॉजी, यानी एसवीपीसीईटी, की स्थापना 2004 में नागपुर पलोटीन सोसायटी द्वारा की गई थी। "
            "वर्धा रोड, नागपुर में स्थित यह नैक ए ग्रेड मान्यता प्राप्त संस्थान है, जो राष्ट्रसंत तुकड़ोजी महाराज नागपुर विश्वविद्यालय से संबद्ध "
            "और एआईसीटीई तथा डीटीई मुंबई द्वारा अनुमोदित है।"
        ),
        "keywords": (
            "svpcet, st vincent pallotti, pallotti college, about college, college info, college history, "
            "naac grade, rtmnu, vision, mission, college ke bare mein, कॉलेज के बारे में, पलोटी कॉलेज"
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
        "answer_hi": (
            "आप आधिकारिक वेबसाइट technexsvpcet.com के माध्यम से रजिस्टर कर सकते हैं। "
            "चार इवेंट्स—हैक द हार्डवेयर, हैकथॉन, एपेक्स सीटीएफ और एजेंटिक एरीना—के लिए अनस्टॉप पर रजिस्ट्रेशन होता है, "
            "जबकि बाकी नौ इवेंट्स का रजिस्ट्रेशन सीधे technexsvpcet.com वेबसाइट पर होता है।"
        ),
        "keywords": (
            "register, registration, how to register, registration link, official website, unstop, portal, "
            "technexsvpcet, apply for technex, registration kaise kare, रजिस्ट्रेशन, वेबसाइट"
        ),
    },
    {
        "category": "Technex Overview",
        "question": "How can I contact the Technex 2026 organizing team?",
        "answer_en": (
            "You can email the Technex team at technex@stvincentngp.edu.in or visit the contact page on technexsvpcet.com. "
            "You can also reach the main student coordinators: Lalit Rathod at 74989 46090, or Kevin Fernandes at 75592 55606."
        ),
        "answer_hi": (
            "आप टेकनेक्स टीम से technex@stvincentngp.edu.in पर ईमेल के जरिए संपर्क कर सकते हैं या technexsvpcet.com के कॉन्टैक्ट पेज पर जा सकते हैं। "
            "मुख्य छात्र कोऑर्डिनेटर्स से भी संपर्क कर सकते हैं: ललित राठौड़ का नंबर 74989 46090 और केविन फर्नांडिस का नंबर 75592 55606 है।"
        ),
        "keywords": (
            "contact technex, technex email, technex phone, helpline, contact info, contact details, "
            "how to contact, sampark, नंबर, ईमेल, संपर्क"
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
        "answer_hi": (
            "टेकनेक्स 2026 में कुल 13 प्रमुख इवेंट्स आयोजित हो रहे हैं: "
            "हैक द हार्डवेयर, हैकथॉन, एनविज़न, वोर्टेक्स, गेमर्स कॉन्क्वेस्ट 3.0, एपेक्स सीटीएफ, "
            "बिज़कॉन 2026, कोस्टल क्लैश 3.0, रोबो सूमो, ओवरड्राइव, टेकक्वेस्ट 2k26, एजेंटिक एरीना, और डिज़ाइनएक्स स्टूडियो।"
        ),
        "keywords": (
            "all events, events list, what events, events organized, competitions, 13 events, arenas, "
            "list of events, kaun kaun se events, events kya hai, कौन से इवेंट्स, इवेंट्स की लिस्ट, प्रतियोगिताएं"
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
        "answer_hi": (
            "कोडिंग, एआई और साइबर सिक्योरिटी के लिए टेकनेक्स 2026 में पांच मुख्य इवेंट्स हैं: "
            "हैकथॉन (24 घंटे का सॉफ्टवेयर हैकथॉन), एजेंटिक एरीना (24 घंटे का एजेंटिक एआई हैकथॉन), "
            "एनविज़न (4 राउंड का एआई और डेटा साइंस डेटाथॉन), एपेक्स सीटीएफ (5 लाख रुपये प्राइज पूल वाला साइबर सिक्योरिटी इवेंट), "
            "और टेकक्वेस्ट 2k26 (टेक्निकल क्यूआर ट्रेज़र हंट और कोडिंग चैलेंज)।"
        ),
        "keywords": (
            "coding events, software events, ai events, cybersecurity events, datathon, programming events, "
            "कोडिंग इवेंट्स, एआई इवेंट्स, साइबर सिक्योरिटी"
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
        "answer_hi": (
            "रोबोटिक्स और हार्डवेयर के लिए टेकनेक्स 2026 में चार इवेंट्स हैं: "
            "हैक द हार्डवेयर (आईईईई के सहयोग से नेशनल हार्डवेयर इनोवेशन चैलेंज), "
            "रोबो सूमो (रोबोट बनाम रोबोट एरीना बैटल), "
            "ओवरड्राइव (मल्टी-टेरेन रोबोटिक्स रेसिंग), "
            "और कोस्टल क्लैश 3.0 (आरसी बोट डिज़ाइन और वॉटर रेसिंग, जिसमें वर्कशॉप और किट भी शामिल है)।"
        ),
        "keywords": (
            "robotics events, hardware events, marine events, robot events, racing events, "
            "रोबोटिक्स इवेंट्स, हार्डवेयर इवेंट्स"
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
        "answer_hi": (
            "गेमिंग, बिजनेस और डिज़ाइन के लिए टेकनेक्स 2026 में ये इवेंट्स हैं: "
            "वोर्टेक्स (5v5 वैलोरेंट ई-स्पोर्ट्स टूर्नामेंट), "
            "गेमर्स कॉन्क्वेस्ट 3.0 (बीजीएमआई स्क्वाड और रियल क्रिकेट 24, जिसमें एंट्री फ्री है), "
            "बिज़कॉन 2026 (स्टार्टअप कॉन्क्लेव और एंटरप्रेन्योरशिप प्रतियोगिता), "
            "और डिज़ाइनएक्स स्टूडियो (ऑटोडेस्क रेविट और फ्यूजन पर 6 दिन की वर्कशॉप और डिज़ाइन प्रतियोगिता)।"
        ),
        "keywords": (
            "gaming events, esports events, business events, startup events, design events, "
            "गेमिंग इवेंट्स, ई-स्पोर्ट्स, बिजनेस इवेंट्स, डिज़ाइन इवेंट्स"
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
        "answer_hi": (
            "टेकनेक्स 2026 के सभी 13 इवेंट्स में शानदार प्राइज पूल हैं: एपेक्स सीटीएफ में 5 लाख रुपये, "
            "हैकथॉन और ओवरड्राइव में 80,000 रुपये तक, हैक द हार्डवेयर और गेमर्स कॉन्क्वेस्ट 3.0 में 70,000 रुपये, "
            "वोर्टेक्स और कोस्टल क्लैश में 60,000 रुपये तक, एनविज़न, बिज़कॉन और रोबो सूमो में 50,000 रुपये, "
            "एजेंटिक एरीना में 40,000 रुपये, टेकक्वेस्ट में 30,000 रुपये, और डिज़ाइनएक्स स्टूडियो में 20,000 रुपये का प्राइज पूल है।"
        ),
        "keywords": (
            "prize pool, total prize, prize money, winning amount, rewards, cash prize, "
            "इनाम, प्राइज पूल, प्राइज मनी"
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
        "answer_hi": (
            "डॉ. फादर पॉल चंद्रनकुनेल सेंट विंसेंट पलोटी कॉलेज ऑफ इंजीनियरिंग एंड टेक्नोलॉजी के डायरेक्टर हैं, "
            "और डॉ. प्रशांत बी. माहेश्वरी कॉलेज के प्रिंसिपल हैं।"
        ),
        "keywords": (
            "principal, director, college principal, svpcet principal, svpcet director, head of college, "
            "paul chandrankunnel, prashant maheshwary, प्रिंसिपल, डायरेक्टर"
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
        "answer_hi": (
            "टेकनेक्स 2026 के फैकल्टी कोऑर्डिनेटर्स हैं: "
            "प्रो. शंकर जी. गधवे, जो मुख्य फैकल्टी कोऑर्डिनेटर हैं; "
            "डॉ. दीपाली के. बोराखेड़े, जूनियर टेकनेक्स फैकल्टी कोऑर्डिनेटर; "
            "और डॉ. सुयोग यू. धोटे, फैकल्टी को-कोऑर्डिनेटर।"
        ),
        "keywords": (
            "faculty, faculty members, faculty coordinators, faculty mentors, teachers, professors, "
            "shankar gadhve, deepali borakhede, suyog dhote, फैकल्टी, टीचर, प्रोफेसर, फैकल्टी कोऑर्डिनेटर"
        ),
    },
    {
        "category": "Mentors & Faculty",
        "question": "Who are the student mentors for Technex 2026?",
        "answer_en": (
            "The student mentors for Technex 2026 are Vaibhav Varma, Kartik Rao Barnala, Gunjan Dhore, "
            "Bhumika Verma, Kelvin Cherian, and Om Gawande, who serves as the Media Mentor."
        ),
        "answer_hi": (
            "टेकनेक्स 2026 के छात्र मेंटर्स हैं: वैभव वर्मा, कार्तिक राव बरनाला, गुंजन धोरे, "
            "भूमिका वर्मा, केल्विन चेरियन, और मीडिया मेंटर ओम गावंडे।"
        ),
        "keywords": (
            "mentors, student mentors, technex mentors, vaibhav varma, kartik rao, gunjan dhore, "
            "bhumika verma, kelvin cherian, om gawande, मेंटर्स, मेंटर"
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
        "answer_hi": (
            "टेकनेक्स 2026 की लीड टीम में मुख्य कोऑर्डिनेटर्स ललित राठौड़ और केविन फर्नांडिस हैं; "
            "को-कोऑर्डिनेटर्स धनश्री वंजारी और स्वाधीन उपाध्याय हैं; "
            "तथा ऑपरेशंस और पीपल स्ट्रैटेजिस्ट लीड युग ठाकुर और को-लीड वेदांत घटोले हैं।"
        ),
        "keywords": (
            "lead team, overall coordinators, main coordinators, student coordinators, core team, "
            "lalit rathod, kevin fernandes, dhanshri wanjari, swadhin upadhyay, yug thakur, vedant ghatole, "
            "लीड टीम, मुख्य कोऑर्डिनेटर, कोऑर्डिनेटर्स"
        ),
    },
    {
        "category": "Mentors & Faculty",
        "question": "Who is in the Technex 2026 website team?",
        "answer_en": (
            "The Technex 2026 website team is led by Nikita Bhushanwar as Website Head and Ved Korde as Website Co-head, "
            "along with website members Harsh Selsurkar, Harsh Lokhande, and Preshit Borkar."
        ),
        "answer_hi": (
            "टेकनेक्स 2026 की वेबसाइट टीम में वेबसाइट हेड निकिता भूषणवार और को-हेड वेद कोरडे हैं, "
            "उनके साथ वेबसाइट मेंबर्स हर्ष सेल्सरकर, हर्ष लोखंडे और प्रेषित बोरकर शामिल हैं।"
        ),
        "keywords": (
            "website team, web team, developers, website head, nikita bhushanwar, ved korde, "
            "harsh selsurkar, harsh lokhande, preshit borkar, वेबसाइट टीम"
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
        "answer_hi": (
            "आधिकारिक वेबसाइट पर अलग वर्कशॉप्स पेज पर अभी कमिंग सून लिखा है। "
            "हालांकि तीन इवेंट्स में वर्कशॉप शामिल हैं: डिज़ाइनएक्स स्टूडियो में 4 दिन की ऑटोडेस्क रेविट और फ्यूजन वर्कशॉप, "
            "कोस्टल क्लैश 3.0 में आरसी बोट और ईएसपी-32 इलेक्ट्रॉनिक्स वर्कशॉप, और बिज़कॉन 2026 में बिजनेस व मार्केटिंग स्ट्रैटेजी वर्कशॉप है।"
        ),
        "keywords": "workshops, workshop, bootcamp, masterclass, training, वर्कशॉप",
    },
    {
        "category": "Workshops & Sponsors",
        "question": "Who are the sponsors and partners of Technex 2026?",
        "answer_en": (
            "The main Technex sponsors page is currently marked Coming Soon, with sponsorship inquiries open. "
            "For APEX CTF specifically, the confirmed partners and sponsors are CTF7, TryHackMe, dot xyz, ThunderCipher, Campfire Security, Abakus, and Simi Electronic. "
            "Also, Hack The Hardware collaborates with IEEE Nagpur Sub-Section, Hackathon with CSI SVPCET, and APEX CTF with ACM SVPCET."
        ),
        "answer_hi": (
            "टेकनेक्स के मुख्य स्पॉन्सर्स पेज पर अभी कमिंग सून लिखा है। "
            "हालांकि एपेक्स सीटीएफ के लिए सीटीएफ7, ट्राईहैकमी, डॉट एक्सवाईज़ेड, थंडरसाइफर, कैंपफायर सिक्योरिटी, अबैकस और सिमी इलेक्ट्रॉनिक पार्टनर्स हैं। "
            "साथ ही हैक द हार्डवेयर आईईईई नागपुर, हैकथॉन सीएसआई एसवीपीसीईटी और एपेक्स सीटीएफ एसीएम एसवीपीसीईटी के सहयोग से हो रहे हैं।"
        ),
        "keywords": "sponsors, partners, collaborators, ieee, csi, acm, tryhackme, ctf7, स्पॉन्सर्स, पार्टनर्स",
    },
    {
        "category": "Workshops & Sponsors",
        "question": "Who are the previous distinguished guests of Technex?",
        "answer_en": (
            "Previous editions of Technex have welcomed distinguished guests including Dr. Shankar S Mantha, Former AICTE Chairman; "
            "Dr. Kavi Arya, Founder of E-Yantra and Professor at IIT Bombay; Dr. Pratap Khanwilkar, CEO of Ignition Key USA; "
            "and Dr. Ravinder Singhal, Additional Director General of Police."
        ),
        "answer_hi": (
            "टेकनेक्स के पिछले संस्करणों में एआईसीटीई के पूर्व चेयरमैन डॉ. शंकर एस. मंथा, "
            "आईआईटी बॉम्बे के प्रोफेसर और ई-यंत्र के संस्थापक डॉ. कवि आर्य, इग्निशन की यूएसए के सीईओ डॉ. प्रताप खानविलकर, "
            "और एडीजीपी डॉ. रवींद्र सिंघल जैसे विशिष्ट अतिथि शामिल हो चुके हैं।"
        ),
        "keywords": "guests, distinguished guests, chief guest, past guests, speakers, अतिथि, चीफ गेस्ट",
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
        "answer_hi": (
            "हैक द हार्डवेयर, आईईईई नागपुर सब-सेक्शन के सहयोग से आयोजित एक राष्ट्रीय हार्डवेयर इनोवेशन चैलेंज है। "
            "इसमें 2 से 4 सदस्यों की टीमें एंबेडेड सिस्टम, रोबोटिक्स, ऑटोमेशन, कृषि या सुरक्षा से जुड़े समाधान बनाती हैं। "
            "राउंड 1 मुफ्त है, राउंड 2 की फीस 500 रुपये प्रति टीम है और प्राइज पूल 70,000 रुपये है। रजिस्ट्रेशन अनस्टॉप पर होता है।"
        ),
        "keywords": (
            "hack the hardware, hardware challenge, hardware hackathon, hardware event, ieee event, "
            "hack the hardware fee, hack the hardware prize, हैक द हार्डवेयर, हार्डवेयर"
        ),
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Hack The Hardware?",
        "answer_en": (
            "Hack The Hardware has 2 rounds in hybrid mode. Round 1 is an online screening where teams submit a PPT or PDF with a simulation or demo video. "
            "Round 2 is held on-campus at SVPCET Nagpur on 19 and 20 December 2026, where shortlisted teams receive industry problem statements about 5 days prior and defend a working prototype before the jury."
        ),
        "answer_hi": (
            "हैक द हार्डवेयर हाइब्रिड मोड में कुल 2 राउंड्स का है। राउंड 1 ऑनलाइन स्क्रीनिंग है जिसमें पीपीटी या पीडीएफ के साथ सिमुलेशन या डेमो वीडियो जमा करना होता है। "
            "राउंड 2 19 और 20 दिसंबर 2026 को एसवीपीसीईटी नागपुर कैंपस में होगा, जहाँ चुनी गई टीमें प्रोटोटाइप बनाकर जूरी के सामने प्रस्तुत करेंगी।"
        ),
        "keywords": (
            "hack the hardware rounds, hack the hardware total rounds, hack the hardware venue, "
            "how many rounds in hack the hardware, where is hack the hardware, hack hardware rounds, hack hardware venue, "
            "हैक द हार्डवेयर राउंड, हैक द हार्डवेयर वेन्यू, हैक द हार्डवेयर में कितने राउंड"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Hack The Hardware?",
        "answer_en": (
            "The coordinators for Hack The Hardware are Arpit Kharwade at 9156867498, "
            "Shravani Bobde at 8530080205, and Vedant Bhaganagare at 8999078014."
        ),
        "answer_hi": (
            "हैक द हार्डवेयर के कोऑर्डिनेटर्स हैं अर्पित खरवाडे, जिनका नंबर 9156867498 है, "
            "श्रावणी बोबडे, नंबर 8530080205, और वेदांत भगानागरे, नंबर 8999078014।"
        ),
        "keywords": (
            "hack the hardware coordinators, hack the hardware coordinator, hack hardware coordinator, "
            "arpit kharwade, shravani bobde, vedant bhaganagare, हैक द हार्डवेयर कोऑर्डिनेटर"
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
        "answer_hi": (
            "टेकनेक्स हैकथॉन, सीएसआई एसवीपीसीईटी स्टूडेंट चैप्टर के सहयोग से आयोजित 24 घंटे का राष्ट्रीय सॉफ्टवेयर हैकथॉन है। "
            "इसमें स्नातक छात्रों की 3 से 5 सदस्यों की टीमें एआई-एमएल, सस्टेनेबिलिटी, हेल्थटेक, एडटेक, साइबर सिक्योरिटी और ओपन इनोवेशन में भाग लेती हैं। "
            "राउंड 1 मुफ्त है, राउंड 2 की फीस 600 रुपये प्रति टीम है और प्राइज पूल 80,000 रुपये है। रजिस्ट्रेशन अनस्टॉप पर है।"
        ),
        "keywords": (
            "hackathon, software hackathon, csi hackathon, 24 hour hackathon, hackathon fee, hackathon prize, "
            "हैकथॉन, सॉफ्टवेयर हैकथॉन"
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
        "answer_hi": (
            "हैकथॉन में कुल 3 राउंड्स हैं। राउंड 1 ऑनलाइन आइडिया पीपीटी सबमिशन है जिसमें शीर्ष 50 टीमें चुनी जाती हैं। "
            "राउंड 2 19 और 20 दिसंबर 2026 को एसवीपीसीईटी नागपुर कैंपस में 24 घंटे का ऑन-कैंपस हैकथॉन है। "
            "राउंड 3 में जूरी के सामने वर्किंग प्रोटोटाइप का फाइनल प्रेजेंटेशन होता है।"
        ),
        "keywords": (
            "hackathon rounds, hackathon total rounds, hackathon venue, hackathon stages, "
            "how many rounds in hackathon, where is hackathon, hackathon kitne rounds, "
            "हैकथॉन राउंड, हैकथॉन राउंड्स, हैकथॉन वेन्यू, हैकथॉन में कितने राउंड"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Hackathon?",
        "answer_en": (
            "The coordinators for Hackathon are Arpit Tiwari at 8390218889 and Tanushri Kalaskar at 9764027188."
        ),
        "answer_hi": (
            "हैकथॉन के कोऑर्डिनेटर्स हैं अर्पित तिवारी, जिनका नंबर 8390218889 है, और तनुश्री कालस्कर, जिनका नंबर 9764027188 है।"
        ),
        "keywords": "hackathon coordinators, hackathon coordinator, arpit tiwari, tanushri kalaskar, हैकथॉन कोऑर्डिनेटर",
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
        "answer_hi": (
            "एनविज़न एक हाइब्रिड एआई और डेटा साइंस डेटाथॉन प्रतियोगिता है, जिसमें 2 से 4 सदस्यों की टीमें भाग ले सकती हैं। "
            "इसकी फीस 2 सदस्यों के लिए 350 रुपये, 3 के लिए 400 रुपये और 4 के लिए 450 रुपये है, और प्राइज पूल 50,000 रुपये है। "
            "इसमें कैगल और प्री-ट्रेन्ड मॉडल या डेटा का उपयोग सख्त मना है। रजिस्ट्रेशन technexsvpcet.com पर है।"
        ),
        "keywords": (
            "envision, datathon, data science challenge, envision fee, envision prize, "
            "एनविज़न, डेटाथॉन"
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
        "answer_hi": (
            "एनविज़न एसवीपीसीईटी नागपुर में हाइब्रिड मोड में कुल 4 राउंड्स में आयोजित होता है: "
            "राउंड 1 डेटा स्क्रैपिंग और ईडीए, राउंड 2 डेटा विज़ुअलाइजेशन और रिपोर्ट सबमिशन, "
            "राउंड 3 डीप लर्निंग मॉडल व एआई सॉल्यूशन, और राउंड 4 फाइनल जूरी मूल्यांकन व लाइव डेमो।"
        ),
        "keywords": (
            "envision rounds, envision total rounds, envision venue, "
            "how many rounds in envision, where is envision, envision kitne rounds, "
            "एनविज़न राउंड, एनविज़न वेन्यू, एनविज़न में कितने राउंड"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Envision?",
        "answer_en": "The coordinators for Envision are Abhinav Singh at 7887387652 and Yash Lute at 7387091508.",
        "answer_hi": "एनविज़न के कोऑर्डिनेटर्स हैं अभिनव सिंह, नंबर 7887387652, और यश लुटे, नंबर 7387091508।",
        "keywords": "envision coordinators, envision coordinator, abhinav singh, yash lute, एनविज़न कोऑर्डिनेटर",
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
        "answer_hi": (
            "वोर्टेक्स टेकनेक्स 2026 का 5 बनाम 5 वैलोरेंट ई-स्पोर्ट्स टूर्नामेंट है, जो 19 और 20 दिसंबर 2026 को हो रहा है। "
            "प्रत्येक टीम में 5 खिलाड़ी होते हैं, एंट्री फीस 500 रुपये प्रति टीम है और प्राइज पूल 60,000 रुपये है। "
            "रजिस्ट्रेशन technexsvpcet.com पर किया जा सकता है।"
        ),
        "keywords": "vortex, valorant, valorant tournament, vortex fee, vortex prize, वोर्टेक्स, वैलोरेंट",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Vortex?",
        "answer_en": (
            "Vortex is hosted at SVPCET Nagpur across 4 single-elimination stages: "
            "Round 1 Knockout Stage among around 56 teams, Round 2 Knockout Progression, Semi-Finals, "
            "and the Grand Finale on 20 December 2026 with live streaming."
        ),
        "answer_hi": (
            "वोर्टेक्स एसवीपीसीईटी नागपुर में कुल 4 नॉकआउट चरणों में होता है: "
            "राउंड 1 नॉकआउट स्टेज, राउंड 2 नॉकआउट प्रोग्रेशन, सेमी-फाइनल, और 20 दिसंबर 2026 को लाइव स्ट्रीमिंग के साथ ग्रैंड फिनाले।"
        ),
        "keywords": (
            "vortex rounds, vortex total rounds, vortex venue, valorant rounds, valorant venue, "
            "how many rounds in vortex, where is vortex, वोर्टेक्स राउंड, वोर्टेक्स वेन्यू, वैलोरेंट राउंड"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Vortex?",
        "answer_en": "The coordinators for Vortex are Alan Biju at 9643728841 and Sneha Agrawal at 8080550340.",
        "answer_hi": "वोर्टेक्स के कोऑर्डिनेटर्स हैं एलन बीजू, नंबर 9643728841, और स्नेहा अग्रवाल, नंबर 8080550340।",
        "keywords": "vortex coordinators, vortex coordinator, valorant coordinator, alan biju, sneha agrawal, वोर्टेक्स कोऑर्डिनेटर",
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
        "answer_hi": (
            "गेमर्स कॉन्क्वेस्ट 3.0, 19 और 20 दिसंबर 2026 को होने वाला मोबाइल ई-स्पोर्ट्स इवेंट है, जिसमें बीजीएमआई (4 खिलाड़ियों की स्क्वाड) "
            "और रियल क्रिकेट 24 (सोलो 1v1) शामिल हैं। दोनों गेम्स के लिए एंट्री पूरी तरह मुफ्त है और कुल प्राइज पूल 70,000 रुपये है।"
        ),
        "keywords": (
            "gamers conquest, gamer conquest, bgmi, real cricket 24, rc24, "
            "mobile gaming, गेमर्स कॉन्क्वेस्ट, बीजीएमआई, रियल क्रिकेट"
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
        "answer_hi": (
            "गेमर्स कॉन्क्वेस्ट 3.0 एसवीपीसीईटी नागपुर में 19 और 20 दिसंबर को 2 मुख्य चरणों में होता है। "
            "पहले दिन 19 दिसंबर को बीजीएमआई के क्वालिफायर्स से टॉप 16 स्क्वाड चुनी जाती हैं और रियल क्रिकेट 24 के 2-ओवर नॉकआउट राउंड होते हैं। "
            "दूसरे दिन 20 दिसंबर को एसवीपीसीईटी में टॉप 16 बीजीएमआई स्क्वाड्स के बीच 6 ग्रैंड फाइनल मैच और आरसी24 का सेमीफाइनल व फाइनल होता है।"
        ),
        "keywords": (
            "gamers conquest rounds, gamers conquest venue, bgmi rounds, bgmi venue, rc24 rounds, "
            "how many rounds in gamers conquest, where is gamers conquest, गेमर्स कॉन्क्वेस्ट राउंड, बीजीएमआई वेन्यू"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Gamers Conquest 3.0?",
        "answer_en": "The coordinators for Gamers Conquest 3.0 are Yug Meshram at 9921143282 and Shreyash Tiwari at 9623719736.",
        "answer_hi": "गेमर्स कॉन्क्वेस्ट 3.0 के कोऑर्डिनेटर्स हैं युग मेश्राम, नंबर 9921143282, और श्रेयश तिवारी, नंबर 9623719736।",
        "keywords": "gamers conquest coordinators, bgmi coordinator, yug meshram, shreyash tiwari, गेमर्स कॉन्क्वेस्ट कोऑर्डिनेटर",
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
        "answer_hi": (
            "एपेक्स सीटीएफ, एसीएम एसवीपीसीईटी स्टूडेंट चैप्टर के सहयोग से आयोजित साइबर सिक्योरिटी कैप्चर द फ्लैग प्रतियोगिता है, "
            "जिसमें क्रिप्टोग्राफी, वेब सिक्योरिटी, रिवर्स इंजीनियरिंग, बाइनरी एक्सप्लॉइटेशन, ओसिंट, डिजिटल फॉरेंसिक, एंड्रॉइड और हार्डवेयर शामिल हैं। "
            "2 से 4 सदस्यों की टीमें 5 लाख रुपये के प्राइज पूल के लिए प्रतिस्पर्धा करती हैं। राउंड 1 मुफ्त है और राउंड 2 की फीस 300 रुपये प्रति टीम है।"
        ),
        "keywords": (
            "apex ctf, ctf, capture the flag, cybersecurity event, cyber event, acm ctf, apex ctf fee, apex ctf prize, "
            "एपेक्स सीटीएफ, सीटीएफ"
        ),
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for APEX CTF?",
        "answer_en": (
            "APEX CTF has 2 rounds. Round 1 is an 8-hour online qualifier on the CTF7 platform from 6 PM on 9 December to 2 AM on 10 December 2026. "
            "Round 2 is a 24-hour offline Final Arena at SVPCET Nagpur starting 11 AM on 19 December until 11 AM on 20 December 2026."
        ),
        "answer_hi": (
            "एपेक्स सीटीएफ में कुल 2 राउंड्स हैं। राउंड 1 9 दिसंबर शाम 6 बजे से 10 दिसंबर सुबह 2 बजे तक सीटीएफ7 प्लेटफॉर्म पर 8 घंटे का ऑनलाइन क्वालिफायर है। "
            "राउंड 2 19 दिसंबर सुबह 11 बजे से 20 दिसंबर सुबह 11 बजे तक एसवीपीसीईटी नागपुर में 24 घंटे का ऑफलाइन फाइनल एरीना है।"
        ),
        "keywords": (
            "apex ctf rounds, apex ctf total rounds, apex ctf venue, ctf rounds, ctf venue, "
            "how many rounds in apex ctf, where is apex ctf, एपेक्स सीटीएफ राउंड, सीटीएफ वेन्यू"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for APEX CTF?",
        "answer_en": "The coordinators for APEX CTF are Rishi Walokar at 9373334727 and Zubiya Khushgil Khan at 8668260665.",
        "answer_hi": "एपेक्स सीटीएफ के कोऑर्डिनेटर्स हैं ऋषि वालोकर, नंबर 9373334727, और जुबिया खुशगिल खान, नंबर 8668260665।",
        "keywords": "apex ctf coordinators, ctf coordinator, rishi walokar, zubiya khushgil khan, एपेक्स सीटीएफ कोऑर्डिनेटर",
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
        "answer_hi": (
            "बिज़कॉन 2026, 19 और 20 दिसंबर 2026 को होने वाला राष्ट्रीय स्तर का स्टार्टअप कॉन्क्लेव और एंटरप्रेन्योरशिप इवेंट है, "
            "जिसमें बिजनेस व मार्केटिंग स्ट्रैटेजी वर्कशॉप और इन्वेस्टर कनेक्ट भी शामिल हैं। "
            "इसमें 2 से 4 सदस्यों की टीम जरूरी है, सोलो एंट्री नहीं है। फीस 299 से 399 रुपये तक है और प्राइज पूल 50,000 रुपये है।"
        ),
        "keywords": "bizcon, startup conclave, entrepreneurship, shark tank, bizcon fee, bizcon prize, बिज़कॉन",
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
        "answer_hi": (
            "बिज़कॉन 2026 एसवीपीसीईटी नागपुर में कुल 3 राउंड्स में आयोजित होता है: "
            "राउंड 1 प्रोडक्ट मार्केटिंग और ब्रांड एडवरटाइजिंग वीडियो, राउंड 2 बिजनेस सिचुएशन राउंड, "
            "और राउंड 3 में जूरी के सामने फाइनल स्टार्टअप पिच होती है।"
        ),
        "keywords": (
            "bizcon rounds, bizcon total rounds, bizcon venue, "
            "how many rounds in bizcon, where is bizcon, बिज़कॉन राउंड, बिज़कॉन वेन्यू"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for BIZCON 2026?",
        "answer_en": "The coordinators for BIZCON 2026 are Abel Koshy at 9284996092 and Vishwesh Shanware at 8999134352.",
        "answer_hi": "बिज़कॉन 2026 के कोऑर्डिनेटर्स हैं एबेल कोशी, नंबर 9284996092, और विश्वेश शानवारे, नंबर 8999134352।",
        "keywords": "bizcon coordinators, bizcon coordinator, abel koshy, vishwesh shanware, बिज़कॉन कोऑर्डिनेटर",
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
        "answer_hi": (
            "कोस्टल क्लैश 3.0, 18 और 19 दिसंबर 2026 को होने वाली ऑफलाइन आरसी बोट डिज़ाइनिंग और रेसिंग प्रतियोगिता है। "
            "1 से 4 सदस्यों की टीम के लिए फीस 399 रुपये है, जिसमें हैंड्स-ऑन वर्कशॉप और मोटर, प्रोपेलर व ईएसपी-32 वाली बोट किट शामिल है। "
            "प्राइज पूल 60,000 रुपये तक है और रजिस्ट्रेशन technexsvpcet.com पर होता है।"
        ),
        "keywords": (
            "coastal clash, rc boat, boat racing, marine event, coastal clash fee, "
            "कोस्टल क्लैश, आरसी बोट"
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
        "answer_hi": (
            "कोस्टल क्लैश 3.0 एसवीपीसीईटी नागपुर में 18 और 19 दिसंबर को ऑफलाइन आयोजित होता है और इसमें कुल 2 राउंड्स हैं: "
            "राउंड 1 'द गॉन्टलेट' एक नॉकआउट रेस है जिससे टॉप 20 टीमें आगे जाती हैं, और राउंड 2 'टाइम अटैक' फाइनल रेस है।"
        ),
        "keywords": (
            "coastal clash rounds, coastal clash total rounds, coastal clash venue, "
            "how many rounds in coastal clash, where is coastal clash, कोस्टल क्लैश राउंड, कोस्टल क्लैश वेन्यू"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Coastal Clash 3.0?",
        "answer_en": "The coordinators for Coastal Clash 3.0 are Dewanshu Patle at 7721808480 and Laksh Bhure at 8799910297.",
        "answer_hi": "कोस्टल क्लैश 3.0 के कोऑर्डिनेटर्स हैं देवांशु पटले, नंबर 7721808480, और लक्ष्य भुरे, नंबर 8799910297।",
        "keywords": "coastal clash coordinators, coastal clash coordinator, dewanshu patle, laksh bhure, कोस्टल क्लैश कोऑर्डिनेटर",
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
        "answer_hi": (
            "रोबो सूमो 19 और 20 दिसंबर 2026 को होने वाला रिमोट-कंट्रोल रोबोट बनाम रोबोट एरीना बैटल है, जिसमें विरोधी रोबोट को लाल सीमा से बाहर धकेलना होता है। "
            "1 से 4 सदस्यों की टीम के लिए एंट्री फीस 500 रुपये है और प्राइज पूल 50,000 रुपये है। इसमें मैग्नेट या सक्शन कप का उपयोग मना है।"
        ),
        "keywords": "robo sumo, robosumo, sumo robot, robot battle, robo sumo fee, robo sumo prize, रोबो सूमो",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Robo Sumo?",
        "answer_en": (
            "Robo Sumo takes place at SVPCET Nagpur over 2 main stages on 19 and 20 December 2026. "
            "Day 1 on 19 December features Qualifier Rounds where each match has two 90-second rounds, and Day 2 on 20 December features Knockout Rounds and the Championship match."
        ),
        "answer_hi": (
            "रोबो सूमो एसवीपीसीईटी नागपुर में 19 और 20 दिसंबर 2026 को 2 मुख्य चरणों में आयोजित होता है। "
            "19 दिसंबर को क्वालिफायर राउंड्स होते हैं जहाँ हर मैच में 90 सेकंड के दो राउंड होते हैं, और 20 दिसंबर को नॉकआउट और चैंपियनशिप मैच होता है।"
        ),
        "keywords": (
            "robo sumo rounds, robo sumo total rounds, robo sumo venue, robosumo rounds, robosumo venue, "
            "how many rounds in robo sumo, where is robo sumo, रोबो सूमो राउंड, रोबो सूमो वेन्यू"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Robo Sumo?",
        "answer_en": "The coordinators for Robo Sumo are Kartikeya Shivankar at 9356635146 and R. Bhavya Naidu at 8459884596.",
        "answer_hi": "रोबो सूमो के कोऑर्डिनेटर्स हैं कार्तिकेय शिवंकर, नंबर 9356635146, और आर. भव्या नायडू, नंबर 8459884596।",
        "keywords": "robo sumo coordinators, robosumo coordinator, kartikeya shivankar, bhavya naidu, रोबो सूमो कोऑर्डिनेटर",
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
        "answer_hi": (
            "ओवरड्राइव दो दिनों की मल्टी-टेरेन रोबोटिक्स रेसिंग प्रतियोगिता है, जिसमें 2 से 4 सदस्यों की टीमें हिस्सा लेती हैं। "
            "एंट्री फीस 450 रुपये प्रति टीम है और प्राइज पूल 80,000 रुपये तक है। "
            "रोबोट का अधिकतम वजन 5 किलोग्राम और साइज 30 गुना 30 गुना 30 सेंटीमीटर के भीतर होना चाहिए।"
        ),
        "keywords": "overdrive, robo racing, robot racing, multi terrain racing, overdrive fee, overdrive prize, ओवरड्राइव",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Overdrive?",
        "answer_en": (
            "Overdrive is hosted at SVPCET Nagpur across 2 rounds following technical inspection. "
            "Round 1 on Day 1 is a 1-versus-1 head-to-head time-based maze qualifier, and Round 2 on Day 2 is an individual time-based challenge on a tougher multi-terrain obstacle track."
        ),
        "answer_hi": (
            "ओवरड्राइव एसवीपीसीईटी नागपुर में टेक्निकल इंस्पेक्शन के बाद कुल 2 राउंड्स में होता है। "
            "पहले दिन राउंड 1 में मेज़ ट्रैक पर 1 बनाम 1 टाइम-बेस्ड क्वालिफायर होता है, और दूसरे दिन राउंड 2 में कठिन मल्टी-टेरेन ट्रैक पर टाइम चैलेंज होता है।"
        ),
        "keywords": (
            "overdrive rounds, overdrive total rounds, overdrive venue, "
            "how many rounds in overdrive, where is overdrive, ओवरड्राइव राउंड, ओवरड्राइव वेन्यू"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Overdrive?",
        "answer_en": "The coordinators for Overdrive are Rishika Appa at 8329225243 and Akash Bhanuse at 7499652092.",
        "answer_hi": "ओवरड्राइव के कोऑर्डिनेटर्स हैं ऋषिका अप्पा, नंबर 8329225243, और आकाश भानुसे, नंबर 7499652092।",
        "keywords": "overdrive coordinators, overdrive coordinator, rishika appa, akash bhanuse, ओवरड्राइव कोऑर्डिनेटर",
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
        "answer_hi": (
            "टेकक्वेस्ट 2k26, 2 से 5 सदस्यों की टीमों के लिए तीन राउंड का टेक्निकल ट्रेज़र हंट और कोडिंग इवेंट है। "
            "इसकी फीस 2 सदस्यों के लिए 100 रुपये से लेकर 5 सदस्यों के लिए 250 रुपये तक है, और प्राइज पूल 30,000 रुपये है। "
            "इसमें सी प्लस प्लस, पायथन, डीएसए, एआई, डीबगिंग और क्रिप्टोग्राफी की परीक्षा होती है।"
        ),
        "keywords": "techquest, tech quest, treasure hunt, techquest fee, techquest prize, टेकक्वेस्ट",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for TECHQUEST 2k26?",
        "answer_en": (
            "TECHQUEST 2k26 is held at SVPCET Nagpur with 3 rounds: "
            "Round 1 is an outdoor campus QR Coding Hunt; Round 2 is a computer-based fast-paced Technical Quiz on C++, Python, DSA, AI, and reasoning; "
            "and Round 3 is the Grand Mix Tech Quiz breakout challenge with live code fixes and cipher decryption."
        ),
        "answer_hi": (
            "टेकक्वेस्ट 2k26 एसवीपीसीईटी नागपुर में कुल 3 राउंड्स में आयोजित होता है: "
            "राउंड 1 कैंपस में आउटडोर क्यूआर कोडिंग हंट है, राउंड 2 कंप्यूटर आधारित टेक्निकल क्विज़ है, "
            "और राउंड 3 ग्रैंड मिक्स टेक क्विज़ ब्रेकआउट चैलेंज है जिसमें लाइव कोड फिक्स और सिफर डिक्रिप्शन शामिल है।"
        ),
        "keywords": (
            "techquest rounds, techquest total rounds, techquest venue, "
            "how many rounds in techquest, where is techquest, टेकक्वेस्ट राउंड, टेकक्वेस्ट वेन्यू"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for TECHQUEST 2k26?",
        "answer_en": "The coordinators for TECHQUEST 2k26 are Raj Kubde at 9284221610 and Devansh Yadav at 7057555407.",
        "answer_hi": "टेकक्वेस्ट 2k26 के कोऑर्डिनेटर्स हैं राज कुबड़े, नंबर 9284221610, और देवांश यादव, नंबर 7057555407।",
        "keywords": "techquest coordinators, techquest coordinator, raj kubde, devansh yadav, टेकक्वेस्ट कोऑर्डिनेटर",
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
        "answer_hi": (
            "एजेंटिक एरीना 24 घंटे का एजेंटिक एआई हैकथॉन है, जिसमें 2 से 4 सदस्यों की टीमें बायोटेक्नोलॉजी, स्पेसटेक, रोबोटिक्स और साइबर सिक्योरिटी जैसे क्षेत्रों में एआई एजेंट बनाती हैं। "
            "राउंड 1 मुफ्त है, राउंड 2 से फीस 200 रुपये प्रति टीम है और प्राइज पूल 40,000 रुपये है। रजिस्ट्रेशन अनस्टॉप पर है।"
        ),
        "keywords": "agentic arena, agentic ai, ai hackathon, agentic arena fee, agentic arena prize, एजेंटिक एरीना",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for Agentic Arena?",
        "answer_en": (
            "Agentic Arena has 3 stages, culminating in a 24-hour offline hackathon at SVPCET Nagpur. "
            "First is the Preliminary online abstract screening on Unstop; next is Round 1 where teams build and present an agentic AI prototype; "
            "and Round 2 is 'Break Your Opponent's Agent' adversarial testing followed by the top 10 final jury pitches."
        ),
        "answer_hi": (
            "एजेंटिक एरीना में कुल 3 चरण हैं, जिसका मुख्य 24 घंटे का ऑफलाइन हैकथॉन एसवीपीसीईटी नागपुर में होता है। "
            "प्रारंभिक चरण में अनस्टॉप पर एब्सट्रैक्ट स्क्रीनिंग होती है, राउंड 1 में एआई एजेंट प्रोटोटाइप बनाया जाता है, "
            "और राउंड 2 में दूसरे टीम के एजेंट की एडवरसैरियल टेस्टिंग व टॉप 10 फाइनल पिच होती है।"
        ),
        "keywords": (
            "agentic arena rounds, agentic arena total rounds, agentic arena venue, "
            "how many rounds in agentic arena, where is agentic arena, एजेंटिक एरीना राउंड, एजेंटिक एरीना वेन्यू"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for Agentic Arena?",
        "answer_en": "The coordinators for Agentic Arena are Kaushik Khodke at 8806275531 and Anushree Khobe at 9503334551.",
        "answer_hi": "एजेंटिक एरीना के कोऑर्डिनेटर्स हैं कौशिक खोडके, नंबर 8806275531, और अनुश्री खोबे, नंबर 9503334551।",
        "keywords": "agentic arena coordinators, agentic arena coordinator, kaushik khodke, anushree khobe, एजेंटिक एरीना कोऑर्डिनेटर",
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
        "answer_hi": (
            "डिज़ाइनएक्स स्टूडियो 6 दिनों का बीआईएम और 3डी विज़ुअलाइजेशन इवेंट है, जिसमें ऑटोडेस्क रेविट और ऑटोडेस्क फ्यूजन की 4 दिन की वर्कशॉप के बाद 2 दिन की प्रतियोगिता होती है। "
            "एंट्री फीस 200 रुपये प्रति व्यक्ति है और प्राइज पूल 20,000 रुपये है। रजिस्ट्रेशन technexsvpcet.com पर होता है।"
        ),
        "keywords": "designx, designx studio, design x, revit, autodesk fusion, bim, 3d visualization, cad, डिज़ाइनएक्स",
    },
    {
        "category": "Venues & Rounds",
        "question": "What is the venue and total rounds for DesignX Studio?",
        "answer_en": (
            "DesignX Studio is held at SVPCET Nagpur over 6 days: a 4-day hands-on workshop followed by 2 competition rounds. "
            "Competition Day 1 is the 3-hour Revit Architecture Challenge to design a compact community library or building, "
            "and Competition Day 2 is the 4-hour solo Fusion Render Studio to recreate a real photograph as a photorealistic 3D scene."
        ),
        "answer_hi": (
            "डिज़ाइनएक्स स्टूडियो एसवीपीसीईटी नागपुर में 6 दिनों तक चलता है: 4 दिन की वर्कशॉप के बाद कुल 2 प्रतियोगिता राउंड होते हैं। "
            "पहले दिन 3 घंटे का रेविट आर्किटेक्चर चैलेंज और दूसरे दिन 4 घंटे का सोलो फ्यूजन रेंडर स्टूडियो होता है।"
        ),
        "keywords": (
            "designx rounds, designx total rounds, designx venue, designx studio rounds, "
            "how many rounds in designx, where is designx, डिज़ाइनएक्स राउंड, डिज़ाइनएक्स वेन्यू"
        ),
    },
    {
        "category": "Event Coordinators",
        "question": "Who are the coordinators for DesignX Studio?",
        "answer_en": "The coordinators for DesignX Studio are Waniya Margo at 7796042936 and Shivam Pote at 7057394594.",
        "answer_hi": "डिज़ाइनएक्स स्टूडियो के कोऑर्डिनेटर्स हैं वानिया मार्गो, नंबर 7796042936, और शिवम पोटे, नंबर 7057394594।",
        "keywords": "designx coordinators, designx coordinator, waniya margo, shivam pote, डिज़ाइनएक्स कोऑर्डिनेटर",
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
        "answer_hi": (
            "मैं विशेष रूप से सेंट विंसेंट पलोटी कॉलेज ऑफ इंजीनियरिंग एंड टेक्नोलॉजी के टेकनेक्स 2026 इवेंट का वॉइस असिस्टेंट हूँ, "
            "इसलिए मेरे पास सामान्य कॉलेज एडमिशन, हॉस्टल या प्लेसमेंट की जानकारी नहीं है। एडमिशन के लिए कृपया stvincentngp.edu.in पर जाएं। "
            "क्या आप टेकनेक्स 2026 के इवेंट्स, वेन्यू, राउंड्स या कोऑर्डिनेटर्स के बारे में जानना चाहेंगे?"
        ),
        "keywords": (
            "admission, admissions, admission process, college admission, btech admission, eligibility, "
            "tuition fee, scholarship, hostel, library timings, bus facility, transport, placement, placements, "
            "courses offered, dakhila, एडमिशन, दाखिला, हॉस्टल, प्लेसमेंट, छात्रवृत्ति"
        ),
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
                entry.answer_hi = item["answer_hi"]
                entry.keywords = item["keywords"]
                entry.status = "active"
                updated += 1
            else:
                db.add(KnowledgeEntry(
                    category_id=category.id,
                    question=item["question"],
                    answer_en=item["answer_en"],
                    answer_hi=item["answer_hi"],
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
