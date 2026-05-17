import asyncio
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

async def dump_html(url, name):
    async with Stealth().use_async(async_playwright()) as p:
        browser = await p.chromium.launch(headless=True)
        page = await browser.new_page()
        print(f"Dumping {name}...")
        try:
            await page.goto(url)
            await asyncio.sleep(5)
            content = await page.content()
            with open(f"hsm-job-hunter/data/{name}_dump.html", "w") as f:
                f.write(content)
            print(f"[{name}] Dumped to hsm-job-hunter/data/{name}_dump.html")
        except Exception as e:
            print(f"[{name}] Failed: {e}")
        await browser.close()

async def main():
    await dump_html("https://tweakers.net/vacatures/zoeken/?keyword=software", "tweakers")
    await dump_html("https://relocate.me/search/netherlands?query=react", "relocate")
    await dump_html("https://www.monsterboard.nl/vacatures/zoeken/?q=software&where=Netherlands&rad=20&tm=7", "monster")

if __name__ == "__main__":
    asyncio.run(main())
