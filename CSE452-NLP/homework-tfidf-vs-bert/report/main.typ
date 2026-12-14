// Compile from the homework folder:
//   typst compile --root . report/main.typ 230611056_Ummugulsun_Turkmen.pdf
#let data = json("../results.json")
#let rows = data.pairs
#set document(title: "Semantic Similarity with TF-IDF and BERT", author: "Ümmügülsün Türkmen")
#set page(paper: "a4", margin: (x: 2.1cm, top: 1.8cm, bottom: 1.7cm), numbering: "1")
#set text(font: "New Computer Modern", size: 10.5pt, lang: "en")
#set par(justify: true, leading: 0.58em, spacing: 0.58em, first-line-indent: 1.2em)
#set heading(numbering: "1")
#show heading: it => block(above: 1.2em, below: 0.65em, text(12pt, it))
#show raw: set text(font: "DejaVu Sans Mono", size: 8.6pt)
#show figure: set block(above: 1.1em, below: 1.1em)
#show figure.caption: set text(9.3pt)
#show figure.where(kind: table): set figure.caption(position: top)
#show table: set par(justify: false, first-line-indent: 0pt)
#let f2(x) = { let n = calc.round(x * 100); str(calc.quo(n, 100)) + "." + if calc.rem(n, 100) < 10 { "0" } + str(calc.rem(n, 100)) }

#align(center)[
  #text(16pt, weight: "bold")[Semantic Similarity with TF-IDF and BERT]
  #v(0.2em)
  Ümmügülsün Türkmen, 230611056 \
  CSE452 Natural Language Processing, Homework, December 2026
]
#v(0.3em)

= Objective and data
This homework compares two ways of turning a sentence into a vector: TF-IDF, which is based on word counts, and BERT, which takes the context into account. The comparison uses the ten sentence pairs in @tab. The three pairs with similar words were chosen to be difficult in different ways: a word with two senses ("bank"), a negation ("did not fix") and an antonym ("opens" and "closes").

= Method
*TF-IDF.* One `TfidfVectorizer` from scikit-learn was fitted on all 20 sentences and then used for every vector, so all sentences share the same vocabulary (#data.vocab_size words) and the same IDF values. The default settings were kept. Stop words were not removed, because the English stop word list contains "not", which carries the meaning of pair 5.

*BERT.* The pre-trained model `bert-base-uncased` was used without fine-tuning. It returns one vector with 768 values for every token. The sentence embedding is the average of the token vectors in the last layer (mean pooling). `[CLS]` and `[SEP]` are included, while padding tokens are left out with the attention mask. The vector of the `[CLS]` token was calculated as well, but only for comparison, since it is not trained as a sentence embedding without fine-tuning.

*Cosine similarity.* For both methods, the two vectors of a pair are compared with
$ cos(bold(a), bold(b)) = (bold(a) dot bold(b)) / (||bold(a)|| thin ||bold(b)||). $

= Results
#let names = (Different: "Different words, similar meaning", Similar: "Similar words, different meaning", Unrelated: "Unrelated meaning", Identical: "Identical sentences")
#let mid = table.hline(stroke: 0.4pt)
#figure(text(9pt, table(columns: (auto, 1fr, 1fr, auto, auto, auto), stroke: none, inset: (x: 4pt, y: 2.9pt),
  align: (right, left, left, right, right, right),
  table.hline(stroke: 0.8pt),
  table.header[*Pair*][*Sentence 1*][*Sentence 2*][*TF-IDF*][*BERT*][*CLS*],
  ..for (key, name) in names {
    (mid, table.cell(colspan: 6, align: left, emph(name)))
    for r in rows.filter(r => r.category.starts-with(key)) {
      ([#r.pair], r.sentence_1, r.sentence_2, f2(r.tfidf), f2(r.bert_mean), f2(r.bert_cls))
    }
  },
  table.hline(stroke: 0.8pt))),
  caption: [Cosine similarity of the ten pairs. BERT uses mean pooling; CLS is shown only for comparison.]) <tab>

#let avg(cat, key) = { let sel = rows.filter(r => r.category.starts-with(cat)); f2(sel.map(r => r.at(key)).sum() / sel.len()) }
@fig shows the same scores. On average, the pairs with similar meaning get #avg("Different", "tfidf") from TF-IDF and #avg("Different", "bert_mean") from BERT, the pairs with similar words #avg("Similar", "tfidf") and #avg("Similar", "bert_mean"), and the unrelated pairs #avg("Unrelated", "tfidf") and #avg("Unrelated", "bert_mean").

#figure(image("fig_similarity.png", width: 88%), caption: [TF-IDF and BERT scores for pairs 1 to 10.]) <fig>

= Discussion
TF-IDF only counts shared words, while BERT compares vectors that depend on the context. BERT captured similar meaning better: it gave the paraphrases 0.75 to 0.90, where TF-IDF gave 0.02, 0.06 and 0.35. Pair 4, where the context around "bank" changes, also got the lowest BERT score of its group (0.76).

Two results were unexpected. First, even unrelated sentences got at least 0.50 from BERT. Its raw vectors point in similar directions, so a score only says something next to the other scores. Second, both methods rated "opens" and "closes" (0.80 and 0.97) higher than every paraphrase. Only one word differs in this pair, and the shared words outweigh it.

TF-IDF is fast and easy to explain, but it misses synonyms and word order. BERT handles synonyms and context, but it is slower and, without fine-tuning, unreliable for negation and opposites.

= Running the code
`python 230611056_Ummugulsun_Turkmen.py` prints the table and saves it as `results.csv` and `results.json`. It was run with Python 3.13, PyTorch 2.15.0, Transformers 5.24.1 and scikit-learn 1.9.1. The model is in evaluation mode, so every run gives the same scores.
