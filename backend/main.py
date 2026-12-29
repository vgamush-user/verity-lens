"""Verity Lens API. Run: uvicorn main:app --reload --port 8000"""
import re, time
import urllib.request
import xml.etree.ElementTree as ET
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
from email.utils import parsedate_to_datetime
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

IN, INTL = "India", "International"
E = "English"
# (source, url, region, genre, language). Edit freely; a dead feed is skipped and reported.
FEEDS = [
    ("TechCrunch", "https://techcrunch.com/feed/", INTL, "Tech", E),
    ("The Verge", "https://www.theverge.com/rss/index.xml", INTL, "Tech", E),
    ("Ars Technica", "https://feeds.arstechnica.com/arstechnica/index", INTL, "Tech", E),
    ("Inc42", "https://inc42.com/feed/", IN, "Tech", E),
    ("Gadgets360", "https://www.gadgets360.com/rss/news", IN, "Tech", E),
    ("ET Tech", "https://economictimes.indiatimes.com/tech/rssfeeds/13357270.cms", IN, "Tech", E),
    ("Marketing Dive", "https://www.marketingdive.com/feeds/news/", INTL, "Marketing", E),
    ("Social Media Today", "https://www.socialmediatoday.com/feeds/news/", INTL, "Marketing", E),
    ("Search Engine Land", "https://searchengineland.com/feed", INTL, "Marketing", E),
    ("Social Samosa", "https://www.socialsamosa.com/feed/", IN, "Marketing", E),
    ("Storyboard18", "https://www.storyboard18.com/feed/", IN, "Marketing", E),
    ("BBC World", "https://feeds.bbci.co.uk/news/world/rss.xml", INTL, "Politics", E),
    ("NPR Politics", "https://feeds.npr.org/1014/rss.xml", INTL, "Politics", E),
    ("Al Jazeera", "https://www.aljazeera.com/xml/rss/all.xml", INTL, "Politics", E),
    ("The Hindu", "https://www.thehindu.com/news/national/feeder/default.rss", IN, "Politics", E),
    ("Indian Express", "https://indianexpress.com/section/india/feed/", IN, "Politics", E),
    ("NDTV", "https://feeds.feedburner.com/ndtvnews-india-news", IN, "Politics", E),
    ("Moneycontrol", "https://www.moneycontrol.com/rss/business.xml", IN, "Business", E),
    ("The Hindu BusinessLine", "https://www.thehindu.com/business/feeder/default.rss", IN, "Business", E),
    ("Mint", "https://www.livemint.com/rss/companies", IN, "Business", E),
    ("BBC Business", "https://feeds.bbci.co.uk/news/business/rss.xml", INTL, "Business", E),
    ("CNBC", "https://www.cnbc.com/id/100003114/device/rss/rss.html", INTL, "Business", E),
    ("Moneycontrol Markets", "https://www.moneycontrol.com/rss/marketreports.xml", IN, "Stocks", E),
    ("ET Markets", "https://economictimes.indiatimes.com/markets/rssfeeds/1977021501.cms", IN, "Stocks", E),
    ("Mint Markets", "https://www.livemint.com/rss/markets", IN, "Stocks", E),
    ("CNBC Markets", "https://www.cnbc.com/id/20910258/device/rss/rss.html", INTL, "Stocks", E),
    ("MarketWatch", "https://feeds.content.dowjones.io/public/rss/mw_marketpulse", INTL, "Stocks", E),
    ("Yahoo Finance", "https://finance.yahoo.com/news/rssindex", INTL, "Stocks", E),
    ("arXiv AI", "https://rss.arxiv.org/rss/cs.AI", INTL, "Research", E),
    ("arXiv ML", "https://rss.arxiv.org/rss/cs.LG", INTL, "Research", E),
    ("Nature", "https://www.nature.com/nature.rss", INTL, "Research", E),
    ("ScienceDaily", "https://www.sciencedaily.com/rss/top/science.xml", INTL, "Science", E),
    # Additional international and Indian news desks
    ("BBC Top News", "https://feeds.bbci.co.uk/news/rss.xml", INTL, "General", E),
    ("BBC Technology", "https://feeds.bbci.co.uk/news/technology/rss.xml", INTL, "Tech", E),
    ("BBC Science & Environment", "https://feeds.bbci.co.uk/news/science_and_environment/rss.xml", INTL, "Science", E),
    ("The Guardian World", "https://www.theguardian.com/world/rss", INTL, "Politics", E),
    ("The Guardian Technology", "https://www.theguardian.com/technology/rss", INTL, "Tech", E),
    ("The Guardian Science", "https://www.theguardian.com/science/rss", INTL, "Science", E),
    ("The Guardian Business", "https://www.theguardian.com/business/rss", INTL, "Business", E),
    ("NPR News", "https://feeds.npr.org/1001/rss.xml", INTL, "General", E),
    ("NPR Science", "https://feeds.npr.org/1024/rss.xml", INTL, "Science", E),
    ("Deutsche Welle", "https://rss.dw.com/rdf/rss-en-all", INTL, "General", E),
    ("India Today", "https://www.indiatoday.in/rss/home", IN, "General", E),
    ("Hindustan Times India", "https://www.hindustantimes.com/feeds/rss/india-news/rssfeed.xml", IN, "Politics", E),
    ("Times of India India", "https://timesofindia.indiatimes.com/rssfeeds/-2128936835.cms", IN, "Politics", E),
    ("The Constructor", "https://theconstructor.org/feed/", INTL, "Civil", E),
    # Engineering and academic research streams: each discipline is a separate filter.
    ("ASME Mechanical Design", "https://asmedigitalcollection.asme.org/rss/site_1000029/LatestOpenIssueArticles_1000016.xml", INTL, "Mechanical", E),
    ("ASME Manufacturing Science", "https://asmedigitalcollection.asme.org/rss/site_1000027/LatestOpenIssueArticles_1000015.xml", INTL, "Mechanical", E),
    ("ASME Mechanisms & Robotics", "https://asmedigitalcollection.asme.org/rss/site_1000031/LatestOpenIssueArticles_1000017.xml", INTL, "Mechanical", E),
    ("ASME Fluids Engineering", "https://asmedigitalcollection.asme.org/rss/site_1000021/LatestOpenIssueArticles_1000012.xml", INTL, "Mechanical", E),
    ("arXiv Artificial Intelligence", "https://rss.arxiv.org/rss/cs.AI", INTL, "Computer", E),
    ("arXiv Machine Learning", "https://rss.arxiv.org/rss/cs.LG", INTL, "Computer", E),
    ("arXiv Computer Vision", "https://rss.arxiv.org/rss/cs.CV", INTL, "Computer", E),
    ("arXiv Robotics", "https://rss.arxiv.org/rss/cs.RO", INTL, "Computer", E),
    ("IEEE Spectrum Computing", "https://spectrum.ieee.org/feeds/topic/computing.rss", INTL, "Computer", E),
    ("IEEE Spectrum Semiconductors", "https://spectrum.ieee.org/feeds/topic/semiconductors.rss", INTL, "Electronics", E),
    ("Electronics Weekly", "https://www.electronicsweekly.com/feed/", INTL, "Electronics", E),
    ("EE Times", "https://www.eetimes.com/feed/", INTL, "Electronics", E),
    ("arXiv Signal Processing", "https://rss.arxiv.org/rss/eess.SP", INTL, "Electronics", E),
    ("arXiv Systems & Control", "https://rss.arxiv.org/rss/eess.SY", INTL, "Electronics", E),
    ("New Civil Engineer", "https://www.newcivilengineer.com/feed/", INTL, "Civil", E),
    ("NASA", "https://www.nasa.gov/feed/", INTL, "Science", E),
    ("The Hindu Science", "https://www.thehindu.com/sci-tech/science/feeder/default.rss", IN, "Science", E),
    # Regional languages (India). URLs for these change often: fix here if one is reported unavailable.
    ("BBC Hindi", "https://feeds.bbci.co.uk/hindi/rss.xml", IN, "General", "Hindi"),
    ("Navbharat Times", "https://navbharattimes.indiatimes.com/rssfeedstopstories.cms", IN, "General", "Hindi"),
    ("BBC Tamil", "https://feeds.bbci.co.uk/tamil/rss.xml", IN, "General", "Tamil"),
    ("Oneindia Tamil", "https://tamil.oneindia.com/rss/tamil-news-fb.xml", IN, "General", "Tamil"),
    ("Oneindia Malayalam", "https://malayalam.oneindia.com/rss/malayalam-news-fb.xml", IN, "General", "Malayalam"),
    ("Asianet News", "https://www.asianetnews.com/rss", IN, "General", "Malayalam"),
]

