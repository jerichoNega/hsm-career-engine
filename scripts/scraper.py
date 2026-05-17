import asyncio
import json
import os
import random
from playwright.async_api import async_playwright
from playwright_stealth import Stealth

# Load Sponsor DB
SPONSOR_DB_PATH = os.path.join(os.path.dirname(__file__), '../data/sponsors.json')

def load_sponsors():
    if not os.path.exists(SPONSOR_DB_PATH): return {}
    with open(SPONSOR_DB_PATH, 'r', encoding='utf-8') as f:
        data = json.load(f)
        return data.get('companies', {})

SPONSORS = load_sponsors()

def clean_legal_name(name):
    if not name: return ""
    n = name.lower().strip()
    n = n.split('|')[0].split('(')[0].strip()
    suffixes = [" b.v.", " b.v", " bv", " n.v.", " n.v", " nv", " holding", " group", " b. v.", " limited", " ltd"]
    for s in suffixes:
        if n.endswith(s):
            n = n.rsplit(s, 1)[0].strip()
    n = n.replace('"', '').replace("'", '').replace(',', '').strip()
    return n

def check_sponsor(company_name):
    if not company_name: return "Unknown"
    name_lower = company_name.lower().strip()
    if name_lower in SPONSORS: return "Priority: Direct Sponsor"
    short_name = clean_legal_name(company_name)
    if short_name in SPONSORS: return "Priority: Direct Sponsor"
    return "Secondary: Backup / Third-Party"

class JobScraper:
    def __init__(self, page):
        self.page = page

    async def handle_consent(self):
        """Attempts to click common 'Accept Cookies' buttons for Dutch sites."""
        try:
            selectors = [
                "button:has-text('Akkoord')", 
                "button:has-text('Accepteren')", 
                "button:has-text('Accept')",
                "button:has-text('Agree')",
                "#cookie-consent-accept",
                ".privacy-gate__accept",
                ".nc-accept-all"
            ]
            for selector in selectors:
                if await self.page.is_visible(selector):
                    await self.page.click(selector)
                    await asyncio.sleep(2)
        except: pass

    async def scrape_linkedin(self, keywords, location="Netherlands"):
        search_url = f"https://www.linkedin.com/jobs/search?keywords={keywords.replace(' ', '%20')}&location={location.replace(' ', '%20')}&f_TPR=r604800"
        print(f"Searching LinkedIn [{keywords}]...")
        try:
            await self.page.goto(search_url)
            await self.page.wait_for_selector(".jobs-search__results-list", timeout=10000)
            for _ in range(2):
                await self.page.mouse.wheel(0, 2000)
                await asyncio.sleep(1.5)
            job_cards = await self.page.query_selector_all(".jobs-search__results-list > li")
            results = []
            for card in job_cards:
                try:
                    title_elem = await card.query_selector(".base-search-card__title")
                    company_elem = await card.query_selector(".base-search-card__subtitle")
                    link_elem = await card.query_selector(".base-card__full-link")
                    title = (await title_elem.inner_text()).strip() if title_elem else "N/A"
                    company = (await company_elem.inner_text()).strip() if company_elem else "N/A"
                    link = await link_elem.get_attribute("href") if link_elem else "N/A"
                    link = link.split('?')[0] if '?' in link else link
                    results.append({"title": title, "company": company, "link": link, "status": check_sponsor(company), "source": "LinkedIn"})
                except: continue
            return results
        except: return []

    async def scrape_relocate_me(self, keywords):
        search_url = f"https://relocate.me/search/netherlands?query={keywords.replace(' ', '%20')}"
        print(f"Searching Relocate.me [{keywords}]...")
        try:
            await self.page.goto(search_url)
            await self.handle_consent()
            await asyncio.sleep(2)
            job_cards = await self.page.query_selector_all(".jobs-list__item")
            results = []
            for card in job_cards:
                try:
                    title_elem = await card.query_selector(".job__title a")
                    company_elem = await card.query_selector(".job__company")
                    title = (await title_elem.inner_text()).strip() if title_elem else "N/A"
                    company = (await company_elem.inner_text()).strip() if company_elem else "N/A"
                    href = await title_elem.get_attribute("href") if title_elem else ""
                    link = f"https://relocate.me{href}" if href.startswith('/') else href
                    results.append({"title": title, "company": company, "link": link, "status": "Priority: Direct Sponsor", "source": "Relocate.me"})
                except: continue
            return results
        except: return []

    async def scrape_tweakers(self, keywords):
        search_url = f"https://tweakers.net/vacatures/zoeken/?keyword={keywords.replace(' ', '%20')}"
        print(f"Searching Tweakers.net [{keywords}]...")
        try:
            await self.page.goto(search_url)
            await asyncio.sleep(3)
            if "privacy-gate" in self.page.url or await self.page.is_visible("button:has-text('Akkoord')"):
                await self.page.click("button:has-text('Akkoord')")
                await asyncio.sleep(3)
            await self.page.wait_for_selector(".resultList", timeout=10000)
            job_cards = await self.page.query_selector_all(".resultList tr.job")
            results = []
            for card in job_cards:
                try:
                    title_elem = await card.query_selector(".title a")
                    company_elem = await card.query_selector(".employer")
                    title = (await title_elem.inner_text()).strip()
                    company = (await company_elem.inner_text()).strip()
                    href = await title_elem.get_attribute("href")
                    results.append({"title": title, "company": company, "link": f"https://tweakers.net{href}" if href.startswith('/') else href, "status": check_sponsor(company), "source": "Tweakers.net"})
                except: continue
            return results
        except: return []

    async def scrape_indeed(self, keywords):
        search_url = f"https://nl.indeed.com/jobs?q={keywords.replace(' ', '+')}&l=Netherlands&fromage=7"
        print(f"Searching Indeed NL [{keywords}]...")
        try:
            await self.page.goto(search_url)
            await asyncio.sleep(3)
            job_cards = await self.page.query_selector_all(".job_seen_beacon")
            results = []
            for card in job_cards:
                try:
                    title_elem = await card.query_selector("h2.jobTitle span[title]")
                    company_elem = await card.query_selector("[data-testid='company-name']")
                    link_elem = await card.query_selector("h2.jobTitle a")
                    title = (await title_elem.inner_text()).strip()
                    company = (await company_elem.inner_text()).strip()
                    href = await link_elem.get_attribute("href")
                    results.append({"title": title, "company": company, "link": f"https://nl.indeed.com{href}" if href.startswith('/') else href, "status": check_sponsor(company), "source": "Indeed NL"})
                except: continue
            return results
        except: return []

    async def scrape_glassdoor(self, keywords):
        search_url = f"https://www.glassdoor.nl/Job/jobs.htm?sc.keyword={keywords.replace(' ', '%20')}&locT=N&locId=178"
        print(f"Searching Glassdoor [{keywords}]...")
        try:
            await self.page.goto(search_url)
            await self.handle_consent()
            await self.page.wait_for_selector("[class*='JobCard_jobCardContainer']", timeout=10000)
            job_cards = await self.page.query_selector_all("[class*='JobCard_jobCardContainer']")
            results = []
            for card in job_cards:
                try:
                    title_elem = await card.query_selector("[class*='JobCard_jobTitle']")
                    company_elem = await card.query_selector("[class*='JobCard_employerName']")
                    link_elem = await card.query_selector("a[class*='JobCard_jobTitle']")
                    title = (await title_elem.inner_text()).strip()
                    company = (await company_elem.inner_text()).strip()
                    href = await link_elem.get_attribute("href")
                    results.append({"title": title, "company": company, "link": f"https://www.glassdoor.nl{href}" if href.startswith('/') else href, "status": check_sponsor(company), "source": "Glassdoor"})
                except: continue
            return results
        except: return []

    async def scrape_monster(self, keywords):
        search_url = f"https://www.monsterboard.nl/vacatures/zoeken/?q={keywords.replace(' ', '+')}&where=Netherlands&rad=20&tm=7"
        print(f"Searching Monsterboard [{keywords}]...")
        try:
            await self.page.goto(search_url)
            await self.handle_consent()
            await asyncio.sleep(3)
            job_cards = await self.page.query_selector_all("article")
            results = []
            for card in job_cards:
                try:
                    title_elem = await card.query_selector("h2")
                    company_elem = await card.query_selector("[class*='company']")
                    link_elem = await card.query_selector("a")
                    title = (await title_elem.inner_text()).strip()
                    company = (await company_elem.inner_text()).strip()
                    href = await link_elem.get_attribute("href")
                    results.append({"title": title, "company": company, "link": f"https://www.monsterboard.nl{href}" if href.startswith('/') else href, "status": check_sponsor(company), "source": "Monsterboard"})
                except: continue
            return results
        except: return []

