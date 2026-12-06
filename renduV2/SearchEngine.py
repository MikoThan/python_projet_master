import math
import numpy as np
import pandas as pd
from scipy.sparse import csr_matrix


class SearchEngine:
    def __init__(self, corpus):
        self.corpus = corpus
        self.doc_ids = list(corpus.id2doc.keys())
        self.vocab = {}
        self.mat_TF = None
        self.mat_TFxIDF = None
        self.construire_matrices()

    def construire_matrices(self):
        mots_uniques = set()
        docs_mots = []

        for doc_id in self.doc_ids:
            doc = self.corpus.id2doc[doc_id]
            mots = self.corpus.nettoyer_texte(doc.texte).split()
            docs_mots.append(mots)
            for mot in mots:
                mots_uniques.add(mot)

        mots_tries = sorted(mots_uniques)
        for i, mot in enumerate(mots_tries):
            self.vocab[mot] = {
                "id": i,
                "total_occ": 0,
                "nb_docs": 0
            }

        lignes = []
        colonnes = []
        valeurs = []

        for i, mots in enumerate(docs_mots):
            compteur = {}
            for mot in mots:
                if mot in compteur:
                    compteur[mot] += 1
                else:
                    compteur[mot] = 1

            for mot, occ in compteur.items():
                lignes.append(i)
                colonnes.append(self.vocab[mot]["id"])
                valeurs.append(occ)

        n_docs = len(self.doc_ids)
        n_mots = len(self.vocab)
        self.mat_TF = csr_matrix((valeurs, (lignes, colonnes)), shape=(n_docs, n_mots), dtype=float)

        idf_liste = []
        for mot, infos in self.vocab.items():
            col = self.mat_TF.getcol(infos["id"])
            infos["total_occ"] = int(col.sum())
            infos["nb_docs"] = col.nnz

            if infos["nb_docs"] > 0:
                idf = math.log(n_docs / infos["nb_docs"])
            else:
                idf = 0
            idf_liste.append(idf)

        self.mat_TFxIDF = self.mat_TF.multiply(idf_liste).tocsr()

    def search(self, mots_clefs, nb_docs=5):
        colonnes = ["id", "titre", "auteur", "date", "score"]
        if len(self.vocab) == 0 or len(self.doc_ids) == 0:
            return pd.DataFrame(columns=colonnes)

        mots_req = self.corpus.nettoyer_texte(mots_clefs).split()
        vec_req = np.zeros(len(self.vocab))
        for mot in mots_req:
            if mot in self.vocab:
                vec_req[self.vocab[mot]["id"]] += 1

        norme_req = np.linalg.norm(vec_req)
        if norme_req == 0:
            return pd.DataFrame(columns=colonnes)

        resultats = []
        for i, doc_id in enumerate(self.doc_ids):
            vec_doc = self.mat_TFxIDF.getrow(i).toarray()[0]
            norme_doc = np.linalg.norm(vec_doc)

            if norme_doc > 0:
                score = np.dot(vec_doc, vec_req) / (norme_doc * norme_req)
            else:
                score = 0

            if score > 0:
                doc = self.corpus.id2doc[doc_id]
                resultats.append({
                    "id": doc_id,
                    "titre": doc.titre,
                    "auteur": doc.auteur,
                    "date": doc.date,
                    "score": round(float(score), 4)
                })

        if not resultats:
            return pd.DataFrame(columns=colonnes)

        df = pd.DataFrame(resultats)
        df = df.sort_values(by="score", ascending=False).head(nb_docs).reset_index(drop=True)
        return df