STATES = ["Tamil Nadu", "Kerala", "Karnataka", "Maharashtra", "Delhi", "Gujarat", "Uttar Pradesh", "Bihar",
          "West Bengal", "Telangana", "Andhra Pradesh", "Punjab", "Rajasthan", "Madhya Pradesh", "Odisha",
          "Assam", "Haryana", "Jammu and Kashmir", "Goa", "Manipur"]
ALIAS = {"Chennai": "Tamil Nadu", "Coimbatore": "Tamil Nadu", "Kochi": "Kerala", "Thiruvananthapuram": "Kerala",
         "Mumbai": "Maharashtra", "Bengaluru": "Karnataka", "Bangalore": "Karnataka", "Hyderabad": "Telangana",
         "Kolkata": "West Bengal", "Alphabet": "Google", "Jio": "Reliance", "Reliance Industries": "Reliance",
         "Tata Motors": "Tata", "Tata Steel": "Tata", "Tata Consultancy Services": "TCS", "Gaza": "Israel"}
NAMES = ["Google", "Apple", "Microsoft", "Nvidia", "OpenAI", "Anthropic", "Meta", "Amazon", "Tesla", "Samsung",
         "Intel", "AMD", "TSMC", "Netflix", "Reliance", "Tata", "Infosys", "TCS", "Wipro", "HCLTech", "Adani",
         "HDFC", "ICICI", "SBI", "Zomato", "Swiggy", "Paytm", "Flipkart", "ISRO", "RBI", "SEBI", "Sensex", "Nifty",
         "Bitcoin", "Ethereum", "TikTok", "Starlink", "SpaceX", "NASA", "Uber", "Airtel", "Mahindra", "Maruti",
         "Bajaj", "Oracle", "IBM", "Salesforce", "Adobe", "Xiaomi", "OnePlus", "Vodafone Idea", "Hindi", "Wall Street",
         "India", "China", "Russia", "Ukraine", "Israel", "Pakistan", "Iran", "Japan", "Canada", "UK", "US", "EU"]
