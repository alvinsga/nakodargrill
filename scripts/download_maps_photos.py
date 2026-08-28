#!/usr/bin/env python3
import urllib.request
import urllib.parse
import ssl
import re
import json
import os
import subprocess

# Bypass SSL verify for macOS Python certificates
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'en-US,en;q=0.5'
}

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), '../assets/images')
os.makedirs(OUTPUT_DIR, exist_ok=True)

def fetch_google_maps_photos():
    maps_url = "https://maps.app.goo.gl/XeKYky3Lp6waKPNy7"
    print(f"Resolving {maps_url}...")
    
    html = ""
    try:
        req = urllib.request.Request(maps_url, headers=HEADERS)
        with urllib.request.urlopen(req, context=ctx, timeout=15) as response:
            final_url = response.geturl()
            html = response.read().decode('utf-8', errors='ignore')
            print(f"Final URL: {final_url[:100]}...")
    except Exception as e:
        print(f"Error fetching short URL: {e}")
        try:
            # Try curl -k -L
            cmd = ["curl", "-k", "-L", "-A", HEADERS['User-Agent'], maps_url]
            res = subprocess.run(cmd, capture_output=True, text=True, timeout=15)
            html = res.stdout
        except Exception as err:
            print("Curl fallback error:", err)

    if not html or len(html) < 200:
        # Fetch directly the full Nakodar Grill place search
        place_url = "https://www.google.com/maps/search/Nakodar+Grill+Glasgow+Annfield+Place"
        try:
            req2 = urllib.request.Request(place_url, headers=HEADERS)
            with urllib.request.urlopen(req2, context=ctx, timeout=15) as resp:
                html = resp.read().decode('utf-8', errors='ignore')
        except Exception as e:
            print("Search place fetch error:", e)

    # Extract all lh3/lh5 googleusercontent URLs
    pattern = r'https://lh[35]\.googleusercontent\.com/p/[a-zA-Z0-9_\-]+'
    matches = list(set(re.findall(pattern, html)))
    print(f"Found {len(matches)} distinct Google Maps photos from page.")

    # Also search for streetview/places imagery if fewer
    if len(matches) == 0:
        pattern2 = r'https://lh[35]\.googleusercontent\.com/[a-zA-Z0-9_\-/=]+'
        matches = list(set(re.findall(pattern2, html)))
        print(f"Found {len(matches)} generic Google usercontent matches.")

    # Target filenames
    target_names = [
        "hero-townhouse.jpg",
        "restaurant-interior.jpg",
        "tandoori-mixed-grill.jpg",
        "chicken-karahi.jpg",
        "butter-chicken.jpg",
        "garlic-naan.jpg",
        "heated-terrace.jpg"
    ]

    downloaded = []
    for i, match in enumerate(matches):
        if i >= len(target_names):
            filename = f"nakodar-gallery-{i+1}.jpg"
        else:
            filename = target_names[i]

        size_suffix = "=w1200-h800-k-no" if "=w" not in match else ""
        img_url = match + size_suffix
        dest_path = os.path.join(OUTPUT_DIR, filename)
        print(f"Downloading [{i+1}/{len(matches)}] {img_url} -> {filename}...")
        try:
            img_req = urllib.request.Request(img_url, headers=HEADERS)
            with urllib.request.urlopen(img_req, context=ctx, timeout=15) as img_resp:
                with open(dest_path, 'wb') as f:
                    f.write(img_resp.read())
            downloaded.append(filename)
            print(f"Saved {filename} ({os.path.getsize(dest_path)} bytes)")
        except Exception as e:
            print(f"Failed to download {filename}: {e}")

    return downloaded

if __name__ == '__main__':
    photos = fetch_google_maps_photos()
    print(f"Complete! Downloaded {len(photos)} photos into assets/images/")
