"""IAST names for pañcāṅga elements."""

TITHI = ["Pratipadā", "Dvitīyā", "Tṛtīyā", "Caturthī", "Pañcamī", "Ṣaṣṭhī", "Saptamī",
         "Aṣṭamī", "Navamī", "Daśamī", "Ekādaśī", "Dvādaśī", "Trayodaśī", "Caturdaśī"]


def tithi_name(n: int) -> str:
    """n = 1..30; 15 = Pūrṇimā, 30 = Amāvāsyā."""
    if n == 15:
        return "Pūrṇimā"
    if n == 30:
        return "Amāvāsyā"
    return TITHI[(n - 1) % 15]


def paksha(n: int) -> str:
    return "Śukla" if n <= 15 else "Kṛṣṇa"


NAKSHATRA = ["Aśvinī", "Bharaṇī", "Kṛttikā", "Rohiṇī", "Mṛgaśirā", "Ārdrā", "Punarvasu",
             "Puṣya", "Āśleṣā", "Maghā", "Pūrva Phalgunī", "Uttara Phalgunī", "Hasta",
             "Citrā", "Svātī", "Viśākhā", "Anurādhā", "Jyeṣṭhā", "Mūla", "Pūrva Āṣāḍhā",
             "Uttara Āṣāḍhā", "Śravaṇa", "Dhaniṣṭhā", "Śatabhiṣā", "Pūrva Bhādrapadā",
             "Uttara Bhādrapadā", "Revatī"]

YOGA = ["Viṣkambha", "Prīti", "Āyuṣmān", "Saubhāgya", "Śobhana", "Atigaṇḍa", "Sukarman",
        "Dhṛti", "Śūla", "Gaṇḍa", "Vṛddhi", "Dhruva", "Vyāghāta", "Harṣaṇa", "Vajra",
        "Siddhi", "Vyatīpāta", "Varīyas", "Parigha", "Śiva", "Siddha", "Sādhya", "Śubha",
        "Śukla", "Brahman", "Indra", "Vaidhṛti"]

RASHI = ["Meṣa", "Vṛṣabha", "Mithuna", "Karkaṭa", "Siṃha", "Kanyā", "Tulā", "Vṛścika",
         "Dhanus", "Makara", "Kumbha", "Mīna"]

CITIES = {
    "ujjain": ("Ujjain", 23.1765, 75.7683),   # = classical meridian (params meridian_lon_deg)
    "varanasi": ("Varanasi", 25.3176, 82.9739),
    "delhi": ("Delhi", 28.6139, 77.2090),
    "jaipur": ("Jaipur", 26.9124, 75.7873),
    "mumbai": ("Mumbai", 19.0760, 72.8777),
    "kolkata": ("Kolkata", 22.5726, 88.3639),
    "chennai": ("Chennai", 13.0827, 80.2707),
    "bengaluru": ("Bengaluru", 12.9716, 77.5946),
    "pataliputra": ("Pāṭaliputra (Patna)", 25.5941, 85.1376),
    "thiruvananthapuram": ("Thiruvananthapuram", 8.5241, 76.9366),
}
