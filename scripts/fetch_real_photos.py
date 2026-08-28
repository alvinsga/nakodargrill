#!/usr/bin/env python3
import urllib.request
import urllib.parse
import ssl
import re
import json
import os
import subprocess

ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/avif,image/webp,image/apng,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.9',
    'Referer': 'https://www.google.com/'
}

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '../assets/images')
os.makedirs(OUTPUT_DIR, exist_ok=True)

def search_images(query, max_results=5):
    print(f"Searching images for: {query}")
    encoded = urllib.parse.quote_plus(query)
    # Duckduckgo image search token extraction
    url = f"https://duckduckgo.com/?q={encoded}&t=h_&iax=images&ia=images"
    req = urllib.request.Request(url, headers=HEADERS)
    try:
        with urllib.request.urlopen(req, context=ctx, timeout=10) as resp:
            html = resp.read().decode('utf-8', errors='ignore')
        
        vqd_match = re.search(r'vqd=([\d\-]+)', html)
        if not vqd_match:
            vqd_match = re.search(r'vqd=["\']([\d\-]+)["\']', html)
            
        if vqd_match:
            vqd = vqd_match.group(1)
            api_url = f"https://duckduckgo.com/i.js?l=us-en&o=json&q={encoded}&vqd={vqd}&f=,,,&p=1"
            api_req = urllib.request.Request(api_url, headers=HEADERS)
            with urllib.request.urlopen(api_req, context=ctx, timeout=10) as api_resp:
                data = json.loads(api_resp.read().decode('utf-8'))
                results = [r['image'] for r in data.get('results', [])[:max_results]]
                return results
    except Exception as e:
        print(f"Error during DuckDuckGo search: {e}")
    return []

def download_image(url, filename):
    dest = os.path.join(OUTPUT_DIR, filename)
    print(f"Downloading {url[:80]}... -> {filename}")
    try:
        req = urllib.request.Request(url, headers=HEADERS)
        with urllib.request.urlopen(req, context=ctx, timeout=15) as resp:
            content = resp.read()
            if len(content) > 5000: # Ensure valid image
                with open(dest, 'wb') as f:
                    f.write(content)
                print(f"Successfully saved {filename} ({len(content)} bytes)")
                return True
            else:
                print(f"File too small ({len(content)} bytes), skipping.")
    except Exception as e:
        print(f"Failed to download {filename} from {url}: {e}")
    return False

def main():
    queries = [
        ("Nakodar Grill Glasgow restaurant interior exposed stone", "hero-townhouse.jpg"),
        ("Nakodar Grill Glasgow dining room", "restaurant-interior.jpg"),
        ("Nakodar Grill Glasgow tandoori mixed grill", "tandoori-mixed-grill.jpg"),
        ("Nakodar Grill Glasgow chicken karahi curry", "chicken-karahi.jpg"),
        ("Nakodar Grill Glasgow butter chicken curry", "butter-chicken.jpg"),
        ("Nakodar Grill Glasgow garlic naan", "garlic-naan.jpg"),
        ("Nakodar Grill Glasgow beer garden heated terrace", "heated-terrace.jpg"),
    ]

    for q, filename in queries:
        urls = search_images(q, max_results=3)
        success = False
        for u in urls:
            if download_image(u, filename):
                success = True
                break
        if not success:
            print(f"Could not find or download valid photo for {filename}")

if __name__ == '__main__':
    main()
