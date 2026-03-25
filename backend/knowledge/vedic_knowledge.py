"""
Curated Vedic knowledge base — texts, concepts, Sanskrit quotes, and metadata.
Each entry has: id, category, title, content, language (source), tags, sanskrit_ref.
"""

from typing import Optional, List, Dict, Any

VEDIC_KNOWLEDGE: List[Dict[str, Any]] = [
    # ── Vedas ──────────────────────────────────────────────────────────────────
    {
        "id": "v001",
        "category": "Vedas",
        "title": "Rigveda — The Oldest Veda",
        "content": (
            "The Rigveda is the oldest of the four Vedas, composed around 1500–1200 BCE. "
            "It consists of 1,028 hymns (suktas) organized into 10 mandalas (books), "
            "dedicated primarily to deities like Agni (fire), Indra (king of gods), "
            "Varuna (cosmic order), and the Adityas. The hymns are in Vedic Sanskrit "
            "and form the foundation of Hindu philosophy and ritual."
        ),
        "tags": ["rigveda", "veda", "hymns", "sanskrit", "agni", "indra", "mantra"],
        "sanskrit_ref": "ॐ तद्विष्णोः परमं पदं सदा पश्यन्ति सूरयः — Rigveda 1.22.20",
        "lang": "en"
    },
    {
        "id": "v002",
        "category": "Vedas",
        "title": "Samaveda — The Veda of Melodies",
        "content": (
            "The Samaveda is the 'Veda of melodies and chants'. It contains 1,875 verses, "
            "almost all derived from the Rigveda but set to musical notations for singing "
            "during Soma sacrifices. It is considered the origin of Indian classical music "
            "and the SamaGana tradition, influencing the ragas (musical modes) of today."
        ),
        "tags": ["samaveda", "veda", "music", "chants", "soma", "ragas"],
        "sanskrit_ref": "वेदानां सामवेदोऽस्मि — Bhagavad Gita 10.22",
        "lang": "en"
    },
    {
        "id": "v003",
        "category": "Vedas",
        "title": "Yajurveda — The Veda of Rituals",
        "content": (
            "The Yajurveda is a collection of prose mantras used by priests during Vedic "
            "rituals and sacrifices (yajnas). It exists in two main recensions: Shukla "
            "(White) Yajurveda and Krishna (Black) Yajurveda. It contains the famous "
            "Shatarudriya hymn and the Purusha Sukta, describing the cosmic sacrifice."
        ),
        "tags": ["yajurveda", "veda", "rituals", "yajna", "mantra", "sacrifice"],
        "sanskrit_ref": "ॐ नमः शम्भवाय च मयोभवाय च — Yajurveda 16.1",
        "lang": "en"
    },
    {
        "id": "v004",
        "category": "Vedas",
        "title": "Atharvaveda — Veda of Everyday Life",
        "content": (
            "The Atharvaveda contains 730 hymns and about 6,000 mantras focused on "
            "everyday concerns: healing, long life, prosperity, and protection. It is "
            "the source of Ayurveda (traditional medicine), and covers subjects from "
            "cosmology to marriage rituals, making it the most 'earthly' of the four Vedas."
        ),
        "tags": ["atharvaveda", "veda", "ayurveda", "healing", "medicine", "daily life"],
        "sanskrit_ref": "भेषजं वा इदं सर्वम् — Atharvaveda",
        "lang": "en"
    },

    # ── Upanishads ─────────────────────────────────────────────────────────────
    {
        "id": "u001",
        "category": "Upanishads",
        "title": "Brihadaranyaka Upanishad — Aham Brahmasmi",
        "content": (
            "The Brihadaranyaka Upanishad is one of the oldest and largest Upanishads. "
            "It contains the famous Mahavakya 'Aham Brahmasmi' (I am Brahman), expressing "
            "the identity of the individual self (Atman) with ultimate reality (Brahman). "
            "It includes philosophical dialogues between sage Yajnavalkya and his wife "
            "Maitreyi on the nature of the self and immortality."
        ),
        "tags": ["upanishad", "brahman", "atman", "self", "philosophy", "yajnavalkya"],
        "sanskrit_ref": "अहं ब्रह्मास्मि — Brihadaranyaka Upanishad 1.4.10",
        "lang": "en"
    },
    {
        "id": "u002",
        "category": "Upanishads",
        "title": "Chandogya Upanishad — Tat Tvam Asi",
        "content": (
            "The Chandogya Upanishad is one of the principal Upanishads. It contains the "
            "Mahavakya 'Tat Tvam Asi' (That Thou Art), spoken by sage Uddalaka to his son "
            "Shvetaketu, meaning the individual self is identical to ultimate reality. "
            "It also contains the famous 'Neti Neti' (not this, not this) method of "
            "describing Brahman by negation."
        ),
        "tags": ["upanishad", "tat tvam asi", "mahavakya", "brahman", "chandogya"],
        "sanskrit_ref": "तत्त्वमसि — Chandogya Upanishad 6.8.7",
        "lang": "en"
    },
    {
        "id": "u003",
        "category": "Upanishads",
        "title": "Mandukya Upanishad — AUM and States of Consciousness",
        "content": (
            "The Mandukya Upanishad, though the shortest (12 verses), is considered the "
            "most profound. It analyzes the sacred syllable AUM and the four states of "
            "consciousness: Jagrat (waking), Svapna (dreaming), Sushupti (deep sleep), and "
            "Turiya (the fourth — pure consciousness). It is central to Advaita Vedanta."
        ),
        "tags": ["upanishad", "aum", "om", "consciousness", "turiya", "advaita", "mandukya"],
        "sanskrit_ref": "ॐ इत्येतदक्षरमिदं सर्वम् — Mandukya Upanishad 1",
        "lang": "en"
    },
    {
        "id": "u004",
        "category": "Upanishads",
        "title": "Katha Upanishad — Dialogue with Death",
        "content": (
            "The Katha Upanishad tells the story of young Nachiketa who seeks knowledge "
            "from Yama (the god of death). Yama reveals the secret of Atman, karma, and "
            "liberation (moksha). The famous line 'Uttishtha Jagrata' (Arise, Awake) "
            "from this text was often quoted by Swami Vivekananda."
        ),
        "tags": ["upanishad", "katha", "nachiketa", "yama", "death", "moksha", "atman"],
        "sanskrit_ref": "उत्तिष्ठत जाग्रत — Katha Upanishad 1.3.14",
        "lang": "en"
    },

    # ── Bhagavad Gita ──────────────────────────────────────────────────────────
    {
        "id": "g001",
        "category": "Bhagavad Gita",
        "title": "Bhagavad Gita — Overview",
        "content": (
            "The Bhagavad Gita ('Song of God') is a 700-verse Hindu scripture in the "
            "Mahabharata. It is a conversation between Prince Arjuna and Krishna (his "
            "charioteer and avatar of Vishnu) on the battlefield of Kurukshetra. "
            "It covers karma yoga (path of action), jnana yoga (path of knowledge), "
            "and bhakti yoga (path of devotion), forming the cornerstone of Hindu philosophy."
        ),
        "tags": ["gita", "krishna", "arjuna", "yoga", "karma", "dharma", "mahabharata"],
        "sanskrit_ref": "योगः कर्मसु कौशलम् — Bhagavad Gita 2.50",
        "lang": "en"
    },
    {
        "id": "g002",
        "category": "Bhagavad Gita",
        "title": "Karma Yoga — The Path of Selfless Action",
        "content": (
            "Karma Yoga, described in chapters 3–5 of the Bhagavad Gita, teaches that one "
            "should perform duties without attachment to results. 'Do your duty; the reward "
            "is not your concern' (Nishkama Karma). This path purifies the mind and leads "
            "to liberation while living a full worldly life."
        ),
        "tags": ["karma yoga", "gita", "action", "dharma", "nishkama", "duty"],
        "sanskrit_ref": "कर्मण्येवाधिकारस्ते मा फलेषु कदाचन — Bhagavad Gita 2.47",
        "lang": "en"
    },
    {
        "id": "g003",
        "category": "Bhagavad Gita",
        "title": "Jnana Yoga — The Path of Knowledge",
        "content": (
            "Jnana Yoga (chapters 4, 7, 13–18) is the path of wisdom and self-inquiry. "
            "It involves discriminating between the real (Brahman/Atman) and the unreal "
            "(body, mind, world). Through study of scriptures and contemplation, the seeker "
            "realizes the non-dual nature of reality — a state called Jnana (knowledge)."
        ),
        "tags": ["jnana yoga", "gita", "knowledge", "wisdom", "advaita", "self-inquiry"],
        "sanskrit_ref": "ज्ञानं ते उत्तमं गुह्यं — Bhagavad Gita 9.1",
        "lang": "en"
    },
    {
        "id": "g004",
        "category": "Bhagavad Gita",
        "title": "Bhakti Yoga — The Path of Devotion",
        "content": (
            "Bhakti Yoga (chapters 9, 12) is the path of love and devotion to the Divine. "
            "Krishna declares it the easiest and most direct path. Through constant "
            "remembrance, worship, and surrender to God, the devotee transcends the cycle "
            "of birth and death. The Narada Bhakti Sutras further expound this path."
        ),
        "tags": ["bhakti yoga", "gita", "devotion", "love", "worship", "surrender"],
        "sanskrit_ref": "मय्यावेश्य मनो ये मां नित्ययुक्ता उपासते — Bhagavad Gita 12.2",
        "lang": "en"
    },

    # ── Puranas & Epics ────────────────────────────────────────────────────────
    {
        "id": "p001",
        "category": "Puranas",
        "title": "Ramayana — The Epic of Rama",
        "content": (
            "The Ramayana, composed by sage Valmiki, tells the story of Prince Rama of "
            "Ayodhya, his wife Sita, and his devoted brother Lakshmana. Sita is kidnapped "
            "by the demon king Ravana of Lanka, and Rama with the help of Hanuman and the "
            "Vanara army rescues her. It is an epic of dharma (righteousness), duty, and "
            "devotion, comprising 24,000 shlokas in seven kandas."
        ),
        "tags": ["ramayana", "rama", "sita", "hanuman", "dharma", "valmiki", "epic"],
        "sanskrit_ref": "रामो विग्रहवान् धर्मः — Valmiki Ramayana",
        "lang": "en"
    },
    {
        "id": "p002",
        "category": "Puranas",
        "title": "Mahabharata — The Great Epic",
        "content": (
            "The Mahabharata, attributed to sage Vyasa, is the longest epic poem ever "
            "written with over 100,000 shlokas. It narrates the Kurukshetra War between "
            "the Pandavas and Kauravas. Beyond the war, it contains the Bhagavad Gita, "
            "Yaksha Prashna, Vishnu Sahasranama, and deep teachings on dharma, artha, "
            "kama, and moksha (the four purusharthas)."
        ),
        "tags": ["mahabharata", "pandavas", "kauravas", "vyasa", "war", "dharma", "epic"],
        "sanskrit_ref": "यतो धर्मस्ततो जयः — Mahabharata",
        "lang": "en"
    },
    {
        "id": "p003",
        "category": "Puranas",
        "title": "Srimad Bhagavatam — Stories of Lord Vishnu",
        "content": (
            "The Srimad Bhagavata Purana (Bhagavatam) is one of the 18 major Puranas, "
            "compiled by Vyasa. Its 12 books (skandhas) describe the avatars of Vishnu, "
            "particularly the life of Krishna in the 10th book. It is central to Vaishnavism "
            "and the Bhakti movement, emphasizing love and surrender to God."
        ),
        "tags": ["bhagavatam", "vishnu", "krishna", "purana", "avatars", "bhakti"],
        "sanskrit_ref": "धर्मः प्रोज्झितकैतवो ऽत्र — Bhagavata Purana 1.1.2",
        "lang": "en"
    },

    # ── Philosophy ─────────────────────────────────────────────────────────────
    {
        "id": "ph001",
        "category": "Philosophy",
        "title": "Advaita Vedanta — Non-Dualism",
        "content": (
            "Advaita Vedanta, systematized by Adi Shankaracharya (788–820 CE), is the "
            "non-dualist school of Hindu philosophy. It teaches that Brahman (ultimate "
            "reality) is the only truth; the world (jagat) is illusory (maya); and the "
            "individual self (jiva) is ultimately identical to Brahman. The main texts "
            "are the Upanishads, Brahma Sutras, and Bhagavad Gita (Prasthanatrayi)."
        ),
        "tags": ["advaita", "vedanta", "shankaracharya", "brahman", "maya", "non-dualism"],
        "sanskrit_ref": "ब्रह्म सत्यं जगत् मिथ्या जीवो ब्रह्मैव नापरः — Shankaracharya",
        "lang": "en"
    },
    {
        "id": "ph002",
        "category": "Philosophy",
        "title": "Six Darshanas — Schools of Hindu Philosophy",
        "content": (
            "The six classical schools (darshanas) of Hindu philosophy are: "
            "1. Nyaya (logic), 2. Vaisheshika (atomism), 3. Samkhya (dualism of Purusha and Prakriti), "
            "4. Yoga (mind-body discipline), 5. Mimamsa (ritual exegesis), and "
            "6. Vedanta (knowledge of Brahman). Each school has root sutras, commentaries, "
            "and represents a valid path to understanding reality."
        ),
        "tags": ["darshana", "philosophy", "nyaya", "yoga", "samkhya", "vedanta", "mimamsa"],
        "sanskrit_ref": "आन्वीक्षिकी त्रयी वार्ता दण्डनीतिश्च — Arthashastra",
        "lang": "en"
    },

    # ── Sanskrit ───────────────────────────────────────────────────────────────
    {
        "id": "s001",
        "category": "Sanskrit",
        "title": "Panini's Ashtadhyayi — Grammar of Sanskrit",
        "content": (
            "Panini's Ashtadhyayi (4th century BCE) is the foundational grammatical treatise "
            "of Sanskrit, consisting of 3,959 sutras (rules). It is considered the world's "
            "first formal generative grammar and influenced modern linguistics. Sanskrit, "
            "described as 'Deva Vani' (language of the gods), was the lingua franca of "
            "ancient Indian scholarship."
        ),
        "tags": ["sanskrit", "panini", "grammar", "language", "ashtadhyayi", "linguistics"],
        "sanskrit_ref": "संस्कृतं नाम दैवी वाक् — Traditional",
        "lang": "en"
    },
    {
        "id": "s002",
        "category": "Sanskrit",
        "title": "Gayatri Mantra — Universal Prayer",
        "content": (
            "The Gayatri Mantra (Rigveda 3.62.10) is the most sacred mantra in Vedic "
            "tradition, addressed to Savitr (the Sun deity). It is a universal prayer for "
            "illumination of the intellect: 'We meditate on the glory of that being who has "
            "produced this universe; may He enlighten our minds.' Recited at dawn, noon, and "
            "dusk, it is the essence of all Vedic mantras."
        ),
        "tags": ["gayatri", "mantra", "prayer", "sun", "rigveda", "meditation", "sacred"],
        "sanskrit_ref": "ॐ भूर्भुवः स्वः तत्सवितुर्वरेण्यं भर्गो देवस्य धीमहि धियो यो नः प्रचोदयात् — Rigveda 3.62.10",
        "lang": "en"
    },

    # ── Ayurveda ───────────────────────────────────────────────────────────────
    {
        "id": "ay001",
        "category": "Ayurveda",
        "title": "Ayurveda — Science of Life",
        "content": (
            "Ayurveda ('science of life') is the traditional Indian system of medicine, "
            "rooted in the Atharvaveda. The three foundational texts are Charaka Samhita "
            "(internal medicine), Sushruta Samhita (surgery), and Ashtanga Hridayam. "
            "It balances the three doshas — Vata, Pitta, and Kapha — through diet, herbs, "
            "yoga, massage, and lifestyle. The goal is harmony of body, mind, and spirit."
        ),
        "tags": ["ayurveda", "health", "medicine", "doshas", "vata", "pitta", "kapha", "herbs"],
        "sanskrit_ref": "हिताहितं सुखं दुःखमायुस्तस्य हिताहितम् — Charaka Samhita 1.1.41",
        "lang": "en"
    },

    # ── Yoga ───────────────────────────────────────────────────────────────────
    {
        "id": "y001",
        "category": "Yoga",
        "title": "Patanjali's Yoga Sutras — Eight Limbs of Yoga",
        "content": (
            "Patanjali's Yoga Sutras (2nd century BCE) codified the eight-limbed (Ashtanga) "
            "path of yoga: 1. Yama (ethical restraints), 2. Niyama (personal observances), "
            "3. Asana (postures), 4. Pranayama (breath control), 5. Pratyahara (withdrawal), "
            "6. Dharana (concentration), 7. Dhyana (meditation), 8. Samadhi (absorption). "
            "The goal is Chitta Vritti Nirodha — cessation of mental fluctuations."
        ),
        "tags": ["yoga", "patanjali", "ashtanga", "asana", "meditation", "samadhi", "pranayama"],
        "sanskrit_ref": "योगश्चित्तवृत्तिनिरोधः — Yoga Sutras 1.2",
        "lang": "en"
    },
]

