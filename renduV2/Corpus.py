import json
import Document
import re 
import pandas as pd

class Corpus:
    def __init__(self, nom, authors={}, id2doc={}):
        self.nom = nom
        self.authors = authors
        self.id2doc = id2doc
        self.ndoc = len(self.id2doc)
        self.naut = len(self.authors)

    def tri_dico(self):
        nouv_dict = dict(sorted(self.id2doc.items(), key=lambda item: item[1].date)) #tri selon la clé date des objets documents
        return nouv_dict

    def __repr__(self):
        dico_trie = self.tri_dico()
        lignes = [f"{document.date} - {document.titre}" for document in dico_trie.values()]
        return "\n".join(lignes)

    def save(self): #TODO peut etre à modif avec les classes filles de document
        data = {
            "nom": self.nom,
            "id2doc" : {
                str(identifiant): {
                    "titre": doc.titre,
                    "date": doc.date,
                    "auteur": doc.auteur,
                    "url": doc.url,
                    "texte": doc.texte
                }
                for identifiant, doc in self.id2doc.items()
            },
        }
        with open(f"{self.nom}.json", "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)

    def load(self, fichier): #TODO peut etre à modif avec les classes filles de document
        with open(fichier, "r", encoding="utf-8") as f:
            data = json.load(f)
            self.nom = data["nom"]
            self.id2doc = {
                identifiant: Document.Document(**champs)
                for identifiant, champs in data["id2doc"].items()
            }
            self.authors = {} #pas de dico d'auteurs sauvegardés dans le fichier
            self.ndoc = len(self.id2doc)
            self.naut = len(self.authors)#pas de taille

    def search(self, motif):
        passages = []
        for doc in self.id2doc.values():
            if re.search(rf"\b{motif}\b", doc.texte, re.IGNORECASE):
                passages.append(doc)
        return passages

    def concorde(self, motif, taille_contexte):
        resultats = []
        for doc in self.id2doc.values():
            for match in re.finditer(rf"\b{motif}\b", doc.texte, re.IGNORECASE):
                start = max(0, match.start() - taille_contexte)
                end = min(len(doc.texte), match.end() + taille_contexte)
                resultats.append({
                    "Contexte gauche": doc.texte[start:match.start()],
                    "Motif": match.group(),
                    "Contexte droit": doc.texte[match.end():end]
                })
        return pd.DataFrame(resultats, columns=["Contexte gauche", "Motif", "Contexte droit"])

    def supprimer_balises(self, chaine):
        return re.sub(r"<[^>]*>", " ", chaine)

    def nettoyer_texte(self, chaine):
        chaine = self.supprimer_balises(chaine)
        chaine = re.sub(r"\n", " ", chaine)
        chaine = chaine.lower()
        chaine = re.sub(r"[^\w\s]", " ", chaine)
        chaine = re.sub(r"\d+", " ", chaine)
        chaine = re.sub(r"\s+", " ", chaine).strip()
        return chaine

    def stats(self, n=10):
        tf = {}
        df = {}
        for doc in self.id2doc.values():
            mots = self.nettoyer_texte(doc.texte).split()
            for mot in mots:
                tf[mot] = tf.get(mot, 0) + 1
            for mot in set(mots):
                df[mot] = df.get(mot, 0) + 1

        freq = pd.DataFrame({
            "mot": list(tf.keys()),
            "term_frequency": list(tf.values()),
            "document_frequency": [df[mot] for mot in tf.keys()]
        })
        freq = freq.sort_values(by="term_frequency", ascending=False).reset_index(drop=True)

        print(f"Nombre de mots différents dans le corpus : {len(freq)}")
        print(f"\nLes {n} mots les plus fréquents :")
        print(freq.head(n).to_string(index=False))
        return freq


def singleton(cls):
    instances = [None]

    def wrapper(*args, **kwargs):
        if instances[0] is None:
                instances[0] = cls(*args, **kwargs)
        return instances[0]

    return wrapper

@singleton
class Zoo:
    def __init__(self, nom):
        self.nom = nom
        self.animaux = []

    def add_animal(self, animal):
        self.animaux.append(animal)

    def afficher_animaux(self):
        print(f"Animaux du zoo : {self.animaux}")
        for animal in self.animaux:
            print(f"- {animal}")

        