async def main():
    target_keywords = [
        "n8n", "Make.com", "Automation Specialist", "Marketing Operations",
        "WordPress Designer", "Marketing Technologist", "Growth Hacker",
        "Technical Content Marketer", "HubSpot Specialist", "No-code Developer"
    ]
    all_jobs = []
    seen_links = set()
    async with Stealth().use_async(async_playwright()) as p:
        browser = await p.chromium.launch(headless=True)
        context = await browser.new_context(user_agent="Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/124.0.0.0 Safari/537.36")
        page = await context.new_page()
        scraper = JobScraper(page)
        for kw in target_keywords:
            for source_task in [scraper.scrape_linkedin(kw), scraper.scrape_relocate_me(kw), scraper.scrape_tweakers(kw), scraper.scrape_indeed(kw), scraper.scrape_glassdoor(kw), scraper.scrape_monster(kw)]:
                jobs = await source_task
                for j in jobs:
                    if j['link'] not in seen_links:
                        all_jobs.append(j)
                        seen_links.add(j['link'])
                await asyncio.sleep(random.uniform(2, 5))
            print(f"Progress: {len(all_jobs)} jobs found so far...")
        await browser.close()
    output_path = os.path.join(os.path.dirname(__file__), '../data/scraped_jobs.json')
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(all_jobs, f, indent=2)
    priority = [j for j in all_jobs if j['status'] == "Priority: Direct Sponsor"]
    print(f"Final: {len(all_jobs)} unique jobs, {len(priority)} priority sponsors.")
    counts = {}
    for j in all_jobs: counts[j['source']] = counts.get(j['source'], 0) + 1
    print("Source stats:", counts)

if __name__ == "__main__":
    asyncio.run(main())
