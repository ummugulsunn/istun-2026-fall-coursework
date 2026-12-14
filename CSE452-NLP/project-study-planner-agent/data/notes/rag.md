# Retrieval-Augmented Generation
difficulty: 3
hours: 3

## Pipeline
RAG has four steps: indexing, retrieval, augmentation and generation. Documents are split into chunks, embedded and stored. The most similar chunks are added to the prompt and the LLM answers from them. This reduces hallucination and lets knowledge be updated without retraining.

## Chunking
Fixed-size chunking splits by token count, often with overlap. Recursive chunking tries paragraph, line and sentence separators in order. Semantic chunking splits where the topic changes. The parent document strategy searches small chunks but gives the LLM the larger parent chunk.

## Advanced RAG
Corrective RAG (CRAG) evaluates retrieved documents and falls back to web search when they are irrelevant. GraphRAG builds a knowledge graph and is strong at multi-hop questions. HyDE (Hypothetical Document Embeddings) lets the LLM write a hypothetical answer and embeds this answer instead of the question. Lost in the middle means that LLMs use information at the beginning and end of a long prompt better than information in the middle.

## Evaluation
Context relevance measures retrieval quality. Groundedness, also called faithfulness, checks whether the answer is supported by the context. Answer relevance checks whether the answer addresses the question.
