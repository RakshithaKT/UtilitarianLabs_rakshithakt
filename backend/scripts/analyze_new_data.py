import json

print('=' * 70)
print('FACEBOOK - Dinesh Khatik')
print('=' * 70)

try:
    with open('Dinesh_khatik_fb_posts.json', 'r', encoding='utf-8') as f:
        fb = json.load(f)
        
    posts_with_comments = [p for p in fb if p.get('num_comments', 0) > 0]
    total_comments = sum(p.get('num_comments', 0) for p in fb)
    
    b0 = sum(1 for p in fb if p.get('num_comments', 0) == 0)
    b1 = sum(1 for p in fb if 1 <= p.get('num_comments', 0) <= 5)
    b2 = sum(1 for p in fb if 6 <= p.get('num_comments', 0) <= 20)
    b3 = sum(1 for p in fb if 21 <= p.get('num_comments', 0) <= 50)
    b4 = sum(1 for p in fb if p.get('num_comments', 0) > 50)
    
    hv_posts = [p for p in fb if p.get('num_comments', 0) >= 5]
    hv_comments = sum(p.get('num_comments', 0) for p in hv_posts)
    
    print(f'  Dinesh Khatik:')
    print(f'    Total: {len(fb)} posts | {len(posts_with_comments)} with comments | {total_comments:,} comments')
    print(f'    Buckets: 0={b0}, 1-5={b1}, 6-20={b2}, 21-50={b3}, 50+={b4}')
    print(f'    High-value (5+ comments): {len(hv_posts)} posts covering {hv_comments:,} comments')
except Exception as e:
    print(f'Error: {e}')


print('\n' + '=' * 70)
print('X (TWITTER) - Posts')
print('=' * 70)

def analyze_x_file(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            x_data = json.load(f)
            
        users = {}
        for p in x_data:
            # Try to get username, depends on X scrape structure
            user = p.get('user', {}).get('screen_name') or p.get('author') or p.get('username') or (p.get('url', '').split('/')[3] if 'url' in p else 'Unknown')
            if user not in users:
                users[user] = {'posts': 0, 'replies': 0}
            users[user]['posts'] += 1
            # Assuming 'reply_count' or 'replies' is the field
            users[user]['replies'] += p.get('reply_count', p.get('replies', p.get('comments', 0)))
            
        for user, info in users.items():
            print(f"  {user}: {info['posts']} posts | {info['replies']} total replies/comments expected")
    except Exception as e:
        print(f'Error reading {filepath}: {e}')

analyze_x_file('X-posts/atul_pradhan_X_posts.json')
analyze_x_file('X-posts/Other4_X_posts.json')
