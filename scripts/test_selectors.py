import asyncio
from playwright.async_api import async_playwright

async def test_source(name, url, list_selector, item_selector):
    async with async_playwright() as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        print(f"Testing {name}: {url}")
        try:
            await page.goto(url)
            await page.wait_for_selector(list_selector, timeout=10000)
            items = await page.query_selector_all(item_selector)
            print(f"[{name}] Found {len(items)} items")
            if len(items) > 0:
                text = await items[0].inner_text()
                print(f"[{name}] Sample: {text.splitlines()[0]}")
        except Exception as e:
            print(f"[{name}] Failed: {e}")
        await browser.close()

async def main():
    # Tweakers
    await test_source("Tweakers", "https://tweakers.net/vacatures/zoeken/?keyword=software", ".resultList", ".resultList tr.job")
    # Relocate.me
    await test_source("Relocate.me", "https://relocate.me/search/netherlands?query=react", ".jobs-list", ".jobs-list__item")
    # Monsterboard
    await test_source("Monsterboard", "https://www.monsterboard.nl/vacatures/zoeken/?q=software&where=Netherlands&rad=20&tm=7", "[data-testid='job-card-container']", "article")
    # Nationale Vacaturebank
    await test_source("NatVac", "https://www.nationalevacaturebank.nl/vacature/zoeken/software/nederland?publicationDate=7-dagen", ".search-results", ".search-result")

if __name__ == "__main__":
    asyncio.run(main())
