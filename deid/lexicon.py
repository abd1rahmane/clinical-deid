"""Small demo lexicons. Swap for a licensed provider/hospital directory in production."""
FIRST_NAMES = [
    "Alice", "Robert", "Maria", "James", "Linda", "Michael", "Patricia", "David",
    "Jennifer", "John", "Sarah", "Daniel", "Karen", "Thomas", "Nancy", "Paul",
    "Lisa", "Mark", "Betty", "Steven", "Helen", "Andrew", "Sandra", "Kenji",
    "Amina", "Fatima", "Omar", "Yusuf", "Elena", "Priya",
]
LAST_NAMES = [
    "Morgan", "Chen", "Alvarez", "Whitfield", "Okonkwo", "Patel", "Nguyen", "Brooks",
    "Haddad", "Kowalski", "Silva", "Bennett", "Carter", "Diaz", "Evans", "Foster",
    "Garcia", "Hayes", "Ibrahim", "Jensen", "Khan", "Lopez", "Miller", "Novak",
]
FULL_NAMES = [f"{f} {l}" for f in FIRST_NAMES for l in LAST_NAMES]

CITIES = [
    "Springfield", "Boston", "Chicago", "Cleveland", "Houston", "Phoenix", "Pittsburgh",
    "Baltimore", "Rochester", "Seattle", "Denver", "Atlanta", "Miami", "Dallas",
    "Nashville", "Portland", "Sacramento", "Detroit", "St. Louis", "Oran", "Algiers",
]
HOSPITALS = [
    "Massachusetts General Hospital", "Cleveland Clinic", "Mayo Clinic",
    "Johns Hopkins Hospital", "St. Mary's Medical Center", "Mercy Medical Center",
    "Stanford Health Center", "Mount Sinai Hospital", "Charite University Hospital",
]
