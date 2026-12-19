from datetime import datetime, timezone, timedelta
from html import escape
from pathlib import Path
from urllib.request import urlopen
from xml.etree import ElementTree

BLOG = "https://blog.xxchenchen.top/"


def update(feed):
    articles = []
    for item in ElementTree.fromstring(feed).findall("./channel/item"):
        url = item.findtext("link", "").strip()
        title = " ".join(item.findtext("title", "").split())
        if title and url.startswith((BLOG + "p/", BLOG + "wiki/")):
            articles.append(f'<a href="{escape(url)}">{escape(title)}</a>')
    if len(articles) < 4:
        raise ValueError("Incomplete blog feed")
    path = Path("README.md")
    page = path.read_text(encoding="utf-8-sig")
    day = datetime.now(timezone(timedelta(hours=8))).toordinal()
    archive = [a for a in articles[3:] if any(">" + t + "</a>" in a for t in (
        "HTTP请求", "AI安全总览", "Web安全总览", "OWASP Top 10 2025 总览与分析",
        "函数学习", "Golang", "Java", "Nodejs", "Python"
    ))] or articles[3:]
    pick = archive[day % len(archive)]
    for name, content in [
        ("recent", "<br><br>\n".join(articles[:3])),
        ("pick", f"它叼回了《{pick}》。明天再来，换一本。"),
    ]:
        before, middle = page.split(f"<!-- {name} -->")
        _, after = middle.split(f"<!-- /{name} -->")
        page = f"{before}<!-- {name} -->\n{content}\n<!-- /{name} -->{after}"
    path.write_text(page, encoding="utf-8")


if __name__ == "__main__":
    with urlopen(BLOG + "index.xml", timeout=20) as response:
        update(response.read(4000000))
