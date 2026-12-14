# Prompt Engineering and Decoding
difficulty: 2
hours: 2

## Prompting techniques
Zero-shot prompting gives only instructions. Few-shot prompting adds examples that show the labels and the output format. Chain of Thought asks for intermediate steps. Self-consistency samples several answers and takes the majority. ReAct alternates reasoning, tool actions and observations.

## Temperature
Temperature divides the logits before softmax. T below 1 makes the distribution sharper, T above 1 makes it flatter, and T = 0 usually means greedy decoding. The ranking of the tokens does not change.

## Top-k and top-p
Top-k keeps a fixed number of the most likely tokens. Top-p keeps the smallest set of tokens whose cumulative probability reaches p, so the number of candidates adapts to the model's uncertainty. The remaining probabilities are renormalized.
