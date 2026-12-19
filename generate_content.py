#!/usr/bin/env python3
"""STUDYVERSE content generator.

Single source of truth for sample content. Produces:
  - app/src/main/assets/content.json   (offline demo mode in the app)
  - supabase/seed.sql                  (loads the same content into Supabase)

Boards, subjects and chapter lists are kept separate per board (see CATALOG and
BOARD_CHAPTERS). Chapter lists / notes / MCQs are SAMPLE content for demonstration:
have your subject experts verify and extend them in the admin tool before launch.

Run:  python3 tools/generate_content.py
"""
import json
import re
import urllib.parse
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def slug(s):
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")


BOARDS = [
    {"id": "cbse", "name": "CBSE", "full_name": "Central Board of Secondary Education"},
    {"id": "up", "name": "UP Board", "full_name": "Uttar Pradesh Madhyamik Shiksha Parishad"},
    {"id": "icse", "name": "ICSE", "full_name": "Council for the Indian School Certificate Examinations"},
]
STREAMS = [
    {"id": "pcm", "name": "Science (PCM)", "class_level": 12},
    {"id": "pcb", "name": "Science (PCB)", "class_level": 12},
    {"id": "commerce", "name": "Commerce", "class_level": 12},
    {"id": "arts", "name": "Arts / Humanities", "class_level": 12},
]
ALL4 = ["pcm", "pcb", "commerce", "arts"]

OFFICIAL = {
    "cbse": ("CBSE Academic (official)", "https://cbseacademic.nic.in"),
    "up": ("UP Board (official)", "https://upmsp.edu.in"),
    "icse": ("CISCE (official)", "https://www.cisce.org"),
}

# (name, canonical key, emoji, color, streams)  -- streams [] = shown for every stream / class 10
CATALOG = {
    "cbse": {
        10: [("Mathematics", "maths", "📐", "#2563FF", []), ("Science", "science", "🔬", "#0EA5A4", []),
             ("Social Science", "sst", "🌍", "#F59E0B", []), ("English", "english", "📖", "#7C3AED", []),
             ("Hindi", "hindi", "✍️", "#E11D48", []), ("Sanskrit", "sanskrit", "🕉️", "#B45309", [])],
        12: [("English Core", "english", "📖", "#7C3AED", ALL4), ("Hindi Core", "hindi", "✍️", "#E11D48", ALL4),
             ("Physics", "physics", "⚛️", "#2563FF", ["pcm", "pcb"]), ("Chemistry", "chemistry", "🧪", "#0EA5A4", ["pcm", "pcb"]),
             ("Mathematics", "maths", "📐", "#1D4ED8", ["pcm", "commerce"]), ("Biology", "biology", "🧬", "#16A34A", ["pcb"]),
             ("Computer Science", "cs", "💻", "#475569", ["pcm", "pcb"]),
             ("Accountancy", "accountancy", "📒", "#0F766E", ["commerce"]), ("Business Studies", "bst", "💼", "#9333EA", ["commerce"]),
             ("Economics", "economics", "📈", "#EA580C", ["commerce", "arts"]),
             ("History", "history", "🏛️", "#B45309", ["arts"]), ("Geography", "geography", "🗺️", "#15803D", ["arts"]),
             ("Political Science", "polsci", "🗳️", "#BE123C", ["arts"]), ("Sociology", "sociology", "👥", "#6D28D9", ["arts"]),
             ("Psychology", "psychology", "🧠", "#DB2777", ["arts"]), ("Physical Education", "pe", "🏃", "#65A30D", ALL4)],
    },
    "up": {
        10: [("Mathematics", "maths", "📐", "#2563FF", []), ("Science", "science", "🔬", "#0EA5A4", []),
             ("Social Science", "sst", "🌍", "#F59E0B", []), ("English", "english", "📖", "#7C3AED", []),
             ("Hindi", "hindi", "✍️", "#E11D48", []), ("Sanskrit", "sanskrit", "🕉️", "#B45309", []),
             ("Home Science", "homesci", "🏠", "#DB2777", [])],
        12: [("English", "english", "📖", "#7C3AED", ALL4), ("Hindi", "hindi", "✍️", "#E11D48", ALL4),
             ("Physics", "physics", "⚛️", "#2563FF", ["pcm", "pcb"]), ("Chemistry", "chemistry", "🧪", "#0EA5A4", ["pcm", "pcb"]),
             ("Mathematics", "maths", "📐", "#1D4ED8", ["pcm", "commerce"]), ("Biology", "biology", "🧬", "#16A34A", ["pcb"]),
             ("Computer Science", "cs", "💻", "#475569", ["pcm", "pcb"]),
             ("Accountancy", "accountancy", "📒", "#0F766E", ["commerce"]), ("Business Studies", "bst", "💼", "#9333EA", ["commerce"]),
             ("Economics", "economics", "📈", "#EA580C", ["commerce", "arts"]),
             ("History", "history", "🏛️", "#B45309", ["arts"]), ("Geography", "geography", "🗺️", "#15803D", ["arts"]),
             ("Civics", "polsci", "🗳️", "#BE123C", ["arts"]), ("Sociology", "sociology", "👥", "#6D28D9", ["arts"]),
             ("Sanskrit", "sanskrit", "🕉️", "#B45309", ["arts"]), ("Home Science", "homesci", "🏠", "#DB2777", ["pcb", "arts"])],
    },
    "icse": {
        10: [("Mathematics", "maths", "📐", "#2563FF", []), ("Physics", "physics", "⚛️", "#1D4ED8", []),
             ("Chemistry", "chemistry", "🧪", "#0EA5A4", []), ("Biology", "biology", "🧬", "#16A34A", []),
             ("History & Civics", "histcivics", "🏛️", "#B45309", []), ("Geography", "geography", "🗺️", "#15803D", []),
             ("English", "english", "📖", "#7C3AED", []), ("Hindi", "hindi", "✍️", "#E11D48", []),
             ("Computer Applications", "compapp", "💻", "#475569", [])],
        12: [("English", "english", "📖", "#7C3AED", ALL4), ("Hindi", "hindi", "✍️", "#E11D48", ALL4),
             ("Physics", "physics", "⚛️", "#2563FF", ["pcm", "pcb"]), ("Chemistry", "chemistry", "🧪", "#0EA5A4", ["pcm", "pcb"]),
             ("Mathematics", "maths", "📐", "#1D4ED8", ["pcm", "commerce"]), ("Biology", "biology", "🧬", "#16A34A", ["pcb"]),
             ("Computer Science", "cs", "💻", "#475569", ["pcm", "pcb"]),
             ("Accounts", "accountancy", "📒", "#0F766E", ["commerce"]), ("Commerce", "commerce", "🛒", "#7C3AED", ["commerce"]),
             ("Business Studies", "bst", "💼", "#9333EA", ["commerce"]), ("Economics", "economics", "📈", "#EA580C", ["commerce", "arts"]),
             ("History", "history", "🏛️", "#B45309", ["arts"]), ("Geography", "geography", "🗺️", "#15803D", ["arts"]),
             ("Political Science", "polsci", "🗳️", "#BE123C", ["arts"]), ("Sociology", "sociology", "👥", "#6D28D9", ["arts"]),
             ("Psychology", "psychology", "🧠", "#DB2777", ["arts"]), ("Physical Education", "pe", "🏃", "#65A30D", ALL4)],
    },
}

