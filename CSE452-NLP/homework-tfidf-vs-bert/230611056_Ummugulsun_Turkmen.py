"""
CSE452 Natural Language Processing - Homework
Semantic Similarity Analysis Using TF-IDF and BERT

Student : Ummugulsun Turkmen (230611056)

What the script does
1. Defines 10 original English sentence pairs in four categories.
2. Fits ONE TF-IDF vectorizer on all 20 sentences and vectorizes every sentence.
3. Encodes every sentence with the pre-trained bert-base-uncased model.
   Sentence embedding = mean pooling of the last hidden layer over all real
   (non-padding) tokens, using the attention mask. The [CLS] vector is also
   computed for comparison.
4. Computes cosine similarity for each pair with both methods.
5. Prints one comparison table and saves it to results.csv and results.json.

Run
    pip install torch transformers scikit-learn numpy
    python 230611056_Ummugulsun_Turkmen.py
The first run downloads bert-base-uncased (~440 MB) from Hugging Face.
Results are deterministic (model in eval mode, no dropout, no sampling).
"""

import csv
import json

import numpy as np
import torch
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from transformers import AutoModel, AutoTokenizer
from transformers import logging as hf_logging

hf_logging.set_verbosity_error()   # hide the harmless 'unused pre-training head' notice

MODEL_NAME = "bert-base-uncased"

# (category, sentence 1, sentence 2)
PAIRS = [
    # Different words, similar meaning
    ("Different words, similar meaning",
     "The meeting was postponed until next week.",
     "They delayed the gathering by seven days."),
    ("Different words, similar meaning",
     "The child is frightened of the dark.",
     "Darkness scares the little kid."),
    ("Different words, similar meaning",
     "She purchased an automobile yesterday.",
     "Yesterday she bought a car."),
    # Similar words, different meaning
    ("Similar words, different meaning",
     "She went to the bank to deposit some money.",
     "She went to the bank to watch the river."),
    ("Similar words, different meaning",
     "The new update fixed the battery problem.",
     "The new update did not fix the battery problem."),
    ("Similar words, different meaning",
     "The museum opens at nine on Sundays.",
     "The museum closes at nine on Sundays."),
    # Completely unrelated meaning
    ("Unrelated meaning",
     "The volcano erupted after centuries of silence.",
     "My laptop battery drains very quickly."),
    ("Unrelated meaning",
     "He plays the violin every evening.",
     "Interest rates rose sharply in March."),
    ("Unrelated meaning",
     "Penguins live in the Southern Hemisphere.",
     "Please submit your report by Friday."),
    # Identical sentences
    ("Identical",
     "Fresh bread smells wonderful in the morning.",
     "Fresh bread smells wonderful in the morning."),
]


def pair_cosines(vectors, n_pairs):
    """Cosine similarity between rows 2i and 2i+1 for every pair i."""
    return [float(cosine_similarity(vectors[2 * i:2 * i + 1],
                                    vectors[2 * i + 1:2 * i + 2])[0, 0])
            for i in range(n_pairs)]


def tfidf_similarities(sentences, n_pairs):
    # A single vectorizer is fitted on the whole collection (all 20 sentences),
    # so every sentence lives in the same vocabulary / IDF space.
    # Defaults: lowercasing, word tokens of 2+ characters, smooth IDF, L2 norm.
    # Stop words are kept on purpose: the English stop word list contains "not",
    # which carries the meaning of the negation pair.
    vectorizer = TfidfVectorizer()
    matrix = vectorizer.fit_transform(sentences)
    return pair_cosines(matrix, n_pairs), len(vectorizer.vocabulary_)


@torch.no_grad()
def bert_embeddings(sentences):
    tokenizer = AutoTokenizer.from_pretrained(MODEL_NAME)
    model = AutoModel.from_pretrained(MODEL_NAME)
    model.eval()                                   # disables dropout

    batch = tokenizer(sentences, padding=True, truncation=True,
                      return_tensors="pt")
    hidden = model(**batch).last_hidden_state      # (n, tokens, 768)

    # Mean pooling: average the token vectors, ignoring padding positions.
    # [CLS] and [SEP] are real tokens of the input, so they are included.
    mask = batch["attention_mask"].unsqueeze(-1).float()
    mean = (hidden * mask).sum(dim=1) / mask.sum(dim=1)

    # [CLS] vector (first token), reported only for comparison.
    cls = hidden[:, 0, :]
    return mean.numpy(), cls.numpy()


def main():
    sentences = [s for _, a, b in PAIRS for s in (a, b)]
    n = len(PAIRS)

    tfidf, vocab_size = tfidf_similarities(sentences, n)
    mean_vecs, cls_vecs = bert_embeddings(sentences)
    bert_mean = pair_cosines(mean_vecs, n)
    bert_cls = pair_cosines(cls_vecs, n)

    rows = []
    for i, (cat, s1, s2) in enumerate(PAIRS):
        rows.append({"pair": i + 1, "category": cat,
                     "sentence_1": s1, "sentence_2": s2,
                     "tfidf": round(tfidf[i], 2),
                     "bert_mean": round(bert_mean[i], 2),
                     "bert_cls": round(bert_cls[i], 2)})

    # Comparison table
    print(f"TF-IDF vocabulary size: {vocab_size} terms (fitted on {len(sentences)} sentences)")
    print(f"BERT model: {MODEL_NAME}, sentence embedding = mean pooling\n")
    header = f"{'#':>2}  {'Category':<34} {'TF-IDF':>6} {'BERT':>6} {'CLS':>6}"
    print(header)
    print("-" * len(header))
    for r in rows:
        print(f"{r['pair']:>2}  {r['category']:<34} {r['tfidf']:>6.2f} "
              f"{r['bert_mean']:>6.2f} {r['bert_cls']:>6.2f}")
        print(f"    S1: {r['sentence_1']}")
        print(f"    S2: {r['sentence_2']}")

    # Category averages
    print("\nCategory averages (TF-IDF / BERT mean):")
    for cat in dict.fromkeys(r["category"] for r in rows):
        sel = [r for r in rows if r["category"] == cat]
        print(f"  {cat:<34} {np.mean([r['tfidf'] for r in sel]):.2f} / "
              f"{np.mean([r['bert_mean'] for r in sel]):.2f}")

    with open("results.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    with open("results.json", "w", encoding="utf-8") as f:
        json.dump({"model": MODEL_NAME, "vocab_size": vocab_size,
                   "pairs": rows}, f, indent=2)


if __name__ == "__main__":
    main()
