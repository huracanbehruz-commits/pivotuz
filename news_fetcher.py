import requests
from datetime import datetime, timedelta

TOPIC_QUERIES = {
    "investment": {
        "q": "venture capital OR funding round OR IPO OR Series A OR Series B OR M&A OR investment",
        "label": "💰 Investment News"
    },
    "startup": {
        "q": "startup founder OR new startup OR startup launch OR entrepreneur OR YCombinator OR seed funding",
        "label": "🚀 Startup & Founder Info"
    },
    "insights": {
        "q": "business strategy OR leadership insight OR productivity OR professional development OR future of work",
        "label": "🧠 Professional Insights"
    },
    "breakdown": {
        "q": "company analysis OR technology breakdown OR how it works OR deep dive OR explained OR business model",
        "label": "🏢 Company & Tech Breakdown"
    }
}

class NewsFetcher:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://newsapi.org/v2/everything"

    def fetch(self, topic: str, max_articles: int = 10) -> list[dict]:
        config = TOPIC_QUERIES.get(topic)
        if not config:
            return []

        from_date = (datetime.now() - timedelta(days=3)).strftime("%Y-%m-%d")

        params = {
            "q": config["q"],
            "from": from_date,
            "sortBy": "relevancy",
            "language": "en",
            "pageSize": max_articles,
            "apiKey": self.api_key,
        }

        response = requests.get(self.base_url, params=params, timeout=10)
        response.raise_for_status()
        data = response.json()

        articles = []
        for a in data.get("articles", []):
            if a.get("title") and a.get("url") and "[Removed]" not in a.get("title", ""):
                articles.append({
                    "title": a["title"],
                    "description": a.get("description") or "",
                    "url": a["url"],
                    "source": a.get("source", {}).get("name", "Unknown"),
                    "publishedAt": a.get("publishedAt", ""),
                })

        return articles