# ---- chapter lists: (canonical key, class) shared default; BOARD_CHAPTERS overrides per board ----
CH = {
    ("maths", 10): ["Real Numbers", "Polynomials", "Pair of Linear Equations in Two Variables", "Quadratic Equations",
                    "Arithmetic Progressions", "Triangles", "Coordinate Geometry", "Introduction to Trigonometry",
                    "Some Applications of Trigonometry", "Circles", "Areas Related to Circles", "Surface Areas and Volumes",
                    "Statistics", "Probability"],
    ("science", 10): ["Chemical Reactions and Equations", "Acids, Bases and Salts", "Metals and Non-metals", "Carbon and its Compounds",
                      "Life Processes", "Control and Coordination", "How do Organisms Reproduce?", "Heredity",
                      "Light - Reflection and Refraction", "The Human Eye and the Colourful World", "Electricity",
                      "Magnetic Effects of Electric Current", "Our Environment"],
    ("sst", 10): ["The Rise of Nationalism in Europe", "Nationalism in India", "The Making of a Global World", "The Age of Industrialisation",
                  "Print Culture and the Modern World", "Resources and Development", "Forest and Wildlife Resources", "Water Resources",
                  "Agriculture", "Minerals and Energy Resources", "Manufacturing Industries", "Lifelines of National Economy",
                  "Power-sharing", "Federalism", "Gender, Religion and Caste", "Political Parties", "Outcomes of Democracy",
                  "Development", "Sectors of the Indian Economy", "Money and Credit", "Globalisation and the Indian Economy", "Consumer Rights"],
    ("english", 10): ["A Letter to God", "Nelson Mandela: Long Walk to Freedom", "Two Stories about Flying", "From the Diary of Anne Frank",
                      "Glimpses of India", "Mijbil the Otter", "Madam Rides the Bus", "The Sermon at Benares", "The Proposal"],
    ("hindi", 10): ["सूरदास के पद", "राम-लक्ष्मण-परशुराम संवाद", "सवैया और कवित्त", "आत्मकथ्य", "उत्साह और अट नहीं रही है",
                    "यह दंतुरहित मुस्कान और फसल", "छाया मत छूना", "कन्यादान"],
    ("sanskrit", 10): ["शुचिपर्यावरणम्", "बुद्धिर्बलवती सदा", "शिशुलालनम्", "जननी तुल्यवत्सला", "सुभाषितानि", "सौहार्दं प्रकृतेः शोभा", "विचित्रः साक्षी"],
    ("physics", 12): ["Electric Charges and Fields", "Electrostatic Potential and Capacitance", "Current Electricity", "Moving Charges and Magnetism",
                      "Magnetism and Matter", "Electromagnetic Induction", "Alternating Current", "Electromagnetic Waves",
                      "Ray Optics and Optical Instruments", "Wave Optics", "Dual Nature of Radiation and Matter", "Atoms", "Nuclei",
                      "Semiconductor Electronics"],
    ("chemistry", 12): ["Solutions", "Electrochemistry", "Chemical Kinetics", "The d- and f-Block Elements", "Coordination Compounds",
                        "Haloalkanes and Haloarenes", "Alcohols, Phenols and Ethers", "Aldehydes, Ketones and Carboxylic Acids",
                        "Amines", "Biomolecules"],
    ("maths", 12): ["Relations and Functions", "Inverse Trigonometric Functions", "Matrices", "Determinants", "Continuity and Differentiability",
                    "Application of Derivatives", "Integrals", "Application of Integrals", "Differential Equations", "Vector Algebra",
                    "Three Dimensional Geometry", "Linear Programming", "Probability"],
    ("biology", 12): ["Sexual Reproduction in Flowering Plants", "Human Reproduction", "Reproductive Health", "Principles of Inheritance and Variation",
                      "Molecular Basis of Inheritance", "Evolution", "Human Health and Disease", "Microbes in Human Welfare",
                      "Biotechnology: Principles and Processes", "Biotechnology and its Applications", "Organisms and Populations",
                      "Ecosystem", "Biodiversity and Conservation"],
    ("accountancy", 12): ["Accounting for Partnership Firms - Fundamentals", "Reconstitution of a Partnership Firm", "Dissolution of a Partnership Firm",
                          "Accounting for Share Capital", "Issue and Redemption of Debentures", "Financial Statements of a Company",
                          "Analysis of Financial Statements", "Accounting Ratios", "Cash Flow Statement"],
    ("bst", 12): ["Nature and Significance of Management", "Principles of Management", "Business Environment", "Planning", "Organising",
                  "Staffing", "Directing", "Controlling", "Financial Management", "Financial Markets", "Marketing Management", "Consumer Protection"],
    ("economics", 12): ["Introduction to Microeconomics", "Theory of Consumer Behaviour", "Production and Costs",
                        "The Theory of the Firm under Perfect Competition", "Market Equilibrium", "National Income Accounting",
                        "Money and Banking", "Determination of Income and Employment", "Government Budget and the Economy", "Balance of Payments"],
    ("history", 12): ["Bricks, Beads and Bones", "Kings, Farmers and Towns", "Kinship, Caste and Class", "Thinkers, Beliefs and Buildings",
                      "Through the Eyes of Travellers", "Bhakti-Sufi Traditions", "An Imperial Capital: Vijayanagara",
                      "Peasants, Zamindars and the State", "Kings and Chronicles", "Colonialism and the Countryside", "Rebels and the Raj",
                      "Mahatma Gandhi and the Nationalist Movement", "Understanding Partition", "Framing the Constitution"],
    ("geography", 12): ["Human Geography: Nature and Scope", "The World Population", "Human Development", "Primary Activities", "Secondary Activities",
                        "Tertiary and Quaternary Activities", "Transport and Communication", "International Trade", "Human Settlements"],
    ("polsci", 12): ["The Cold War Era", "The End of Bipolarity", "US Hegemony in World Politics", "Alternative Centres of Power",
                     "Contemporary South Asia", "International Organisations", "Security in the Contemporary World",
                     "Environment and Natural Resources", "Globalisation", "Challenges of Nation Building", "Era of One-Party Dominance",
                     "Politics of Planned Development", "India's External Relations", "Challenges to the Congress System",
                     "Crisis of the Democratic Order", "Rise of Popular Movements", "Regional Aspirations", "Recent Developments in Indian Politics"],
    ("sociology", 12): ["Introducing Indian Society", "The Demographic Structure of Indian Society", "Social Institutions: Continuity and Change",
                        "The Market as a Social Institution", "Patterns of Social Inequality and Exclusion", "The Challenges of Cultural Diversity",
                        "Structural Change", "Cultural Change", "The Story of Indian Democracy", "Change and Development in Rural Society",
                        "Change and Development in Industrial Society", "Globalisation and Social Change", "Mass Media and Communications", "Social Movements"],
    ("english", 12): ["The Last Lesson", "Lost Spring", "Deep Water", "The Rattrap", "Indigo", "Poets and Pancakes", "The Interview", "Going Places"],
    ("hindi", 12): ["आत्मपरिचय", "पतंग", "कविता के बहाने", "कैमरे में बंद अपाहिज", "उषा", "बादल राग", "बाज़ार दर्शन",
                    "काले मेघा पानी दे", "पहलवान की ढोलक", "शिरीष के फूल"],
}
BOARD_CHAPTERS = {
    ("icse", "maths", 10): ["Goods and Services Tax (GST)", "Banking", "Shares and Dividends", "Linear Inequations", "Quadratic Equations",
                            "Ratio and Proportion", "Matrices", "Arithmetic Progressions", "Geometric Progression", "Coordinate Geometry",
                            "Similarity", "Loci", "Circles", "Mensuration", "Trigonometry", "Statistics", "Probability"],
    ("icse", "physics", 10): ["Force, Work, Power and Energy", "Machines", "Refraction of Light at Plane Surfaces", "Refraction through a Lens",
                              "Spectrum", "Sound", "Current Electricity", "Household Circuits", "Electro-magnetism", "Calorimetry", "Radioactivity"],
    ("icse", "chemistry", 10): ["Periodic Table", "Chemical Bonding", "Acids, Bases and Salts", "Analytical Chemistry", "Mole Concept and Stoichiometry",
                                "Electrolysis", "Metallurgy", "Study of Compounds", "Organic Chemistry"],
    ("icse", "biology", 10): ["Cell Cycle and Structure of Chromosomes", "Genetics", "Absorption by Roots", "Transpiration", "Photosynthesis",
                              "Chemical Coordination in Plants", "Circulatory System", "Excretory System", "Nervous System and Sense Organs",
                              "Endocrine System", "Reproductive System", "Human Evolution", "Pollution"],
    ("icse", "histcivics", 10): ["The Union Parliament", "The Union Executive", "The Judiciary", "The First War of Independence, 1857",
                                 "Growth of Nationalism", "Mahatma Gandhi and the National Movement", "Quit India Movement",
                                 "Independence and Partition of India", "The Contemporary World"],
    ("icse", "geography", 10): ["Interpretation of Topographical Maps", "Locating Places on the Map", "Climate of India", "Soil Resources",
                                "Natural Vegetation", "Water Resources", "Minerals and Energy Resources", "Agriculture", "Manufacturing Industries",
                                "Transport", "Waste Management"],
    ("icse", "english", 10): ["Composition - Essay Writing", "Letter Writing", "Notice, Email and Report", "Grammar - Tenses and Verb Forms",
                              "Prepositions, Conjunctions and Transformations", "Comprehension and Precis"],
    ("icse", "compapp", 10): ["Values and Types of Data", "Operators in Java", "Conditional Statements", "Iterative Constructs", "Nested Loops",
                              "Classes and Objects", "Methods", "Arrays", "String Handling"],
}
GENERIC = ["Unit 1: Foundations", "Unit 2: Core Concepts", "Unit 3: Applications"]