# Category list for recommendations / filtering
CATEGORIES = list({e["category"] for e in VEDIC_KNOWLEDGE})


def get_by_id(entry_id: str) -> Optional[Dict[str, Any]]:
    return next((e for e in VEDIC_KNOWLEDGE if e["id"] == entry_id), None)


def search_entries(
    query: str,
    category: Optional[str] = None,
    limit: int = 5,
) -> List[Dict[str, Any]]:
    """Simple keyword search over the knowledge base."""
    from typing import Tuple  # local import keeps file-level imports clean

    q: str = query.lower()
    scored: List[Tuple[int, Dict[str, Any]]] = []

    for entry in VEDIC_KNOWLEDGE:
        cat: str = str(entry["category"])
        if category and cat.lower() != category.lower():  # type: ignore[union-attr]
            continue

        s: int = 0
        title: str = str(entry["title"])
        content: str = str(entry["content"])

        if q in title.lower():
            s = s + 3  # type: ignore[operator]
        if q in content.lower():
            s = s + 2  # type: ignore[operator]

        tags: list = list(entry["tags"])  # type: ignore[var-annotated]
        for tag in tags:
            if q in str(tag).lower():
                s = s + 1  # type: ignore[operator]

        if s > 0:
            scored.append((s, entry))

    scored.sort(key=lambda x: x[0], reverse=True)

    # Collect up to `limit` results without using list-slice
    # (Pyre2 doesn't recognise slice overloads on typed lists)
    results: List[Dict[str, Any]] = []
    count: int = 0
    for pair in scored:
        if count >= limit:
            break
        results.append(pair[1])
        count = count + 1
    return results
