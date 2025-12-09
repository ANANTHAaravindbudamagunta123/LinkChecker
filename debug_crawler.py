import asyncio
import traceback
from crawler import AsyncCrawler

async def debug_crawler():
    print("Debugging AsyncCrawler...")
    url = "https://example.com"
    
    try:
        print(f"Initializing crawler for {url}...")
        crawler = AsyncCrawler(url, max_depth=1, include_external=False)
        
        print("Running crawler...")
        results = await crawler.run()
        
        print(f"Success! Found {len(results)} links.")
        for res in results:
            print(f" - {res['url']} ({res['status']})")
            
    except Exception:
        print("Crawler crashed!")
        traceback.print_exc()

if __name__ == "__main__":
    # Fix for Windows Event Loop if needed
    if asyncio.get_event_loop_policy().__class__.__name__ == 'WindowsProactorEventLoopPolicy':
        print("Using ProactorEventLoop (default on Windows)")
    
    try:
        asyncio.run(debug_crawler())
    except Exception:
        print("Asyncio run failed!")
        traceback.print_exc()