# ---- real sample content, keyed by exact chapter title ----
C = {}


def add(title, notes, revision, mcqs, imp=(), short=(), long=()):
    C[title] = dict(notes=notes, revision=revision, mcqs=mcqs, imp=list(imp), short=list(short), long=list(long))


add("Real Numbers",
    "# Real Numbers\n\n## Euclid's division lemma\nFor positive integers a and b there exist unique q and r with a = bq + r, 0 <= r < b. Repeating this gives Euclid's algorithm for the HCF.\n\n## Fundamental Theorem of Arithmetic\nEvery composite number can be written as a product of primes, and this factorisation is unique apart from the order of the primes.\n\n## Key results\n- For two positive integers: HCF x LCM = product of the numbers.\n- sqrt(2), sqrt(3), sqrt(5) are irrational (proof by contradiction).\n- A rational p/q (lowest terms) has a terminating decimal expansion only if q = 2^m x 5^n.",
    "- a = bq + r, 0 <= r < b\n- HCF x LCM = a x b (two numbers only)\n- Terminating decimal <=> denominator of form 2^m 5^n\n- Rational + irrational = irrational",
    [("The HCF of 96 and 404 is", ["2", "4", "8", "12"], 1, "96 = 2^5 x 3 and 404 = 2^2 x 101, so HCF = 2^2 = 4."),
     ("If HCF of two numbers is 9 and LCM is 90, and one number is 18, the other number is", ["30", "45", "54", "90"], 1, "HCF x LCM = product, so other = (9 x 90)/18 = 45."),
     ("Which of the following is an irrational number?", ["sqrt(4)", "22/7", "sqrt(7)", "0.333..."], 2, "sqrt(7) is not a perfect square root, so it is irrational. The others are rational."),
     ("Which of these has a terminating decimal expansion?", ["1/3", "7/40", "5/12", "2/7"], 1, "40 = 2^3 x 5 only has factors 2 and 5, so 7/40 = 0.175 terminates."),
     ("The prime factorisation of 156 is", ["2 x 3 x 13", "2^2 x 3 x 13", "2^2 x 3^2 x 13", "2^3 x 3 x 13"], 1, "156 = 4 x 39 = 2^2 x 3 x 13.")],
    imp=["State and prove that sqrt(2) is irrational.", "Use Euclid's division algorithm to find the HCF of 135 and 225."],
    short=[("State the Fundamental Theorem of Arithmetic.", "Every composite number can be expressed as a product of primes, and this factorisation is unique, apart from the order in which the prime factors occur.")],
    long=[("Prove that sqrt(3) is irrational.", "Assume sqrt(3) = p/q in lowest terms (p, q integers, q != 0). Then p^2 = 3q^2, so 3 divides p^2 and therefore 3 divides p. Let p = 3m. Then 9m^2 = 3q^2, i.e. q^2 = 3m^2, so 3 divides q. Now 3 divides both p and q, contradicting lowest terms. Hence sqrt(3) is irrational.")])
