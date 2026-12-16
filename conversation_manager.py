"""Context memory scoped to the current book/session."""
import re
from intent_engine import detect_intent


def normalize_text(text):
    return re.sub(r"\s+", " ", str(text).lower()).strip(" .!?,")


def is_followup(text):
    t = normalize_text(text)
    if t in {"iya", "ya", "oke", "ayo", "lanjut", "boleh"}:
        return True
    if re.fullmatch(r"(?:aku )?(?:masih )?(?:bingung|belum paham|tidak paham|gak paham|nggak ngerti)", t):
        return True
    if re.fullmatch(r"(?:tolong )?(?:kasih|berikan|beri|minta)? ?contoh(?: lain| tambahan| sederhana)?(?: dong| lagi)?", t):
        return True
    if re.fullmatch(r"(?:tolong )?(?:jelaskan|jelasin|jelasinnya)(?: lebih sederhana| lebih mudah| lebih gampang| ulang| lagi| dari dasar| perbedaannya)(?: dong)?", t):
        return True
    return bool(re.match(r"^(?:terus|lalu|nah)\b|^(?:maksudnya|kenapa begitu|apa bedanya|bagaimana contohnya|bedanya sama)\b", t))


def find_anchor(history):
    for item in reversed(history or []):
        if item.get("role") != "user":
            continue
        text = str(item.get("content", "")).strip()
        if is_followup(text):
            continue
        if detect_intent(text) in {"material", "confusion", "example", "simplify"} and len(text.split()) >= 2:
            return text
    return ""


def resolve_context(message, history):
    anchor = find_anchor(history)
    followup = is_followup(message)
    return anchor, followup, (anchor + " " + message if anchor and followup else message)


if __name__ == "__main__":
    h = [{"role":"user", "content":"Apa itu data mentah?"}, {"role":"assistant", "content":"Data belum diolah."}, {"role":"user", "content":"Kasih contoh dong"}, {"role":"user", "content":"Terima kasih"}]
    cases = [("Kasih contoh dong", h, True, "Apa itu data mentah?"), ("Jelaskan lebih sederhana", h, True, "Apa itu data mentah?"), ("Terus bedanya sama data olahan apa?", h, True, "Apa itu data mentah?"), ("Apa itu algoritma?", h, False, "Apa itu data mentah?"), ("Berikan contoh algoritma", h, False, "Apa itu data mentah?"), ("Aku bingung tentang algoritma", h, False, "Apa itu data mentah?"), ("Kasih contoh dong", [], True, "")]
    for text, hist, expected, anchor in cases:
        a, f, q = resolve_context(text, hist)
        assert (a, f) == (anchor, expected), (text, a, f)
        print("PASS:", text, "=>", q)
    print("7/7 TEST CONTEXT PASS")
