"""Draws the bar chart of the report from results.json."""
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams.update({"font.family": "serif", "font.size": 9, "mathtext.fontset": "cm"})
pairs = json.load(open("results.json"))["pairs"]
x = range(len(pairs))
fig, ax = plt.subplots(figsize=(6.4, 2.3))
ax.bar([i - 0.19 for i in x], [p["tfidf"] for p in pairs], 0.36, color="#b8b8b8", label="TF-IDF")
ax.bar([i + 0.19 for i in x], [p["bert_mean"] for p in pairs], 0.36, color="#2b4c7e", label="BERT")
for edge in (2.5, 5.5, 8.5):
    ax.axvline(edge, color="black", lw=0.5, ls=":")
for pos, name in ((1, "similar meaning"), (4, "similar words"), (7, "unrelated"), (9.08, "identical")):
    ax.text(pos, 1.07, name, ha="center", fontsize=8)
ax.set_xticks(list(x), [str(p["pair"]) for p in pairs])
ax.set(xlabel="Pair", ylabel="Cosine similarity", ylim=(0, 1.18), xlim=(-0.6, 9.6), yticks=[0, 0.25, 0.5, 0.75, 1])
ax.spines[["top", "right"]].set_visible(False)
fig.legend(loc="upper center", ncol=2, frameon=False, fontsize=8.5, bbox_to_anchor=(0.53, 1.06))
fig.savefig("report/fig_similarity.png", dpi=300, bbox_inches="tight")
