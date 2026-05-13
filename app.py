import anthropic
import requests
import json
import os
import time
from bs4 import BeautifulSoup
from dotenv import load_dotenv
from pytrends.request import TrendReq

load_dotenv()

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")

client = anthropic.Anthropic(api_key=ANTHROPIC_API_KEY)

SEEN_IDS_FILE = "seen_ids.txt"
DB_FILE = "opportunities_db.json"

HEADERS = {
    "User-Agent": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

GOOGLE_TRENDS_KEYWORDS = [
    "how to find contractor Nigeria",
    "house plans Nigeria",
    "borehole drilling Lagos",
    "solar installation Nigeria",
    "business ideas Nigeria",
    "investment Nigeria",
    "how to start business Lagos",
    "online jobs Nigeria",
    "agriculture business Nigeria",
    "healthcare Nigeria",
    "education Nigeria",
    "fintech Nigeria",
    "real estate Lagos",
    "logistics Nigeria",
    "food delivery Lagos",
]

NEWS_SOURCES = [
    {"name": "Punch Business", "url": "https://punchng.com/topics/business/", "source": "punch"},
    {"name": "Punch Technology", "url": "https://punchng.com/topics/technology/", "source": "punch"},
    {"name": "Punch Health", "url": "https://punchng.com/topics/health/", "source": "punch"},
    {"name": "Vanguard Business", "url": "https://www.vanguardngr.com/category/business/", "source": "vanguard"},
    {"name": "Vanguard Economy", "url": "https://www.vanguardngr.com/category/business/economy/", "source": "vanguard"},
    {"name": "Vanguard Technology", "url": "https://www.vanguardngr.com/category/technology/", "source": "vanguard"},
    {"name": "Linda Ikeji Business", "url": "https://www.lindaikejisblog.com/business", "source": "lindaikeji"},
    {"name": "Linda Ikeji Lifestyle", "url": "https://www.lindaikejisblog.com/lifestyle", "source": "lindaikeji"},
    {"name": "BusinessDay Economy", "url": "https://businessday.ng/category/business-economy/", "source": "businessday"},
    {"name": "BusinessDay Technology", "url": "https://businessday.ng/category/technology/", "source": "businessday"},
    {"name": "BusinessDay Banking", "url": "https://businessday.ng/category/banking/", "source": "businessday"},
    {"name": "BusinessDay Agriculture", "url": "https://businessday.ng/category/agriculture/", "source": "businessday"},
    {"name": "BusinessDay Real Estate", "url": "https://businessday.ng/category/real-estate/", "source": "businessday"},
    {"name": "BusinessDay Companies", "url": "https://businessday.ng/category/companies/", "source": "businessday"},
]

QUORA_QUERIES = [
    "site:quora.com nigeria why is there no",
    "site:quora.com nigeria biggest problem",
    "site:quora.com lagos how do I find",
    "site:quora.com nigeria why don't we have",
    "site:quora.com nigeria how can I",
    "site:quora.com africa why is there no",
    "site:quora.com nigeria business opportunity",
]

JIJI_CATEGORIES = [
    {"name": "Electronics", "url": "https://jiji.ng/electronics"},
    {"name": "Home Appliances", "url": "https://jiji.ng/home-appliances"},
    {"name": "Health & Beauty", "url": "https://jiji.ng/health-beauty"},
    {"name": "Services", "url": "https://jiji.ng/services"},
    {"name": "Agriculture", "url": "https://jiji.ng/agriculture-food"},
    {"name": "Construction", "url": "https://jiji.ng/construction-and-tools"},
    {"name": "Jobs", "url": "https://jiji.ng/jobs"},
]

JUMIA_CATEGORIES = [
    {"name": "Health & Beauty", "url": "https://www.jumia.com.ng/health-beauty/"},
    {"name": "Home & Office", "url": "https://www.jumia.com.ng/home-office/"},
    {"name": "Electronics", "url": "https://www.jumia.com.ng/electronics/"},
    {"name": "Fashion", "url": "https://www.jumia.com.ng/fashion/"},
    {"name": "Food & Grocery", "url": "https://www.jumia.com.ng/grocery/"},
]

SUBREDDITS = [
    "Nigeria",
    "Lagos",
    "africa",
    "afroentrepreneurs",
    "NigerianMUA",
    "naija",
]

SECTIONS = [
    {"name": "Business", "url": "https://www.nairaland.com/business"},
    {"name": "Investment", "url": "https://www.nairaland.com/investment"},
    {"name": "Agriculture", "url": "https://www.nairaland.com/agriculture"},
    {"name": "Properties", "url": "https://www.nairaland.com/properties"},
    {"name": "Career", "url": "https://www.nairaland.com/career"},
    {"name": "Technology", "url": "https://www.nairaland.com/technology"},
    {"name": "Health", "url": "https://www.nairaland.com/health"},
    {"name": "Education", "url": "https://www.nairaland.com/education"},
    {"name": "Food", "url": "https://www.nairaland.com/food"},
    {"name": "Travel", "url": "https://www.nairaland.com/travel"},
    {"name": "Fashion", "url": "https://www.nairaland.com/fashion"},
    {"name": "NYSC", "url": "https://www.nairaland.com/nysc"},
    {"name": "Family", "url": "https://www.nairaland.com/family"},
    {"name": "Phones", "url": "https://www.nairaland.com/phones"},
    {"name": "Autos", "url": "https://www.nairaland.com/autos"},
    {"name": "Jobs", "url": "https://www.nairaland.com/jobs"},
    {"name": "Forum", "url": "https://www.nairaland.com/forum"},
]

def load_seen_ids():
    if not os.path.exists(SEEN_IDS_FILE):
        return set()
    with open(SEEN_IDS_FILE, "r") as f:
        return set(line.strip() for line in f if line.strip())

def save_seen_ids(seen_ids):
    with open(SEEN_IDS_FILE, "w") as f:
        for id in seen_ids:
            f.write(f"{id}\n")

def load_db():
    if not os.path.exists(DB_FILE):
        return []
    with open(DB_FILE, "r") as f:
        return json.load(f)

def save_db(db):
    with open(DB_FILE, "w") as f:
        json.dump(db, f, indent=2)

def fetch_section_posts(section):
    print(f"Fetching posts from Nairaland {section['name']} section...")
    try:
        response = requests.get(section["url"], headers=HEADERS, timeout=10)
        soup = BeautifulSoup(response.text, "html.parser")

        posts = []
        seen_ids = load_seen_ids()

        for row in soup.select("td.w b a"):
            title = row.get_text(strip=True)
            href = row.get("href", "")
            if not href or not title:
                continue

            post_id = href.strip("/").split("/")[0]
            if post_id in seen_ids:
                continue

            posts.append({
                "id": post_id,
                "title": title,
                "section": section["name"],
                "url": f"https://www.nairaland.com{href}"
            })

        new_ids = set(p["id"] for p in posts)
        seen_ids.update(new_ids)
        save_seen_ids(seen_ids)

        print(f"  Found {len(posts)} new posts")
        return posts

    except Exception as e:
        print(f"  Error fetching {section['name']}: {e}")
        return []

def fetch_reddit_posts():
    seen_ids = load_seen_ids()
    all_posts = []

    for subreddit_name in SUBREDDITS:
        print(f"Fetching posts from r/{subreddit_name}...")
        try:
            url = f"https://www.reddit.com/r/{subreddit_name}/hot.json?limit=50"
            response = requests.get(url, headers=HEADERS, timeout=10)
            data = response.json()
            posts = []

            for item in data["data"]["children"]:
                p = item["data"]
                post_id = f"reddit_{p['id']}"
                if post_id in seen_ids:
                    continue

                title = p.get("title", "").strip()
                if not title:
                    continue

                posts.append({
                    "id": post_id,
                    "title": title,
                    "section": f"Reddit r/{subreddit_name}",
                    "url": f"https://reddit.com{p['permalink']}",
                    "source": "reddit"
                })

            new_ids = set(p["id"] for p in posts)
            seen_ids.update(new_ids)
            save_seen_ids(seen_ids)
            print(f"  Found {len(posts)} new posts")
            all_posts.extend(posts)

        except Exception as e:
            print(f"  Error fetching r/{subreddit_name}: {e}")

    return all_posts

def fetch_google_trends():
    seen_ids = load_seen_ids()
    all_posts = []
    pytrends = TrendReq(hl="en-NG", tz=60)

    print("Fetching Google Trends for Nigeria...")
    try:
        for i in range(0, len(GOOGLE_TRENDS_KEYWORDS), 5):
            batch = GOOGLE_TRENDS_KEYWORDS[i:i+5]
            try:
                pytrends.build_payload(batch, geo="NG", timeframe="now 7-d")
                related = pytrends.related_queries()

                for keyword in batch:
                    data = related.get(keyword, {})
                    rising = data.get("rising")
                    if rising is None or rising.empty:
                        continue

                    for _, row in rising.iterrows():
                        query = str(row.get("query", "")).strip()
                        if not query:
                            continue

                        post_id = f"gtrends_{abs(hash(query))}"
                        if post_id in seen_ids:
                            continue

                        title = f"Nigerians are searching for: {query}"
                        all_posts.append({
                            "id": post_id,
                            "title": title,
                            "section": f"Google Trends Nigeria ({keyword})",
                            "url": f"https://trends.google.com/trends/explore?q={requests.utils.quote(query)}&geo=NG",
                            "source": "gtrends"
                        })
                        seen_ids.add(post_id)

                time.sleep(2)

            except Exception as e:
                print(f"  Error fetching trends for {batch}: {e}")
                time.sleep(5)

        save_seen_ids(seen_ids)
        print(f"  Found {len(all_posts)} new trending searches")

    except Exception as e:
        print(f"  Error connecting to Google Trends: {e}")

    return all_posts

def fetch_news_posts():
    seen_ids = load_seen_ids()
    all_posts = []

    for source in NEWS_SOURCES:
        print(f"Fetching articles from {source['name']}...")
        try:
            response = requests.get(source["url"], headers=HEADERS, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            posts = []

            if source["source"] == "punch":
                items = soup.select("h2.post-title a, h3.post-title a, article h2 a, article h3 a")
            elif source["source"] == "vanguard":
                items = soup.select("h2.entry-title a, h3.entry-title a, article h2 a")
            elif source["source"] == "lindaikeji":
                items = soup.select("h2.post-title a, .post-title a, h3 a")
            elif source["source"] == "businessday":
                items = soup.select("h2.post-title a, h3.post-title a")
            else:
                items = []

            for item in items:
                title = item.get_text(strip=True)
                href = item.get("href", "")
                if not title or not href:
                    continue

                post_id = f"{source['source']}_{abs(hash(href))}"
                if post_id in seen_ids:
                    continue

                posts.append({
                    "id": post_id,
                    "title": title,
                    "section": source["name"],
                    "url": href,
                    "source": source["source"]
                })

            new_ids = set(p["id"] for p in posts)
            seen_ids.update(new_ids)
            save_seen_ids(seen_ids)
            print(f"  Found {len(posts)} new articles")
            all_posts.extend(posts)

        except Exception as e:
            print(f"  Error fetching {source['name']}: {e}")

    return all_posts

def fetch_quora_posts():
    seen_ids = load_seen_ids()
    all_posts = []

    for query in QUORA_QUERIES:
        print(f"Searching Quora via DuckDuckGo: {query}...")
        try:
            url = f"https://html.duckduckgo.com/html/?q={requests.utils.quote(query)}"
            response = requests.get(url, headers=HEADERS, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            posts = []

            for result in soup.select("a.result__a"):
                title = result.get_text(strip=True)
                href = result.get("href", "")
                if not title or "quora.com" not in href:
                    continue

                post_id = f"quora_{abs(hash(href))}"
                if post_id in seen_ids:
                    continue

                posts.append({
                    "id": post_id,
                    "title": title,
                    "section": "Quora Nigeria",
                    "url": href,
                    "source": "quora"
                })

            new_ids = set(p["id"] for p in posts)
            seen_ids.update(new_ids)
            save_seen_ids(seen_ids)
            print(f"  Found {len(posts)} new questions")
            all_posts.extend(posts)

        except Exception as e:
            print(f"  Error searching Quora: {e}")

    return all_posts

def fetch_jiji_posts():
    seen_ids = load_seen_ids()
    all_posts = []

    for category in JIJI_CATEGORIES:
        print(f"Fetching listings from Jiji {category['name']}...")
        try:
            response = requests.get(category["url"], headers=HEADERS, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            posts = []

            for item in soup.select("a.b-list-advert-base"):
                title_el = item.select_one("div.b-advert-title-inner")
                if not title_el:
                    continue
                title = title_el.get_text(strip=True)
                href = item.get("href", "")
                if not title or not href:
                    continue

                post_id = f"jiji_{href.strip('/').split('/')[-1]}"
                if post_id in seen_ids:
                    continue

                posts.append({
                    "id": post_id,
                    "title": title,
                    "section": f"Jiji {category['name']}",
                    "url": f"https://jiji.ng{href}" if href.startswith("/") else href,
                    "source": "jiji"
                })

            new_ids = set(p["id"] for p in posts)
            seen_ids.update(new_ids)
            save_seen_ids(seen_ids)
            print(f"  Found {len(posts)} new listings")
            all_posts.extend(posts)

        except Exception as e:
            print(f"  Error fetching Jiji {category['name']}: {e}")

    return all_posts

def fetch_jumia_posts():
    seen_ids = load_seen_ids()
    all_posts = []

    for category in JUMIA_CATEGORIES:
        print(f"Fetching listings from Jumia {category['name']}...")
        try:
            response = requests.get(category["url"], headers=HEADERS, timeout=10)
            soup = BeautifulSoup(response.text, "html.parser")
            posts = []

            for item in soup.select("article.prd"):
                title_el = item.select_one("h3.name")
                if not title_el:
                    continue
                title = title_el.get_text(strip=True)
                link_el = item.select_one("a.core")
                href = link_el.get("href", "") if link_el else ""
                if not title or not href:
                    continue

                post_id = f"jumia_{href.strip('/').split('/')[-1]}"
                if post_id in seen_ids:
                    continue

                posts.append({
                    "id": post_id,
                    "title": title,
                    "section": f"Jumia {category['name']}",
                    "url": f"https://www.jumia.com.ng{href}" if href.startswith("/") else href,
                    "source": "jumia"
                })

            new_ids = set(p["id"] for p in posts)
            seen_ids.update(new_ids)
            save_seen_ids(seen_ids)
            print(f"  Found {len(posts)} new listings")
            all_posts.extend(posts)

        except Exception as e:
            print(f"  Error fetching Jumia {category['name']}: {e}")

    return all_posts

def analyze_post(post):
    source = post.get("source", "nairaland")
    if source == "gtrends":
        platform = "Google Trends Nigeria (real search demand data)"
    elif source == "reddit":
        platform = "Reddit"
    elif source == "businessday":
        platform = "BusinessDay Nigeria (Nigeria's leading business newspaper)"
    elif source == "punch":
        platform = "Punch Nigeria (Nigeria's largest newspaper)"
    elif source == "vanguard":
        platform = "Vanguard Nigeria (Nigerian newspaper)"
    elif source == "lindaikeji":
        platform = "Linda Ikeji Blog (Nigeria's most popular blog)"
    elif source == "quora":
        platform = "Quora (questions about Nigeria and Africa)"
    elif source == "jiji":
        platform = "Jiji.ng (Nigeria's largest classifieds marketplace)"
    elif source == "jumia":
        platform = "Jumia (Nigeria's largest ecommerce platform)"
    else:
        platform = "Nairaland (a Nigerian online forum)"
    prompt = f"""Analyze this listing or post title from {platform} and determine if it represents a business opportunity, investment opportunity, market gap, emerging trend, or pain point relevant to Nigeria or Africa.

Section: {post['section']}
Title: {post['title']}

If it represents an opportunity, respond with JSON in this exact format:
{{
    "is_opportunity": true,
    "type": "one of: Pain Point, Investment Opportunity, Market Gap, Emerging Trend",
    "summary": "brief description of the opportunity or problem",
    "category": "one of: Finance, Agriculture, Real Estate, Technology, Retail, Healthcare, Education, Transportation, Energy, Other",
    "potential": "one of: Low, Medium, High",
    "business_idea": "a specific app or business idea that addresses this opportunity in the Nigerian market"
}}

If it does NOT represent an opportunity, respond with:
{{
    "is_opportunity": false
}}

Respond with JSON only, no other text."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=500,
        messages=[{"role": "user", "content": prompt}]
    )

    try:
        return json.loads(message.content[0].text)
    except:
        return {"is_opportunity": False}

def find_recurring_themes(all_opportunities):
    if len(all_opportunities) < 2:
        return {}

    opp_list = "\n".join([f"- [{o['type']}] {o['summary']}" for o in all_opportunities])

    prompt = f"""Here is a list of business and investment opportunities identified from Nairaland:

{opp_list}

Group similar ones into recurring themes. Only include themes that appear MORE THAN ONCE.

Respond with JSON in this exact format:
{{
    "themes": [
        {{
            "theme": "short name for the recurring theme",
            "count": number of times it appears,
            "type": "one of: Pain Point, Investment Opportunity, Market Gap, Emerging Trend",
            "description": "brief description of why this is a significant opportunity in Nigeria"
        }}
    ]
}}

Respond with JSON only, no other text."""

    message = client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=1000,
        messages=[{"role": "user", "content": prompt}]
    )

    try:
        return json.loads(message.content[0].text)
    except:
        return {}

def deduplicate_db(db):
    seen_urls = {}
    for entry in db:
        url = entry.get("url", "")
        if url not in seen_urls:
            seen_urls[url] = entry
    deduped = list(seen_urls.values())
    return deduped

def generate_report():
    db = load_db()

    if not db:
        print("No opportunities in database yet.")
        return

    print("Identifying recurring themes...")
    themes_data = find_recurring_themes(db)
    themes = themes_data.get("themes", [])
    themes.sort(key=lambda x: x["count"], reverse=True)

    pain_points = [o for o in db if o["type"] == "Pain Point"]
    investment_opps = [o for o in db if o["type"] == "Investment Opportunity"]
    market_gaps = [o for o in db if o["type"] == "Market Gap"]
    trends = [o for o in db if o["type"] == "Emerging Trend"]

    with open("opportunities.txt", "w") as f:
        f.write("NIGERIA BUSINESS & INVESTMENT OPPORTUNITY REPORT\n")
        f.write("=" * 60 + "\n\n")
        f.write(f"Total opportunities found: {len(db)}\n")
        f.write(f"  Pain Points: {len(pain_points)}\n")
        f.write(f"  Investment Opportunities: {len(investment_opps)}\n")
        f.write(f"  Market Gaps: {len(market_gaps)}\n")
        f.write(f"  Emerging Trends: {len(trends)}\n\n")

        if themes:
            f.write("*** RECURRING THEMES (highest priority) ***\n")
            f.write("-" * 60 + "\n")
            for t in themes:
                f.write(f"[{t['count']}x] [{t['type']}] {t['theme']}\n")
                f.write(f"     {t['description']}\n\n")
            f.write("\n")

        for label, items in [
            ("PAIN POINTS", pain_points),
            ("INVESTMENT OPPORTUNITIES", investment_opps),
            ("MARKET GAPS", market_gaps),
            ("EMERGING TRENDS", trends),
        ]:
            if items:
                f.write(f"{label}\n")
                f.write("-" * 60 + "\n\n")
                for i, opp in enumerate(items, 1):
                    f.write(f"{i}. {opp['title']}\n")
                    f.write(f"   Summary: {opp['summary']}\n")
                    f.write(f"   Category: {opp['category']} | Potential: {opp['potential']}\n")
                    f.write(f"   Business Idea: {opp['business_idea']}\n")
                    f.write(f"   Source: {opp['url']}\n\n")
                f.write("\n")

    print("Results saved to opportunities.txt in your pain-point-research folder.")

def main():
    all_posts = []

    for section in SECTIONS:
        posts = fetch_section_posts(section)
        all_posts.extend(posts)

    reddit_posts = fetch_reddit_posts()
    all_posts.extend(reddit_posts)

    trends_posts = fetch_google_trends()
    all_posts.extend(trends_posts)

    news_posts = fetch_news_posts()
    all_posts.extend(news_posts)

    quora_posts = fetch_quora_posts()
    all_posts.extend(quora_posts)

    jiji_posts = fetch_jiji_posts()
    all_posts.extend(jiji_posts)

    jumia_posts = fetch_jumia_posts()
    all_posts.extend(jumia_posts)

    if not all_posts:
        print("Nothing new to analyze. Check back later!")
    else:
        print(f"\nAnalyzing {len(all_posts)} posts with Claude...")
        new_opportunities = []
        for i, post in enumerate(all_posts):
            print(f"Analyzing post {i+1}/{len(all_posts)}: {post['title'][:50]}...")
            result = analyze_post(post)
            if result.get("is_opportunity"):
                result["title"] = post["title"]
                result["section"] = post["section"]
                result["url"] = post["url"]
                new_opportunities.append(result)

        db = load_db()
        existing_urls = set(o.get("url", "") for o in db)
        unique_new = [o for o in new_opportunities if o.get("url", "") not in existing_urls]
        db.extend(unique_new)
        db = deduplicate_db(db)
        save_db(db)
        print(f"\nFound {len(unique_new)} new unique opportunities. Total in database: {len(db)}")

    generate_report()

if __name__ == "__main__":
    import sys
    if "--report-only" in sys.argv:
        generate_report()
    else:
        main()
