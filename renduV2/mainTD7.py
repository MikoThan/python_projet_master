from Document import Document
from Corpus import Corpus
from SearchEngine import SearchEngine

d1 = Document("Climate change report", "2026-01-01", "Alice", "https://example.com/1", "<p>Climate change is a major issue. Read <a href='https://x.com'>more</a> about climate!</p>")
d2 = Document("Ocean warming", "2026-01-02", "Bob", "https://example.com/2", "Ocean warming affects climate patterns and precipitation extremes.")
d3 = Document("Nuclear energy", "2026-01-03", "Charlie", "https://example.com/3", "Nuclear plants help reduce carbon emissions and meet climate targets.")

corpus = Corpus("Climat", id2doc={0: d1, 1: d2, 2: d3})
moteur = SearchEngine(corpus)

print("Taille du vocabulaire :", len(moteur.vocab))
print("Dimension de mat_TF :", moteur.mat_TF.shape)

requete = input("\nEntrez vos mots-clefs : ")
resultats = moteur.search(requete, nb_docs=3)

if resultats.empty:
    print("Aucun document trouvé.")
else:
    print("\n--- Résultats ---")
    print(resultats.to_string(index=False))
