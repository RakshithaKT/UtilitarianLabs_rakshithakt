import json

# === FACEBOOK ===
with open("Facebook_posts_5.json", "r", encoding="utf-8") as f:
    fb = json.load(f)

MLA_PAGES = {"Dr. Somendra Tomar", "Atul Pradhan", "Shahid Manzoor", "HAJI GHULAM MUHAMMAD"}

print("=" * 70)
print("FACEBOOK - Comment Distribution Per MLA")
print("=" * 70)

fb_total_posts_with_comments = 0
fb_total_comments = 0
fb_high_value_posts = 0
fb_high_value_comments = 0

for mla in sorted(MLA_PAGES):
    posts = [p for p in fb if p.get("page_name") == mla]
    posts_with_comments = [p for p in posts if p.get("num_comments", 0) > 0]
    total_comments = sum(p.get("num_comments", 0) for p in posts)

    fb_total_posts_with_comments += len(posts_with_comments)
    fb_total_comments += total_comments

    # Bucket analysis
    b0 = sum(1 for p in posts if p.get("num_comments", 0) == 0)
    b1 = sum(1 for p in posts if 1 <= p.get("num_comments", 0) <= 5)
    b2 = sum(1 for p in posts if 6 <= p.get("num_comments", 0) <= 20)
    b3 = sum(1 for p in posts if 21 <= p.get("num_comments", 0) <= 50)
    b4 = sum(1 for p in posts if p.get("num_comments", 0) > 50)

    # High-value = posts with 5+ comments
    hv_posts = [p for p in posts if p.get("num_comments", 0) >= 5]
    hv_comments = sum(p.get("num_comments", 0) for p in hv_posts)
    fb_high_value_posts += len(hv_posts)
    fb_high_value_comments += hv_comments

    print(f"\n  {mla}:")
    print(f"    Total: {len(posts)} posts | {len(posts_with_comments)} with comments | {total_comments:,} comments")
    print(f"    Buckets: 0={b0}, 1-5={b1}, 6-20={b2}, 21-50={b3}, 50+={b4}")
    print(f"    High-value (5+ comments): {len(hv_posts)} posts covering {hv_comments:,} comments")

print(f"\n  --- FB TOTALS ---")
print(f"  All posts with comments: {fb_total_posts_with_comments} posts | {fb_total_comments:,} comments")
print(f"  High-value (5+ comments): {fb_high_value_posts} posts | {fb_high_value_comments:,} comments ({fb_high_value_comments/fb_total_comments*100:.0f}% of all comments)")

# === INSTAGRAM ===
print("\n" + "=" * 70)
print("INSTAGRAM - Comment Data Already Available")
print("=" * 70)

with open("Insta_posts_5.json", "r", encoding="utf-8") as f:
    ig = json.load(f)

ig_total_count = 0
ig_total_scraped = 0

for user in sorted(set(p.get("user_posted", "?") for p in ig)):
    user_posts = [p for p in ig if p.get("user_posted") == user]
    total_nc = sum(p.get("num_comments", 0) for p in user_posts)
    scraped = sum(len(p.get("latest_comments", [])) for p in user_posts)
    pwc = sum(1 for p in user_posts if p.get("num_comments", 0) > 0)
    ig_total_count += total_nc
    ig_total_scraped += scraped
    pct = (scraped / total_nc * 100) if total_nc > 0 else 0
    print(f"  {user}: {len(user_posts)} posts | {pwc} with comments | {total_nc:,} total | {scraped} already scraped ({pct:.0f}%)")

print(f"\n  --- IG TOTALS ---")
print(f"  Total comments expected: {ig_total_count:,} | Already scraped: {ig_total_scraped} ({ig_total_scraped/ig_total_count*100:.0f}%)")
print(f"  Missing: ~{ig_total_count - ig_total_scraped:,} comments")

# === YOUTUBE ===
print("\n" + "=" * 70)
print("YOUTUBE - Comment Situation")
print("=" * 70)

with open("Somendra_youtube.json", "r", encoding="utf-8") as f:
    yt = json.load(f)

for v in yt:
    print(f"  '{v.get('title', '?')[:50]}' | views={v.get('views',0)} | likes={v.get('likes',0)}")

total_views = sum(v.get("views", 0) for v in yt)
print(f"\n  Total: {len(yt)} videos | {total_views} views | Very low engagement")