add("Quadratic Equations",
    "# Quadratic Equations\n\nStandard form: ax^2 + bx + c = 0, a != 0.\n\n## Solving\n- Factorisation: split the middle term.\n- Quadratic formula: x = (-b +/- sqrt(b^2 - 4ac)) / 2a.\n\n## Discriminant D = b^2 - 4ac\n- D > 0: two distinct real roots\n- D = 0: two equal real roots\n- D < 0: no real roots\n\nSum of roots = -b/a, product of roots = c/a.",
    "- ax^2+bx+c=0, a != 0\n- D = b^2 - 4ac decides the nature of roots\n- Sum = -b/a, Product = c/a",
    [("Which of the following is a quadratic equation?", ["(x+1)^2 = 2(x-3)", "x(x+1)+8 = (x+2)(x-2)", "x^3 + 2x = 5", "2x + 3 = 0"], 0, "(x+1)^2 = 2(x-3) simplifies to x^2 + 7 = 0, which is quadratic. The second simplifies to a linear equation."),
     ("The roots of x^2 - 5x + 6 = 0 are", ["2 and 3", "-2 and -3", "1 and 6", "-1 and -6"], 0, "x^2 - 5x + 6 = (x-2)(x-3)."),
     ("The nature of roots of 2x^2 - 4x + 3 = 0 is", ["Two distinct real roots", "Two equal real roots", "No real roots", "Cannot be determined"], 2, "D = 16 - 24 = -8 < 0, so no real roots."),
     ("For what positive value of k does x^2 - kx + 9 = 0 have equal roots?", ["3", "6", "9", "12"], 1, "D = k^2 - 36 = 0, so k = 6 (positive)."),
     ("The sum of the roots of 3x^2 - 9x + 2 = 0 is", ["3", "-3", "2/3", "9"], 0, "Sum = -b/a = 9/3 = 3.")],
    imp=["Find the value of k for which kx(x-2) + 6 = 0 has two equal roots.", "A train travels 360 km at a uniform speed. If the speed had been 5 km/h more, it would have taken 1 hour less. Find the speed."],
    short=[("Write the discriminant condition for real and equal roots.", "The roots are real and equal when D = b^2 - 4ac = 0, and each root is -b/2a.")],
    long=[("Solve 2x^2 - 7x + 3 = 0 by factorisation.", "Split the middle term: 2x^2 - 6x - x + 3 = 2x(x-3) - 1(x-3) = (2x-1)(x-3). So x = 1/2 or x = 3.")])
