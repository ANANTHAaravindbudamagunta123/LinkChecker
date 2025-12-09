import asyncio
from crawler import AsyncCrawler

async def test_crawler():
    print("Testing AsyncCrawler...")
    
    # Test with a small site or example.com
    url = "http://example.com"
    print(f"\n[Test] Crawling {url} (Depth 1)")
    
    try:
        crawler = AsyncCrawler(url, max_depth=1, include_external=True)
        results = await crawler.run()
        
        print(f"Total links found: {len(results)}")
        for res in results:
            print(f"- {res['url']} [{res['status']}]")
            if res['redirect_chain']:
                print(f"  Chain: {res['redirect_chain']}")

        if len(results) > 0:
            print("PASS: Crawler returned results.")
        else:
            print("FAIL: Crawler returned no results.")
            
    except Exception as e:
        print(f"FAIL: Crawler raised exception: {e}")

if __name__ == "__main__":
    asyncio.run(test_crawler())
