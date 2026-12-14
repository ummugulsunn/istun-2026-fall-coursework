# Transformers
difficulty: 3
hours: 3

## Self-attention
Each token produces a query, a key and a value vector. Attention(Q, K, V) = softmax(Q K^T / sqrt(d_k)) V. The scores are divided by sqrt(d_k) because large dot products push softmax into flat regions where gradients vanish.

## Multi-head attention and position
Multi-head attention runs several attention heads in parallel so that each head can learn a different relation. The Transformer reads all tokens at once, so positional encoding adds word order information. Residual connections and layer normalization stabilize training.

## Masked and causal models
BERT is an encoder-only model trained to predict masked words. It looks in both directions and is used for understanding tasks. GPT is a decoder-only causal model that predicts the next word from the left context and is used for generation. The decoder mask writes minus infinity to future positions before softmax, so their probability becomes zero.