add("Arithmetic Progressions",
    "# Arithmetic Progressions\n\nA sequence where each term is obtained by adding a fixed number d (common difference).\n\n- nth term: a_n = a + (n-1)d\n- Sum of first n terms: S_n = n/2 [2a + (n-1)d] = n/2 (a + l)\n- Sum of first n natural numbers: n(n+1)/2",
    "- a_n = a + (n-1)d\n- S_n = n/2 [2a + (n-1)d]\n- d = a_(n+1) - a_n",
    [("The 10th term of the AP 2, 7, 12, ... is", ["42", "47", "52", "57"], 1, "a_10 = 2 + 9 x 5 = 47."),
     ("The sum of the first 20 natural numbers is", ["190", "200", "210", "420"], 2, "n(n+1)/2 = 20 x 21 / 2 = 210."),
     ("The common difference of the AP 3, 1, -1, -3, ... is", ["2", "-2", "1", "-1"], 1, "d = 1 - 3 = -2."),
     ("Which term of the AP 3, 8, 13, ... is 78?", ["14th", "15th", "16th", "17th"], 2, "3 + (n-1)5 = 78 gives n - 1 = 15, so n = 16."),
     ("The sum of the first 10 terms of an AP with a = 5 and d = 3 is", ["165", "175", "185", "195"], 2, "S10 = 10/2 [10 + 27] = 5 x 37 = 185.")],
    imp=["Find the sum of all two-digit numbers divisible by 3."],
    short=[("Write the formula for the sum of n terms of an AP.", "S_n = n/2 [2a + (n-1)d], where a is the first term and d the common difference.")])
add("Chemical Reactions and Equations",
    "# Chemical Reactions and Equations\n\n- A balanced equation has equal numbers of atoms of each element on both sides (law of conservation of mass).\n- Types: combination, decomposition, displacement, double displacement, oxidation-reduction.\n- Exothermic reactions release heat; endothermic absorb heat.\n- Corrosion (rusting) and rancidity are everyday oxidation reactions.",
    "- Balance equations by atom count\n- Combination: A + B -> AB\n- Decomposition: AB -> A + B\n- Displacement: A + BC -> AC + B",
    [("Rusting of iron is an example of", ["Physical change", "Oxidation (corrosion)", "Decomposition", "Displacement"], 1, "Iron slowly reacts with oxygen and moisture to form hydrated iron oxide."),
     ("Zn + CuSO4 -> ZnSO4 + Cu is a", ["Combination reaction", "Decomposition reaction", "Displacement reaction", "Double displacement reaction"], 2, "Zinc, being more reactive, displaces copper from its salt."),
     ("In 3Fe + xH2O -> Fe3O4 + 4H2, the value of x is", ["2", "3", "4", "6"], 2, "Oxygen atoms: x = 4 (Fe3O4 has four O)."),
     ("Slaking of lime (CaO + H2O -> Ca(OH)2) is", ["An endothermic combination reaction", "An exothermic combination reaction", "An endothermic decomposition", "A displacement reaction"], 1, "Two substances combine and heat is released."),
     ("Silver chloride turns grey in sunlight because of", ["Photolytic decomposition", "Thermal decomposition", "Electrolysis", "Neutralisation"], 0, "Light splits AgCl into silver and chlorine.")])
add("Electricity",
    "# Electricity\n\n- Current I = Q/t (ampere). Potential difference V = W/Q (volt).\n- Ohm's law: V = IR.\n- Resistance R = rho l / A.\n- Series: R = R1 + R2 + ...; Parallel: 1/R = 1/R1 + 1/R2 + ...\n- Heating effect: H = I^2 R t. Power P = VI.\n- 1 kWh = 3.6 x 10^6 J.",
    "- V = IR\n- R = rho l/A\n- P = VI = I^2R = V^2/R\n- 1 kWh = 3.6 x 10^6 J",
    [("The SI unit of resistance is", ["Ampere", "Volt", "Ohm", "Watt"], 2, "Resistance is measured in ohms (symbol Omega)."),
     ("A 6 V battery is connected across a 3 ohm resistor. The current is", ["0.5 A", "2 A", "9 A", "18 A"], 1, "I = V/R = 6/3 = 2 A."),
     ("Two 6 ohm resistors in parallel have an equivalent resistance of", ["12 ohm", "6 ohm", "3 ohm", "1.5 ohm"], 2, "1/R = 1/6 + 1/6 = 1/3."),
     ("1 kilowatt-hour equals", ["3.6 x 10^3 J", "3.6 x 10^6 J", "36 x 10^6 J", "1 x 10^3 J"], 1, "1000 W x 3600 s = 3.6 x 10^6 J."),
     ("If the length of a wire is doubled (same material and area), its resistance", ["Halves", "Doubles", "Becomes four times", "Stays the same"], 1, "R is directly proportional to length.")],
    imp=["Derive the expression for the equivalent resistance of three resistors in series."],
    short=[("State Ohm's law.", "At constant temperature, the current through a conductor is directly proportional to the potential difference across its ends: V = IR.")],
    long=[("Three resistors of 2, 3 and 6 ohm are joined in parallel across a 6 V battery. Find the total current.", "1/R = 1/2 + 1/3 + 1/6 = 1, so R = 1 ohm. I = V/R = 6/1 = 6 A.")])
