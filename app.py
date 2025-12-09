from flask import Flask, render_template, request, jsonify
import asyncio
from crawler import AsyncCrawler

app = Flask(__name__)

@app.route('/')
def index():
    return render_template("index.html")

@app.route('/check_links', methods=['POST'])
def check_links():
    try:
        data = request.get_json(force=True)
    except:
        return jsonify({"error": "Invalid JSON"})

    url = data.get("url")
    max_depth = int(data.get("max_depth", 2))
    include_external = data.get("include_external", False)

    if not url:
        return jsonify({"error": "No URL provided"})

    if not url.startswith("http"):
        url = "https://" + url

    # Instantiate and run the async crawler
    try:
        crawler = AsyncCrawler(
            start_url=url,
            max_depth=max_depth,
            include_external=include_external
        )
        
        # Run the async crawler in a new event loop
        results = asyncio.run(crawler.run())
        return jsonify(results)
    except Exception as e:
        print(f"Crawler Error: {e}")
        return jsonify({"error": f"Internal Server Error: {str(e)}"}), 500

if __name__ == "__main__":
    import sys
    if sys.platform == 'win32':
        asyncio.set_event_loop_policy(asyncio.WindowsSelectorEventLoopPolicy())
    app.run(debug=True)
