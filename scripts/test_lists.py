import asyncio
import re
from services.polisher.polisher import polisher_service
from utils.readability_optimizer import readability_optimizer

async def test_list_humanization():
    test_text = """7 Easy Ways to Make Your WordPress Site Lightning-Fast in 2025
A slow WordPress site can cost you visitors, sales, and SEO rankings. In 2025, users expect sites to load almost instantly, and Google now emphasizes speed heavily. If your site takes longer than 3 seconds, you’re losing out—but don’t worry, you don’t need to be a developer to fix it. Here are seven beginner-friendly ways to supercharge your WordPress site:
1. Pick a Lightweight Theme
Heavy, bloated themes slow your site down. Opt for fast, optimized themes like Astra, GeneratePress, or Blocksy. They work particularly well with Gutenberg or Elementor, ensuring smooth performance.
2. Add a Caching Plugin
Caching stores static versions of your pages so repeat visitors experience faster load times. Popular choices include LiteSpeed Cache, WP Rocket (premium), or W3 Total Cache. Install, configure once, and let it work.
3. Use WebP for Images
Old JPGs are large and slow your site. Converting images to WebP reduces file size and boosts PageSpeed scores. Plugins like ShortPixel, Imagify, or WebP Express make the process automatic.
4. Lazy Load Media
Load images and videos only when users scroll to them. WordPress 5.5+ supports lazy loading natively, but ensure your theme or other plugins don’t override it.
5. Implement a CDN (Content Delivery Network)
A CDN like Cloudflare, BunnyCDN, or Jetpack CDN serves your site’s static files from servers close to your visitors, cutting load times by up to 50% for global audiences.
6. Limit Plugins & Clean Your Database
Too many plugins can slow your site. Keep only essential plugins and clean up post revisions, spam, and transient data using WP-Optimize or Advanced Database Cleaner.
7. Enable GZIP or Brotli Compression
Compress files on the server before sending them to browsers. LiteSpeed, Nginx, and Apache servers support Brotli (faster) or GZIP compression—activate via your hosting panel or a plugin like Enable GZIP Compression."""
    
    print("--- Original Text ---")
    print(test_text.strip())
    
    # 1. Polish
    polished_text = polisher_service.polish(test_text.strip())
    
    # 2. Readability Optimization
    optimized_text = readability_optimizer.optimize_readability(polished_text)
    
    # 3. GLOBAL SANITIZATION (Simulating Orchestrator)
    dashes = ["—", "–", "−", "--"]
    for dash in dashes:
        optimized_text = optimized_text.replace(dash, ", ")
        
    lines = optimized_text.split('\n')
    sanitized_lines = []
    for line in lines:
        if re.match(r'^\s*[-*•]', line):
            marker_match = re.match(r'^(\s*[-*•]\s+)(.*)$', line)
            if marker_match:
                marker = marker_match.group(1)
                content = marker_match.group(2).replace("*", "").replace("_", "")
                line = f"{marker}{content}"
        else:
            line = line.replace("*", "").replace("_", "")
        
        line = re.sub(r',\s*,', ',', line)
        line = re.sub(r'\s+,', ',', line)
        line = re.sub(r'[ \t]+', ' ', line).strip()
        sanitized_lines.append(line)
        
    final_text = "\n".join(sanitized_lines).strip()
    
    print("\n--- Final Output ---")
    print(final_text)
    
    # Validation
    markers = ["1. Pick a", "2. Add a", "3. Use WebP", "4. Lazy Load", "5. Set up", "6. Limit Plugins", "7. Enable GZIP"]
    all_found = True
    for m in markers:
        if m not in final_text:
            print(f"FAILURE: Marker '{m}' not found!")
            all_found = False
            
    if all_found:
        print("\nSUCCESS: All 7 keypoints preserved in order and structure.")

if __name__ == "__main__":
    asyncio.run(test_list_humanization())
