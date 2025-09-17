# consultai/retriever.py
from typing import List, Tuple
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
import numpy as np
import re

# Return type: list of tuples (passage_text, passage_score, best_sentence, sentence_score)
RetrievedType = List[Tuple[str, float, str, float]]

_SENTENCE_SPLIT_RE = re.compile(r'(?<=[.!?])\s+')

class SimpleRetriever:
    def __init__(self):
        self.passages: List[str] = []
        self.vectorizer: TfidfVectorizer | None = None
        self.tfidf = None  # sparse matrix or None

    def add_documents(self, docs: List[str]):
        """
        docs: list of passage strings (already chunked)
        """
        if not docs:
            return
        self.passages.extend(docs)
        # Fit vectorizer on passages (re-fit each time; fine for MVP)
        self.vectorizer = TfidfVectorizer(stop_words="english", max_features=7000, ngram_range=(1,2))
        self.tfidf = self.vectorizer.fit_transform(self.passages)

    def _split_sentences(self, text: str) -> List[str]:
        sents = [s.strip() for s in _SENTENCE_SPLIT_RE.split(text) if s.strip()]
        if not sents:
            sents = [line.strip() for line in text.split('\n') if line.strip()]
        return sents if sents else [text.strip()]

    def _expand_generic_query(self, query: str) -> str:
        """Expand generic queries with relevant terms for better matching"""
        query_lower = query.lower()
        
        # Common generic query patterns and their expansions
        expansions = {
            'overview': 'overview summary introduction features capabilities',
            'describe': 'describe explanation details features characteristics',
            'what is': 'what is definition features characteristics properties',
            'pdf': 'content information details features',
            'document': 'content information details features',
            'characters': 'features characteristics properties elements',
            'about': 'about features information details'
        }
        
        expanded_terms = [query]
        for pattern, expansion in expansions.items():
            if pattern in query_lower:
                expanded_terms.append(expansion)
        
        return ' '.join(expanded_terms)

    def retrieve(self, query: str, top_k: int = 3, score_threshold: float = 0.01) -> RetrievedType:
        """
        Return up to top_k tuples (passage_text, passage_score, best_sentence, sentence_score)
        Ensures best_sentence values are unique (deduplicated). Filters passages by passage_score > score_threshold.
        """
        if self.tfidf is None or self.vectorizer is None:
            return []

        # Expand generic queries for better matching
        expanded_query = self._expand_generic_query(query)
        
        # query vector
        qv = self.vectorizer.transform([expanded_query])
        sims = linear_kernel(qv, self.tfidf).flatten()

        # For very generic queries, lower the threshold more
        if any(word in query.lower() for word in ['overview', 'describe', 'pdf', 'document', 'content', 'about']):
            score_threshold = max(0.005, score_threshold / 2)

        # indices with passage score > threshold
        valid_idx = np.where(sims > score_threshold)[0]
        if valid_idx.size == 0:
            return []

        # sort valid indices by descending score
        sorted_idx = valid_idx[np.argsort(sims[valid_idx])[::-1]]

        results: RetrievedType = []
        seen_sentences = set()

        # iterate sorted indices, collect unique best-sentences until we have top_k or run out
        for i in sorted_idx:
            passage = self.passages[i]
            pscore = float(sims[i])

            # find best sentence within passage
            sentences = self._split_sentences(passage)
            if len(sentences) == 0:
                best_sentence, sscore = passage, pscore
            else:
                try:
                    sent_tfidf = self.vectorizer.transform(sentences)
                    sent_sims = linear_kernel(qv, sent_tfidf).flatten()
                    best_idx = int(np.argmax(sent_sims))
                    best_sentence = sentences[best_idx].strip()
                    sscore = float(sent_sims[best_idx])
                except Exception:
                    best_sentence = sentences[0].strip()
                    sscore = 0.0

            # normalize key for dedupe: lower + short slice
            key = best_sentence.strip().lower()[:300]
            if key in seen_sentences:
                # skip duplicates (same best sentence text)
                continue

            # accept this result
            seen_sentences.add(key)
            results.append((passage, pscore, best_sentence, sscore))

            if len(results) >= top_k:
                break

        return results