NATIVE = {"தமிழ்நாடு": "Tamil Nadu", "தமிழகம்": "Tamil Nadu", "சென்னை": "Tamil Nadu", "கேரள": "Kerala",
          "കേരള": "Kerala", "तमिलनाडु": "Tamil Nadu", "केरल": "Kerala", "दिल्ली": "Delhi",
          "महाराष्ट्र": "Maharashtra", "उत्तर प्रदेश": "Uttar Pradesh", "बिहार": "Bihar",
          "இந்தியா": "India", "ഇന്ത്യ": "India", "भारत": "India"}
NAMES.remove("Hindi")
_all = STATES + list(ALIAS) + NAMES
ENT = re.compile(r"\b(" + "|".join(sorted(map(re.escape, _all), key=len, reverse=True)) + r")\b")


def entity_of(title, fallback):
    m = ENT.search(title)
    if m:
        return ALIAS.get(m.group(1), m.group(1))
    for k, v in NATIVE.items():
        if k in title:
            return v
    return fallback


def local(t):
    return t.rsplit("}", 1)[-1]


def to_ts(s):
    if not s:
        return 0
    try:
        d = parsedate_to_datetime(s)
    except Exception:
        try:
            d = datetime.fromisoformat(s.strip().replace("Z", "+00:00"))
        except Exception:
            return 0
    if d.tzinfo is None:
        d = d.replace(tzinfo=timezone.utc)
    return int(d.timestamp())


def parse_feed(data, feed):
    source, _, region, genre, lang = feed
    # Normalize engineering disciplines under Research and expose a useful subtype.
    subgenre = ""
    if genre in ("Mechanical", "Computer", "Electronics", "Civil"):
        subgenre, genre = genre, "Research"
    elif genre == "Politics":
        subgenre = "Indian" if region == IN else "International"
    elif genre == "Tech":
        subgenre = "Technology"
    elif genre == "Science":
        subgenre = "Science & Environment"
    out = []
    for el in ET.fromstring(data).iter():
        if local(el.tag) not in ("item", "entry"):
            continue
        f = {"title": "", "link": "", "date": "", "summary": ""}
        for c in el:
            t = local(c.tag)
            if t == "title":
                f["title"] = (c.text or "").strip()
            elif t == "link":
                f["link"] = c.get("href") or (c.text or "").strip() or f["link"]
            elif t in ("pubDate", "published", "updated", "date") and not f["date"]:
                f["date"] = c.text or ""
            elif t in ("description", "summary", "content", "encoded") and not f["summary"]:
                f["summary"] = c.text or ""
        if f["title"] and f["link"].startswith(("http://", "https://")):
            summ = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", f["summary"])).strip()[:160]
            out.append({"title": f["title"], "link": f["link"], "source": source, "region": region,
                        "genre": genre, "subgenre": subgenre, "lang": lang, "ts": to_ts(f["date"]), "summary": summ,
                        "entity": entity_of(f["title"], source)})
    return out


def fetch_one(feed):
    try:
        req = urllib.request.Request(feed[1], headers={"User-Agent": "VerityLens/1.0 (RSS news reader)"})
        with urllib.request.urlopen(req, timeout=10) as r:
            return feed[0], parse_feed(r.read(), feed)[:20]
    except Exception:
        return feed[0], None


app = FastAPI(title="Verity Lens API")
app.add_middleware(CORSMiddleware,
    allow_origins=[
        "https://verity-lens.onrender.com",
        "https://verity-lens-1.onrender.com",
    ],
    allow_methods=["GET"],
    allow_headers=["*"]
)
_cache = {"t": 0, "data": None}
TTL = 600


@app.get("/api/news")
def news(refresh: bool = False):
    if refresh or not _cache["data"] or time.time() - _cache["t"] > TTL:
        with ThreadPoolExecutor(max_workers=12) as ex:
            results = list(ex.map(fetch_one, FEEDS))
        seen, items = set(), []
        for _, got in results:
            for i in got or []:
                if i["link"] not in seen:
                    seen.add(i["link"])
                    items.append(i)
        items.sort(key=lambda i: i["ts"], reverse=True)
        _cache.update(t=time.time(), data={"items": items, "fetched_at": int(time.time()), "source_count": len(FEEDS),
                                           "failed": [s for s, g in results if g is None]})
    return _cache["data"]
