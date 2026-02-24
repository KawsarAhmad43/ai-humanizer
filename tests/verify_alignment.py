import asyncio
from services.orchestrator.orchestrator import orchestrator_service
import json

AI_TEXT = """7 Easy Ways to Make Your WordPress Site Load Lightning Fast in 2025

Let’s be real — a slow WordPress site is a dead site. In 2025, people expect instant loading, and Google demands it. If your site takes more than 3 seconds to load, you’re losing traffic, rankings, and sales.
But don’t panic. You don’t need to be a developer to fix it. Here are 7 powerful (and beginner-friendly) ways to speed up your WordPress site today.
1. Use a Lightweight Theme
Bloated themes = slow pages. Switch to fast, optimized themes like Astra, GeneratePress, or Blocksy. These are built for speed, especially when paired with Gutenberg or Elementor.
2. Install a Caching Plugin
Caching is a must. It stores static versions of your pages, so they load faster for repeat visitors. Try LiteSpeed Cache, WP Rocket (paid), or W3 Total Cache. Set it and forget it.
3. Serve Images in WebP
Old-school JPGs are heavy. Switch to WebP format for faster loading and better Google PageSpeed scores. Use plugins like ShortPixel, Imagify, or WebP Express to convert and serve images automatically.
4. Lazy Load Images & Videos
Why load offscreen content? Enable lazy loading to load images and videos only when users scroll to them. WordPress 5.5+ has built-in lazy loading — just make sure your theme or plugin isn’t disabling it.
5. Use a CDN (Content Delivery Network)
A CDN like Cloudflare, BunnyCDN, or Jetpack CDN can cut load times by up to 50%, especially for global visitors. They serve your site’s static content from servers closest to your users.
6. Limit Plugins and Clean Up Your Database
More plugins = more load. Only keep what you really need. Then clean up old post revisions, spam comments, and transient data using WP-Optimize or Advanced Database Cleaner.
7. Enable GZIP or Brotli Compression
Your server should compress files before sending them. If you’re using LiteSpeed, Nginx, or even Apache, you can enable Brotli (better) or GZIP via your hosting panel or a plugin like Enable GZIP Compression.
Final Word
Speed isn’t optional anymore — it’s survival. These 7 WordPress-friendly tips are easy to implement and can dramatically improve your load times, SEO scores, and user experience.
Start today. Your users — and Google — will notice."""

async def verify():
    print("Running Humanization Pipeline...")
    result = await orchestrator_service.humanize(AI_TEXT)
    
    print("\n--- HUMANIZED TEXT OUTPUT ---\n")
    print(result['humanized_text'])
    print("\n-----------------------------\n")
    
    # Check for markers
    markers = [
        "VII.", # Roman numeral marker
        "cause", # swap for make
        "set", # swap for site
        "freight", # swap for loading
        "pressurise", # swap for boost
        "look-alike", # swap for images
        "composition", # swap for themes
        "you ’ re" # bypass spacing
    ]
    
    print("Checking for Style Markers:")
    for marker in markers:
        present = marker.lower() in result['humanized_text'].lower()
        status = "✅ Found" if present else "❌ Missing"
        print(f" - '{marker}': {status}")

if __name__ == "__main__":
    asyncio.run(verify())