add("Light - Reflection and Refraction",
    "# Light - Reflection and Refraction\n\n- Mirror formula: 1/v + 1/u = 1/f, with f = R/2.\n- Magnification m = h'/h = -v/u.\n- Snell's law: sin i / sin r = constant (refractive index n = c/v).\n- Lens formula: 1/v - 1/u = 1/f; power P = 1/f (f in metres), unit dioptre.\n- Sign convention: distances measured from the pole/optical centre; along the direction of incident light is positive.",
    "- 1/v + 1/u = 1/f\n- n = c/v\n- P = 1/f (metres)\n- Plane mirror: virtual, erect, same size",
    [("The focal length of a concave mirror of radius of curvature 20 cm is", ["5 cm", "10 cm", "20 cm", "40 cm"], 1, "f = R/2 = 10 cm."),
     ("The image formed by a plane mirror is", ["Real and inverted", "Virtual and erect", "Real and erect", "Virtual and inverted"], 1, "Plane mirrors form virtual, erect images of the same size."),
     ("If the refractive index of glass is 1.5, the speed of light in glass is (c = 3 x 10^8 m/s)", ["1 x 10^8 m/s", "2 x 10^8 m/s", "4.5 x 10^8 m/s", "3 x 10^8 m/s"], 1, "v = c/n = 3 x 10^8 / 1.5 = 2 x 10^8 m/s."),
     ("The power of a convex lens of focal length 50 cm is", ["+0.5 D", "+2 D", "-2 D", "+5 D"], 1, "P = 1/0.5 m = +2 D."),
     ("A convex mirror is used as a rear-view mirror because it", ["Forms a magnified image", "Forms a real image", "Gives a wider field of view with an erect image", "Forms inverted images"], 2, "It always forms virtual, erect, diminished images, covering a wide field.")],
    imp=["List the characteristics of the image formed by a concave mirror when the object is between F and C."],
    short=[("State the laws of reflection.", "(1) The angle of incidence equals the angle of reflection. (2) The incident ray, reflected ray and normal lie in the same plane.")])
add("Electric Charges and Fields",
    "# Electric Charges and Fields\n\n- Charge is quantised (q = ne) and conserved.\n- Coulomb's law: F = k q1 q2 / r^2, k = 9 x 10^9 N m^2 C^-2.\n- Electric field of a point charge: E = kq/r^2.\n- Gauss's law: flux through a closed surface = q_enclosed / epsilon_0.\n- Dipole moment p = q x 2a (unit C m).",
    "- F = k q1 q2 / r^2\n- E = kq/r^2\n- Flux = q_in / epsilon_0\n- p = 2aq",
    [("The SI unit of electric charge is", ["Ampere", "Coulomb", "Farad", "Volt"], 1, "Charge is measured in coulombs."),
     ("If the distance between two point charges is doubled, the force between them becomes", ["Half", "Double", "One-fourth", "Four times"], 2, "F is proportional to 1/r^2."),
     ("The electric field due to a point charge varies with distance r as", ["r", "1/r", "1/r^2", "1/r^3"], 2, "E = kq/r^2."),
     ("The net electric flux through a closed surface enclosing charge q in vacuum is", ["q epsilon_0", "q / epsilon_0", "Zero", "q^2 / epsilon_0"], 1, "Gauss's law."),
     ("The SI unit of electric dipole moment is", ["C", "C m", "N C^-1", "V m"], 1, "p = charge x distance.")],
    imp=["State Gauss's law and use it to find the electric field due to an infinitely long charged wire."])
add("Current Electricity",
    "# Current Electricity\n\n- Drift velocity v_d = eE tau / m; current I = n A e v_d.\n- Ohm's law and resistivity: rho = m / (n e^2 tau).\n- Resistance of metals increases with temperature.\n- Kirchhoff's laws: junction rule (conservation of charge) and loop rule (conservation of energy).\n- Wheatstone bridge balance: P/Q = R/S.",
    "- I = nAe v_d\n- Junction rule: sum I = 0\n- Loop rule: sum V = 0\n- Balanced bridge: P/Q = R/S",
    [("The drift velocity of electrons in a typical conductor is of the order of", ["10^8 m/s", "10^3 m/s", "10^-4 m/s", "1 m/s"], 2, "Drift velocity is very small, about 0.1 mm/s to 1 mm/s."),
     ("Resistivity of a material depends on", ["Length of the wire", "Area of cross-section", "Nature of material and temperature", "Current through it"], 2, "Resistivity is a property of the material and temperature."),
     ("Kirchhoff's junction rule is based on conservation of", ["Energy", "Charge", "Momentum", "Mass"], 1, "Charge entering a junction equals charge leaving."),
     ("A Wheatstone bridge is balanced when", ["P/Q = R/S", "P x Q = R x S", "P + Q = R + S", "P = Q"], 0, "At balance, no current flows through the galvanometer."),
     ("With a rise in temperature, the resistance of a metallic conductor", ["Increases", "Decreases", "Remains the same", "Becomes zero"], 0, "More frequent collisions reduce relaxation time.")],
    imp=["Derive the relation between drift velocity and current."])
add("Matrices",
    "# Matrices\n\n- A matrix of m rows and n columns has order m x n.\n- Types: row, column, square, diagonal, scalar, identity, zero.\n- Symmetric: A^T = A; skew-symmetric: A^T = -A.\n- Multiplication AB is defined only if columns of A = rows of B.\n- Every square matrix = symmetric + skew-symmetric matrix.",
    "- (AB)^T = B^T A^T\n- AI = IA = A\n- A = (A + A^T)/2 + (A - A^T)/2",
    [("A matrix with 3 rows and 4 columns has order", ["4 x 3", "3 x 4", "3 x 3", "12 x 1"], 1, "Order is rows x columns."),
     ("A symmetric matrix satisfies", ["A^T = -A", "A^T = A", "A^2 = A", "A = I"], 1, "By definition, A^T = A."),
     ("If A is 2 x 3 and B is 3 x 2, then AB has order", ["3 x 3", "2 x 2", "2 x 3", "3 x 2"], 1, "Result takes rows of A and columns of B."),
     ("For a square matrix A of order n, AI equals", ["0", "I", "A", "A^T"], 2, "Identity matrix is the multiplicative identity."),
     ("If A = [[1, 2], [3, 4]], then A + A^T is", ["[[2, 5], [5, 8]]", "[[2, 4], [6, 8]]", "[[1, 3], [2, 4]]", "[[0, 1], [1, 0]]"], 0, "A^T = [[1, 3], [2, 4]]; adding gives [[2, 5], [5, 8]].")],
    short=[("Define a skew-symmetric matrix.", "A square matrix A is skew-symmetric if A^T = -A; all its diagonal elements are zero.")])
