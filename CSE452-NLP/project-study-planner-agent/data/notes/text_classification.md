# Text Classification
difficulty: 2
hours: 2

## Bag of Words and TF-IDF
Bag of Words counts how often each vocabulary word occurs in a document and ignores word order. TF-IDF multiplies term frequency by inverse document frequency. A word that is frequent in one document but rare in the collection gets the highest weight, so stop words are suppressed.

## Classical models
Naive Bayes applies Bayes' theorem and assumes that all words are independent given the class. Logistic Regression learns one weight per feature, sums them into a score and maps the score to a probability with the sigmoid function. A Support Vector Machine maximizes the margin between the classes.

## Evaluation metrics
Precision is TP / (TP + FP): how many predicted positives are correct. Recall is TP / (TP + FN): how many actual positives were found. F1 is the harmonic mean of precision and recall. Accuracy is misleading on imbalanced data: if 99 of 100 emails are normal, always predicting normal gives 99% accuracy but finds no spam.
