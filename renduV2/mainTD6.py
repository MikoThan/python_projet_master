from Document import Document
from Corpus import Corpus

if __name__ == "__main__":
    d1 = Document(
        "Climate change report",
        "2026-01-01",
        "Alice",
        "https://example.com/1",
        "<p>Climate change is a major issue. Read <a href='https://x.com'>more</a> about climate!</p>"
    )
    d2 = Document(
        "Ocean warming",
        "2026-01-02",
        "Bob",
        "https://example.com/2",
        "Ocean warming affects climate patterns and precipitation extremes."
    )

    corpus = Corpus("Climat", id2doc={0: d1, 1: d2})

    print("--- Test search('climate') ---")
    for doc in corpus.search("climate"):
        print("-", doc.titre)

    print("\n--- Test concorde('climate', 20) ---")
    print(corpus.concorde("climate", 20).to_string(index=False))

    print("\n--- Test stats(5) ---")
    corpus.stats(5)