add("Solutions",
    "# Solutions\n\n- Molarity = moles of solute / litres of solution; molality = moles of solute / kg of solvent.\n- Raoult's law: relative lowering of vapour pressure = mole fraction of the non-volatile solute.\n- Colligative properties depend on the number of solute particles: lowering of vapour pressure, elevation of boiling point, depression of freezing point, osmotic pressure.\n- Van't Hoff factor i accounts for association/dissociation.",
    "- delta Tb = Kb m\n- pi = CRT\n- i > 1 for dissociation",
    [("Molarity is defined as moles of solute per", ["Kilogram of solvent", "Litre of solution", "Litre of solvent", "100 g of solution"], 1, "Molarity (M) uses volume of solution."),
     ("Which of the following is a colligative property?", ["Osmotic pressure", "Density", "Colour", "Viscosity"], 0, "Osmotic pressure depends on number of solute particles."),
     ("The Van't Hoff factor for completely dissociated NaCl is", ["1", "2", "3", "0.5"], 1, "NaCl gives Na+ and Cl-, so i = 2."),
     ("The unit of molal elevation constant Kb is", ["K mol^-1", "K kg mol^-1", "K mol kg^-1", "mol kg^-1"], 1, "delta Tb = Kb m, so Kb has unit K kg mol^-1."),
     ("Raoult's law for a solution with a non-volatile solute relates lowering of vapour pressure to", ["Temperature only", "Mole fraction of the solute", "Volume of the solvent", "Colour of the solution"], 1, "Relative lowering equals mole fraction of solute.")])
add("Introduction to Microeconomics",
    "# Introduction to Microeconomics\n\n- Microeconomics studies the behaviour of individual economic agents such as households and firms.\n- Scarcity: wants are unlimited, resources are limited.\n- Central problems: what to produce, how to produce, for whom to produce.\n- Opportunity cost: value of the next best alternative given up.\n- The PPC is concave to the origin due to increasing marginal opportunity cost.",
    "- Scarcity -> choice -> opportunity cost\n- PPC: concave, shows resource limits",
    [("Microeconomics studies", ["The economy as a whole", "Behaviour of individual economic agents", "Only government finances", "International trade only"], 1, "Micro focuses on households, firms and markets."),
     ("The basic cause of the economic problem is", ["Scarcity of resources", "High prices", "Taxation", "Unemployment"], 0, "Limited resources versus unlimited wants."),
     ("Which is NOT a central problem of an economy?", ["What to produce", "How to produce", "For whom to produce", "Where to export"], 3, "The three central problems are what, how and for whom."),
     ("Opportunity cost is", ["Money cost of a good", "Value of next best alternative forgone", "Cost of production", "Total cost"], 1, "It is the cost of the choice not taken."),
     ("The production possibility curve is concave because of", ["Increasing marginal opportunity cost", "Constant opportunity cost", "Falling prices", "Taxes"], 0, "Resources are not equally efficient in all uses.")])


# ---- build ----
def chapters_for(board, key, cls):
    return BOARD_CHAPTERS.get((board, key, cls)) or CH.get((key, cls)) or GENERIC


def generic_notes(title):
    return (f"# {title}\n\n*Sample placeholder - replace this chapter's content from the admin tool.*\n\n"
            "## What you will learn\n- Key ideas of the chapter\n- Important definitions and formulae\n- Exam-style applications\n\n"
            "## Study tip\nRead the prescribed textbook chapter first, then attempt the practice questions.")


def video_url(q):
    return "https://www.youtube.com/results?search_query=" + urllib.parse.quote(q)


subjects, chapters, resources, questions, tests, tq = [], [], [], [], [], []
qid_seen = {}


def new_res(sid, cid, typ, title, content="", url=""):
    resources.append({"id": f"r{len(resources) + 1}", "subject_id": sid, "chapter_id": cid, "type": typ,
                      "title": title, "content": content, "url": url})


for board in BOARDS:
    b = board["id"]
    for cls in (10, 12):
        for (name, key, emoji, color, streams) in CATALOG[b][cls]:
            sid = f"{b}-{cls}-{slug(name)}"
            subjects.append({"id": sid, "board_id": b, "class_level": cls, "stream_ids": streams, "name": name,
                             "icon": emoji, "color": color})
            label, url = OFFICIAL[b]
            new_res(sid, None, "pdf", "Official textbooks & syllabus" if b != "icse" else "Official syllabus (CISCE)",
                    "Open the board's official resources.", "https://ncert.nic.in/textbook.php" if b != "icse" else url)
            new_res(sid, None, "sample", f"Sample papers - {label}", "Official sample question papers.", url)
            new_res(sid, None, "pyq", f"Previous year papers - {label}", "Official previous year question papers.", url)
            new_res(sid, None, "video", f"Video lessons - {name} Class {cls}", "YouTube search for video lessons.",
                    video_url(f"{name} class {cls} {board['name']}"))
            subj_q = []
            chapters_with_q = 0
            for i, title in enumerate(chapters_for(b, key, cls), start=1):
                cid = f"{sid}-ch{i:02d}"
                data = C.get(title)
                chapters.append({"id": cid, "subject_id": sid, "number": i, "title": title,
                                 "notes": data["notes"] if data else generic_notes(title),
                                 "revision": data["revision"] if data else "- Revise key definitions\n- Practise previous questions"})
                if data:
                    for q in data["imp"]:
                        new_res(sid, cid, "important", q)
                    for q, a in data["short"]:
                        new_res(sid, cid, "short", q, a)
                    for q, a in data["long"]:
                        new_res(sid, cid, "long", q, a)
                    new_res(sid, cid, "video", f"Video lesson: {title}", "YouTube search for this chapter.",
                            video_url(f"{title} class {cls} {name}"))
                    ids = []
                    for j, (text, opts, correct, expl) in enumerate(data["mcqs"], start=1):
                        qid = f"{cid}-q{j}"
                        questions.append({"id": qid, "subject_id": sid, "chapter_id": cid, "text": text, "options": opts,
                                          "correct_index": correct, "explanation": expl})
                        ids.append(qid)
                    subj_q += ids
                    chapters_with_q += 1
                    tests.append({"id": f"t-{cid}", "board_id": b, "class_level": cls, "subject_id": sid, "chapter_id": cid,
                                  "kind": "chapter", "title": f"{title} - Chapter Test", "duration_min": 10,
                                  "marks_per_question": 1, "negative_marks": 0, "question_ids": ids})
            if chapters_with_q >= 2:
                tests.append({"id": f"t-{sid}-subject", "board_id": b, "class_level": cls, "subject_id": sid, "chapter_id": None,
                              "kind": "subject", "title": f"{name} - Subject Test", "duration_min": 20, "marks_per_question": 1,
                              "negative_marks": 0, "question_ids": subj_q})
            if len(subj_q) >= 10:
                tests.append({"id": f"t-{sid}-mock", "board_id": b, "class_level": cls, "subject_id": sid, "chapter_id": None,
                              "kind": "mock", "title": f"{name} - Full Syllabus Mock (sample)", "duration_min": 30,
                              "marks_per_question": 2, "negative_marks": 0.5, "question_ids": list(reversed(subj_q))})

