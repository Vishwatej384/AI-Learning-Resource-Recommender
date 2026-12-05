from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def rank_resources(topic, resources):
    """Return matching (resource, score) pairs, sorted by decreasing relevance."""
    if not topic.strip() or not resources:
        return []

    documents = [topic] + [
        " ".join((resource["title"], resource.get("topics", "")))
        for resource in resources
    ]
    vectorizer = TfidfVectorizer(token_pattern=r"(?u)\b\w+\b")
    if not any(vectorizer.build_analyzer()(document) for document in documents):
        return []
    matrix = vectorizer.fit_transform(documents)
    scores = cosine_similarity(matrix[0:1], matrix[1:])[0]
    return sorted(
        ((resource, float(score)) for resource, score in zip(resources, scores) if score > 0),
        key=lambda match: match[1],
        reverse=True,
    )


def rank_videos(topic, videos):
    resources = [{"title": title, "url": url} for title, url in videos]
    return [(item["title"], item["url"]) for item, _ in rank_resources(topic, resources)]
