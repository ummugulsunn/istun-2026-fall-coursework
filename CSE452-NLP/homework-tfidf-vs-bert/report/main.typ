// CSE452 Homework report. Compile from the homework folder:
//   typst compile --root . report/main.typ 230611056_Ummugulsun_Turkmen.pdf
#let data = json("../results.json")
#let rows = data.pairs

#set page(paper: "a4", margin: (x: 1.7cm, top: 1.5cm, bottom: 1.5cm),
  footer: context align(center, text(8pt, fill: luma(110))[#counter(page).display()]))
#set text(font: "Arial", size: 9.5pt, lang: "en")
#set par(justify: true, leading: 0.55em, spacing: 0.75em)
#set heading(numbering: "1.")
#show heading.where(level: 1): it => block(above: 0.9em, below: 0.5em,
  text(10.5pt, weight: "bold", fill: rgb("#1f3b63"), it))
#show raw: set text(size: 8.5pt)
#show figure.caption: set text(8.5pt)

#let accent = rgb("#1f3b63")
#let catfill(c) = {
  if c.starts-with("Different") { rgb("#e8f1fb") } else if c.starts-with("Similar") { rgb("#fdf1e3") } else if c.starts-with("Unrelated") { rgb("#f1f1f1") } else { rgb("#e9f6ec") }
}
#let short(c) = {
  if c.starts-with("Different") [Different words, similar meaning] else if c.starts-with("Similar") [Similar words, different meaning] else if c.starts-with("Unrelated") [Unrelated] else [Identical]
}
#let f2(x) = {
  let s = str(calc.round(x, digits: 2))
  if not s.contains(".") { s + ".00" } else if s.split(".").at(1).len() == 1 { s + "0" } else { s }
}

// ---------- Header ----------
#grid(columns: (1fr, auto), align: (left + bottom, right + bottom),
  [#text(15pt, weight: "bold", fill: accent)[Semantic Similarity with TF-IDF and BERT] \
   #text(10pt, fill: luma(80))[CSE452 Natural Language Processing · Homework]],
  text(9.5pt)[*Ümmügülsün Türkmen* \ Student ID: 230611056 \ Fall 2026–2027])
#line(length: 100%, stroke: 0.8pt + accent)

= Objective and Data
The goal is to compare a traditional, word-count based representation (TF-IDF) with a contextual
representation (BERT) on sentence similarity. I wrote 10 original English sentence pairs: three with
*different words but similar meaning*, three with *similar words but different meaning* (a polysemous
word, a negation and an antonym), three with *unrelated meaning* and one *identical* pair (Table 1).

= Method
*TF-IDF.* A single `TfidfVectorizer` (scikit-learn) was fitted on all 20 sentences, giving one shared
vocabulary of #data.vocab_size terms and one IDF table; every sentence was then transformed with this
vectorizer. Default settings were used (lower-casing, word tokens, smoothed IDF, L2 normalisation).
Stop words were deliberately kept, because removing them would also delete "not" and make the
negation pair look identical.

*BERT.* The pre-trained `bert-base-uncased` model (12 layers, 768-dimensional hidden states, Hugging
Face Transformers) was used without any training or fine-tuning. Each sentence is tokenised into
WordPiece tokens, wrapped in `[CLS] … [SEP]` and passed through the model. The sentence embedding is
obtained by *mean pooling*: the 768-dimensional vectors of the last layer are averaged over all real
tokens, using the attention mask so that padding is ignored. Mean pooling was chosen over the `[CLS]`
vector because, without fine-tuning, `[CLS]` is not trained to summarise sentence meaning; its scores
are listed in the last column of Table 1 only for comparison.

*Cosine similarity.* For both methods the two vectors $bold(a), bold(b)$ of each pair were compared with
$ cos(bold(a), bold(b)) = (bold(a) dot bold(b)) / (||bold(a)|| thin ||bold(b)||) $
(`sklearn.metrics.pairwise.cosine_similarity`). Because all TF-IDF weights are non-negative, its score lies in $[0, 1]$.

= Results
#figure(
  kind: table, caption: [Cosine similarity of every sentence pair. BERT = mean pooling (method used);
  CLS = `[CLS]` vector, for comparison only.],
  block(width: 100%, {
    set text(8.3pt)
    set par(justify: false)
    table(
      columns: (auto, 1fr, 1fr, auto, auto, auto),
      align: (left + horizon, left + horizon, left + horizon, center + horizon, center + horizon, center + horizon),
      inset: (x: 4pt, y: 3.6pt),
      stroke: (x, y) => (bottom: if y == 0 { 0.8pt + accent } else { 0.3pt + luma(200) }),
      fill: (x, y) => if y > 0 { catfill(rows.at(y - 1).category) },
      table.header([*Category*], [*Sentence 1*], [*Sentence 2*], [*TF-IDF*], [*BERT*], [*CLS*]),
      ..rows.map(r => (
        text(7.6pt, short(r.category)), r.sentence_1, r.sentence_2,
        f2(r.tfidf), strong(f2(r.bert_mean)), text(fill: luma(100), f2(r.bert_cls)),
      )).flatten()
    )
  })
)
#let avg(cat, key) = {
  let sel = rows.filter(r => r.category.starts-with(cat))
  f2(sel.map(r => r.at(key)).sum() / sel.len())
}
#figure(
  image("fig_similarity.png", width: 100%),
  caption: [Cosine similarity per pair (P1–P10, same order as Table 1). Category means, TF-IDF / BERT:
  different words, similar meaning #avg("Different", "tfidf") / #avg("Different", "bert_mean")\;
  similar words, different meaning #avg("Similar", "tfidf") / #avg("Similar", "bert_mean")\;
  unrelated #avg("Unrelated", "tfidf") / #avg("Unrelated", "bert_mean")\; identical 1.00 / 1.00.],
)

= Discussion
TF-IDF measures only word overlap. It gives 0.00 to unrelated pairs, but also only 0.02–0.06 to paraphrases that share no content words (pairs 1–2). BERT recognises these paraphrases (0.75–0.82) and separates the two senses of "bank" (0.62), so it captures meaning more effectively. Unexpectedly, its scores were high overall: unrelated pairs reach 0.50–0.56, and the `[CLS]` vector is at least 0.76 everywhere. Raw BERT embeddings share a dominant direction (anisotropy), so cosine values are compressed into a high range and must be read relatively. Both methods failed on pairs 5–6, the negation and the antonym ("opens"/"closes"): TF-IDF gives 0.65 and 0.79, BERT 0.94 and 0.97, since one changed word barely moves vectors dominated by shared words. TF-IDF is fast and transparent but ignores synonyms, context and word order. BERT handles synonyms and context, but is costlier and, without fine-tuning (e.g., Sentence-BERT), is weak on negation and antonyms.

#v(0.4em)
#text(8pt, fill: luma(90))[*Reproducibility.* `python 230611056_Ummugulsun_Turkmen.py` prints Table 1 and writes
`results.csv` / `results.json` (Python 3.13, PyTorch 2.15.0, Transformers 5.24.1, scikit-learn 1.9.1). The model
runs in evaluation mode, so the scores are deterministic.]
