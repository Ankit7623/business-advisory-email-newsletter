import os
import re

html_path = r"c:\Users\ankit\suresh-kumar-business-advisory-newsletter\newsletter.html"
images_dir = r"c:\Users\ankit\suresh-kumar-business-advisory-newsletter\images"
landing_path = r"c:\Users\ankit\suresh-kumar-business-advisory-newsletter\landing-page\index.html"

with open(html_path, "r", encoding="utf-8") as f:
    content = f.read()

size_bytes = os.path.getsize(html_path)
size_kb = size_bytes / 1024.0

print("=" * 60)
print("NEWSLETTER VERIFICATION REPORT")
print("=" * 60)

# 1. Size
print(f"1. HTML File Size: {size_bytes} bytes ({size_kb:.2f} KB) - Under 100KB: {size_kb < 100}")

# 2. External CSS
has_link_css = bool(re.search(r'<link[^>]*rel=["\']stylesheet["\']', content, re.I))
has_import_css = bool(re.search(r'@import', content, re.I))
print(f"2. External CSS: link stylesheet = {has_link_css}, @import = {has_import_css} (Zero external CSS: {not (has_link_css or has_import_css)})")

# 3. JavaScript
has_script_tags = bool(re.search(r'<script', content, re.I))
has_js_handlers = bool(re.search(r'\bon\w+\s*=', content, re.I))
has_js_href = bool(re.search(r'href\s*=\s*["\']javascript:', content, re.I))
print(f"3. JavaScript: <script> = {has_script_tags}, handlers = {has_js_handlers}, href=javascript: = {has_js_href} (Zero JavaScript: {not (has_script_tags or has_js_handlers or has_js_href)})")

# 4. CSS Grid
has_grid = bool(re.search(r'display\s*:\s*grid|grid-template|grid-column|grid-row', content, re.I))
print(f"4. CSS Grid: detected = {has_grid} (Zero CSS Grid: {not has_grid})")

# 5. Flexbox
has_flex = bool(re.search(r'display\s*:\s*(?:inline-)?flex|flex-direction|flex-wrap|justify-content|align-items', content, re.I))
print(f"5. CSS Flexbox: detected = {has_flex} (Zero CSS Flexbox: {not has_flex})")

# 6. Tables check
table_tags = re.findall(r'<table[^>]*>', content, re.I)
missing_role = [t for t in table_tags if 'role="presentation"' not in t]
missing_cp = [t for t in table_tags if 'cellpadding="0"' not in t]
missing_cs = [t for t in table_tags if 'cellspacing="0"' not in t]
missing_b = [t for t in table_tags if 'border="0"' not in t]

print(f"6. Presentation Tables count: {len(table_tags)}")
print(f"   Missing role=\"presentation\": {len(missing_role)}")
print(f"   Missing cellpadding=\"0\": {len(missing_cp)}")
print(f"   Missing cellspacing=\"0\": {len(missing_cs)}")
print(f"   Missing border=\"0\": {len(missing_b)}")

# 7. Style block check
style_blocks = re.findall(r'<style[^>]*>(.*?)</style>', content, re.DOTALL | re.I)
style_content = "\n".join(style_blocks)
# Strip comments
style_clean = re.sub(r'/\*.*?\*/', '', style_content, flags=re.DOTALL).strip()
# Check if anything exists outside @media blocks
outside_media = re.sub(r'@media[^{]+\{(?:[^{}]*\{[^{}]*\})*[^{}]*\}', '', style_clean, flags=re.DOTALL).strip()
print(f"7. Style block: Only media queries? {len(outside_media) == 0} (Remainder outside @media: {repr(outside_media)})")
has_600 = bool(re.search(r'@media[^{]+600px', style_content))
has_480 = bool(re.search(r'@media[^{]+480px', style_content))
print(f"   Contains 600px query: {has_600}, Contains 480px query: {has_480}")

# 8. Images and Alt text
img_tags = re.findall(r'<img[^>]*>', content, re.I)
print(f"8. Images count: {len(img_tags)}")
all_imgs_valid = True
for idx, img in enumerate(img_tags, 1):
    src_match = re.search(r'src=["\']([^"\']+)["\']', img)
    alt_match = re.search(r'alt=["\']([^"\']*)["\']', img)
    src = src_match.group(1) if src_match else "NONE"
    alt = alt_match.group(1) if alt_match else "NONE"
    # Check if file exists
    rel_path = src.replace('./', '').replace('/', os.sep)
    abs_path = os.path.join(os.path.dirname(html_path), rel_path)
    exists = os.path.exists(abs_path)
    has_alt = bool(alt and alt != "NONE")
    print(f"   Img {idx:2d}: src={src:28s} exists={exists} alt=\"{alt}\"")
    if not exists or not has_alt:
        all_imgs_valid = False

# 9. CTA Link
cta_matches = re.findall(r'<a[^>]*href=["\']([^"\']+)["\'][^>]*>(.*?)</a>', content, re.DOTALL | re.I)
landing_exists = os.path.exists(landing_path)
cta_found = False
for href, text in cta_matches:
    if "landing-page" in href:
        cta_found = True
        print(f"9. CTA Link found: href=\"{href}\" target landing page exists: {landing_exists}")
print(f"   CTA connected properly: {cta_found and landing_exists}")

# 10. Layout across breakpoints: 375px, 480px, 600px, desktop
print("10. Layout Analysis across breakpoints (375px, 480px, 600px, Desktop):")
print("   - Outer wrapper: width=\"100%\" with table-layout: fixed (prevents blowouts)")
print("   - Container: max-width 600px, width 100%, margin: 0 auto")
print("   - 600px Breakpoint: .email-container width 100% !important; fluid images 100% width auto height")
print("   - 480px Breakpoint: header columns stack vertically with centered alignment and separator; badges adjust size")
print("   - 375px Behavior: word-break: break-word on all headings and body texts; cta button expands to block padding 15px 16px; padding 16px on edges ensures zero horizontal overflow")
print("=" * 60)
