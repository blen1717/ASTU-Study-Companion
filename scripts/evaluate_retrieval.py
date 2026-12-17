import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import time
from backend.rag import search_notes_full

# q = question, file = which file the answer should come from,
# keyword = a word/phrase that must appear in the retrieved text.
TESTS = [
    {"q": "What is deep learning?", "file": "ai_ml_notes.txt", "keyword": "neural network"},
    {"q": "What is a deterministic model?", "file": "chap2.pdf", "keyword": "deterministic"},
    {"q": "What is Bayes theorem?", "file": "chap2.pdf", "keyword": "bayes"},
    {"q": "What is conditional probability?", "file": "chap2.pdf", "keyword": "conditional"},
    {"q": "What does it mean for two events to be independent?", "file": "chap2.pdf", "keyword": "independent"},
    {"q": "What is a random variable?", "file": "chap3.pdf", "keyword": "random variable"},
    {"q": "What is the binomial distribution?", "file": "chap3.pdf", "keyword": "binomial"},
    {"q": "What is the Poisson distribution?", "file": "chap3.pdf", "keyword": "poisson"},
    {"q": "What is the normal distribution?", "file": "chap3.pdf", "keyword": "normal"},
    {"q": "What is the cumulative distribution function?", "file": "chap3.pdf", "keyword": "cumulative"},
]

passed = 0
for t in TESTS:
    text, sources = search_notes_full(t["q"], top_k=3)
    right_file = any(s["file"].lower() == t["file"].lower() for s in sources)
    right_idea = t["keyword"].lower() in text.lower()
    ok = right_file and right_idea
    passed += ok
    print(("PASS" if ok else "FAIL"), "-", t["q"])
    if not ok:
        got = [f'{s["file"]} p.{s["page"]}' for s in sources]
        print("     got:", got, "| keyword found:", right_idea)
    time.sleep(2)

print(f"\nRetrieval hit rate: {passed}/{len(TESTS)} = {passed / len(TESTS):.0%}")