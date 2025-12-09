import asyncio
import aiohttp
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse, urldefrag

class AsyncCrawler:
    def __init__(self, start_url, max_depth=2, include_external=False, max_concurrency=10):
        self.start_url = start_url
        self.max_depth = max_depth
        self.include_external = include_external
        self.semaphore = asyncio.Semaphore(max_concurrency)
        self.visited = set()
        self.results = []
        self.domain = urlparse(start_url).netloc
        self.scheme = urlparse(start_url).scheme

    def normalize_url(self, url):
        url, _ = urldefrag(url) # Remove fragment
        return url.rstrip('/')

    def is_internal(self, url):
        return urlparse(url).netloc == self.domain

    async def fetch(self, session, url):
        async with self.semaphore:
            try:
                async with session.get(url, timeout=10, ssl=False) as response:
                    # Read content for parsing if internal, otherwise just status
                    content = None
                    if self.is_internal(url) and response.status == 200:
                        try:
                            content = await response.text()
                        except:
                            # Fallback for binary/other content types
                            content = "" 
                    
                    # Capture redirect chain
                    chain = [str(h.url) for h in response.history] + [str(response.url)]
                    
                    return {
                        "url": url,
                        "status": response.status,
                        "reason": response.reason,
                        "content": content,
                        "chain": chain,
                        "error": None
                    }
            except Exception as e:
                return {
                    "url": url,
                    "status": 0,
                    "reason": "Error",
                    "content": None,
                    "chain": [],
                    "error": str(e)
                }

    async def process_url(self, session, url, depth, source_page):
        normalized_url = self.normalize_url(url)
        
        if normalized_url in self.visited:
            return
        self.visited.add(normalized_url)

        # Fetch the page
        data = await self.fetch(session, url)
        
        # Record result
        result_entry = {
            "found_on": source_page,
            "url": url,
            "status": data["status"],
            "reason": data["error"] if data["error"] else data["reason"],
            "redirect_chain": data["chain"]
        }
        self.results.append(result_entry)

        # If we can crawl deeper
        if depth < self.max_depth and data["content"] and self.is_internal(url):
            try:
                soup = BeautifulSoup(data["content"], "html.parser")
                tasks = []
                
                for link in soup.find_all("a", href=True):
                    href = link["href"]
                    try:
                        abs_url = urljoin(url, href)
                        parsed = urlparse(abs_url)
                        
                        # Skip non-http links (mailto, tel, etc)
                        if parsed.scheme not in ["http", "https"]:
                            continue

                        is_int = self.is_internal(abs_url)
                        
                        # Decide whether to crawl
                        if is_int:
                            tasks.append(self.process_url(session, abs_url, depth + 1, url))
                        elif self.include_external:
                            # Check external links but don't recurse deeply
                            ext_normalized = self.normalize_url(abs_url)
                            if ext_normalized not in self.visited:
                                tasks.append(self.process_url(session, abs_url, self.max_depth, url))
                    except Exception as e:
                        print(f"Error processing link {href}: {e}")
                        continue
                
                if tasks:
                    await asyncio.gather(*tasks)
            except Exception as e:
                print(f"Error parsing page {url}: {e}")

    async def run(self):
        async with aiohttp.ClientSession(headers={"User-Agent": "LinkAuditor/1.0"}) as session:
            await self.process_url(session, self.start_url, 0, self.start_url)
        return self.results