announcements = [
    {"id": "a1", "title": "Welcome to STUDYVERSE", "body": "Pick your board and class, read chapter notes and practise with timed tests."},
    {"id": "a2", "title": "Sample content", "body": "Notes and questions shown are demo content. Your admin team can replace them from the content manager."},
]

content = {"boards": BOARDS, "streams": STREAMS, "subjects": subjects, "chapters": chapters, "resources": resources,
           "questions": questions, "tests": tests, "announcements": announcements}

assets = ROOT / "app/src/main/assets"
assets.mkdir(parents=True, exist_ok=True)
(assets / "content.json").write_text(json.dumps(content, ensure_ascii=False, separators=(",", ":")), encoding="utf-8")


# ---- SQL seed ----
def q(v):
    if v is None:
        return "null"
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, (int, float)):
        return str(v)
    return "'" + str(v).replace("'", "''") + "'"


def arr(lst):
    return "ARRAY[" + ",".join(q(x) for x in lst) + "]::text[]" if lst else "ARRAY[]::text[]"


out = ["-- Generated by tools/generate_content.py. Safe to re-run (upserts).", "begin;"]
for r in BOARDS:
    out.append(f"insert into boards(id,name,full_name) values ({q(r['id'])},{q(r['name'])},{q(r['full_name'])}) on conflict (id) do update set name=excluded.name, full_name=excluded.full_name;")
for r in STREAMS:
    out.append(f"insert into streams(id,name,class_level) values ({q(r['id'])},{q(r['name'])},{r['class_level']}) on conflict (id) do update set name=excluded.name;")
for r in subjects:
    out.append(f"insert into subjects(id,board_id,class_level,stream_ids,name,icon,color) values ({q(r['id'])},{q(r['board_id'])},{r['class_level']},{arr(r['stream_ids'])},{q(r['name'])},{q(r['icon'])},{q(r['color'])}) on conflict (id) do update set name=excluded.name, stream_ids=excluded.stream_ids;")
for r in chapters:
    out.append(f"insert into chapters(id,subject_id,number,title,notes,revision) values ({q(r['id'])},{q(r['subject_id'])},{r['number']},{q(r['title'])},{q(r['notes'])},{q(r['revision'])}) on conflict (id) do update set title=excluded.title, notes=excluded.notes, revision=excluded.revision;")
for r in resources:
    out.append(f"insert into resources(id,subject_id,chapter_id,type,title,content,url) values ({q(r['id'])},{q(r['subject_id'])},{q(r['chapter_id'])},{q(r['type'])},{q(r['title'])},{q(r['content'])},{q(r['url'])}) on conflict (id) do update set title=excluded.title, content=excluded.content, url=excluded.url;")
for r in questions:
    out.append(f"insert into questions(id,subject_id,chapter_id,text,options,correct_index,explanation) values ({q(r['id'])},{q(r['subject_id'])},{q(r['chapter_id'])},{q(r['text'])},{q(json.dumps(r['options'], ensure_ascii=False))}::jsonb,{r['correct_index']},{q(r['explanation'])}) on conflict (id) do update set text=excluded.text, options=excluded.options, correct_index=excluded.correct_index, explanation=excluded.explanation;")
for r in tests:
    out.append(f"insert into tests(id,board_id,class_level,subject_id,chapter_id,kind,title,duration_min,marks_per_question,negative_marks,published) values ({q(r['id'])},{q(r['board_id'])},{r['class_level']},{q(r['subject_id'])},{q(r['chapter_id'])},{q(r['kind'])},{q(r['title'])},{r['duration_min']},{r['marks_per_question']},{r['negative_marks']},true) on conflict (id) do update set title=excluded.title, duration_min=excluded.duration_min;")
    for pos, qid in enumerate(r["question_ids"]):
        out.append(f"insert into test_questions(test_id,question_id,position) values ({q(r['id'])},{q(qid)},{pos}) on conflict do nothing;")
for r in announcements:
    out.append(f"insert into announcements(id,title,body) values ({q(r['id'])},{q(r['title'])},{q(r['body'])}) on conflict (id) do update set title=excluded.title, body=excluded.body;")
out.append("commit;")
(ROOT / "supabase").mkdir(exist_ok=True)
(ROOT / "supabase/seed.sql").write_text("\n".join(out) + "\n", encoding="utf-8")

print(f"boards={len(BOARDS)} subjects={len(subjects)} chapters={len(chapters)} resources={len(resources)} "
      f"questions={len(questions)} tests={len(tests)}")
