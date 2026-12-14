# Word Embeddings
difficulty: 2
hours: 2

## From one-hot to dense vectors
One-hot vectors are sparse, as long as the vocabulary, and orthogonal, so they carry no similarity information. Dense embeddings have a few hundred dimensions and place words with similar meanings close together.

## Cosine similarity
Cosine similarity is the dot product divided by the product of the vector lengths. It measures only the angle: 1 means same direction, 0 unrelated, -1 opposite. If vectors are normalized to length 1, cosine similarity equals the dot product.

## Word2Vec, GloVe and FastText
Skip-Gram predicts the context words from the center word and works well for rare words. CBOW predicts the center word from its context and trains faster. GloVe learns from global co-occurrence counts. FastText represents a word as the sum of its character n-grams, so it can build vectors for out-of-vocabulary words. All three are static: the word bank has one vector in every sentence.
