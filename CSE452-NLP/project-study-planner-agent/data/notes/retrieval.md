# Vector Databases and Retrieval
difficulty: 2
hours: 2

## Lexical and semantic search
BM25 ranks documents by matching words, using term frequency, term rarity and document length. Semantic search compares embeddings and can match a paraphrase that shares no words with the query. Hybrid search combines both.

## Reciprocal Rank Fusion
Reciprocal Rank Fusion merges ranked lists using ranks instead of raw scores. The score of a document is the sum of 1 / (c + rank) over the lists, usually with c = 60.

## Approximate nearest neighbor search
Exact search compares the query with every stored vector. Approximate nearest neighbor (ANN) search uses an index to visit only promising candidates, trading a little recall for much faster retrieval.

## Bi-encoder and cross-encoder
A bi-encoder encodes query and document separately, so document vectors can be stored in advance and search is fast. A cross-encoder reads query and document together. It is slower but more accurate, so it is used to re-rank the top results.
