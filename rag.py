import re
import math
import sys
from pathlib import Path
from collections import Counter


# AI-assisted (ChatGPT); Checked by.
STOPWORDS = {
    "a", "an", "the", "is", "are", "was",
    "to", "of", "and", "or", "in", "on",
    "for", "my", "i", "me", "you", "your",
    "we", "our", "it", "this", "that",
    "do", "does", "what", "how", "can",
    "with", "be", "if", "at", "by", "from"
}


def tokenize(text):
    words = re.findall(r"[a-z0-9]+", text.lower())
    return [word for word in words if word not in STOPWORDS]

# AI-assisted (ChatGPT); Checked by me.
def load_chunks(docs_dir="docs"):
    chunks = []

    for path in sorted(Path(docs_dir).glob("*.md")):
        text = path.read_text(encoding="utf-8")
        blocks = re.split(r"\n\s*\n", text)

        chunk_number = 0

        for block in blocks:
            block = block.strip()

            if not block or block.startswith("#"):
                continue

            chunk_number += 1

            chunks.append({
                "id": f"{path.name}#{chunk_number}",
                "source": path.name,
                "text": block
            })

    return chunks

# AI-assisted (ChatGPT); Checked by me.
class PolicySearch:

    def __init__(self, docs_dir="docs"):
        self.chunks = load_chunks(docs_dir)

        self.tokens = [
            tokenize(chunk["text"])
            for chunk in self.chunks
        ]

        self.N = len(self.chunks)

        self.avgdl = (
            sum(len(words) for words in self.tokens) / self.N
            if self.N else 0
        )

        self.df = Counter()

        for words in self.tokens:
            self.df.update(set(words))

    def search(self, query, k=3):
        query_words = set(tokenize(query))
        results = []

        k1 = 1.5
        b = 0.75

        if not self.N or not self.avgdl or k <= 0:
            return []

        for chunk, words in zip(self.chunks, self.tokens):
            frequencies = Counter(words)
            dl = len(words)
            score = 0.0

            for word in query_words:
                tf = frequencies[word]

                if tf == 0:
                    continue

                df = self.df[word]

                idf = math.log(
                    1 + (self.N - df + 0.5) / (df + 0.5)
                )

                score += (
                    idf * tf * (k1 + 1)
                    / (
                        tf + k1 * (
                            1 - b + b * dl / self.avgdl
                        )
                    )
                )

            if score > 0:
                results.append({
                    **chunk,
                    "score": score
                })

        results.sort(
            key=lambda item: (-item["score"], item["id"])
        )

        return [
            {**item, "score": round(item["score"], 3)}
            for item in results[:k]
        ]
    # AI-assisted (ChatGPT); Checked by me.
def main(argv=None):
    if argv is None:
        argv = sys.argv[1:]

    if not argv:
        print('Usage: python rag.py "<question>"',
              file=sys.stderr)
        return 1

    query = " ".join(argv)
    searcher = PolicySearch()

    for result in searcher.search(query):
        print(
            f"{result['score']:.3f} "
            f"{result['id']} "
            f"{result['text'][:70]}"
        )

    return 0


if __name__ == "__main__":
    sys.exit(main())