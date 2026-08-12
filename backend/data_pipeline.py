import json
import os
import re
from textblob import TextBlob
from transformers import pipeline
import sys

# Define root and output paths
ROOT_DIR = r"D:\Job_hunt\Utilitarians\Athul"
OUTPUT_DIR = os.path.join(ROOT_DIR, "frontend", "public", "data")
os.makedirs(OUTPUT_DIR, exist_ok=True)

# MLAs
MLAS = {
    "Dinesh Khatik": ["dineshkhatikofficial", "Dinesh Khatik"],
    "Dr. Somendra Tomar": ["Dr. Somendra Tomar", "isomendratomar"],
    "Atul Pradhan": ["Atul Pradhan", "atul_pradhan.official"],
    "Shahid Manzoor": ["Shahid Manzoor", "shahid_manzoor__mla"],
    "Haji Ghulam Muhammad": ["HAJI GHULAM MUHAMMAD", "HajiGhulamMuhammadMeerut"]
}

# Domain Keywords
DOMAINS = {
    "Infrastructure": ["road", "bridge", "construction", "water", "electricity", "infrastructure", "building", "विकास", "सड़क", "पुल", "पानी", "बिजली", "निर्माण"],
    "Healthcare": ["hospital", "health", "doctor", "medicine", "medical", "disease", "अस्पताल", "स्वास्थ्य", "डॉक्टर", "दवा", "इलाज"],
    "Education": ["school", "college", "education", "student", "teacher", "university", "स्कूल", "शिक्षा", "छात्र", "शिक्षक", "विश्वविद्यालय"],
    "Agriculture": ["farmer", "crop", "agriculture", "kisan", "field", "किसान", "खेती", "कृषि", "फसल"],
    "Law & Order": ["police", "law", "order", "crime", "safety", "security", "पुलिस", "कानून", "सुरक्षा", "अपराध"],
    "Religion/Culture": ["temple", "festival", "culture", "religion", "puja", "मंदिर", "पूजा", "त्योहार", "धर्म", "संस्कृति"]
}

print("Loading ML Sentiment Model (This may take a moment on first run)...")
# Load a lightweight HuggingFace sentiment pipeline (will auto-download if not present)
# Using distilbert for speed and English/Hinglish baseline. 
# For true Hindi, a multilingual model is better, but heavy.
try:
    sentiment_analyzer = pipeline("sentiment-analysis", model="distilbert-base-uncased-finetuned-sst-2-english", device=-1)
    ml_enabled = True
except Exception as e:
    print(f"Warning: Failed to load HuggingFace ML model. Falling back to TextBlob. Error: {e}")
    ml_enabled = False

def get_candidate_name(identifier):
    for name, aliases in MLAS.items():
        if identifier in aliases:
            return name
    return None

def classify_domain(text):
    if not text:
        return "General/Misc"
    text = str(text).lower()
    scores = {domain: 0 for domain in DOMAINS}
    
    for domain, keywords in DOMAINS.items():
        for keyword in keywords:
            if re.search(r'\b' + keyword + r'\b', text) or keyword in text:
                scores[domain] += 1
                
    top_domain = max(scores, key=scores.get)
    if scores[top_domain] > 0:
        return top_domain
    return "General/Misc"

def get_sentiment(text):
    if not text:
        return "Neutral", 0.0
    
    if ml_enabled:
        try:
            # HuggingFace pipeline requires truncating long text
            result = sentiment_analyzer(str(text)[:512])[0]
            label = "Positive" if result['label'] == 'POSITIVE' else "Negative"
            score = result['score'] if label == "Positive" else -result['score']
            return label, score
        except Exception:
            pass # Fallback to textblob
            
    # Fallback Lexicon based
    analysis = TextBlob(str(text))
    score = analysis.sentiment.polarity
    if score > 0.1:
        return "Positive", score
    elif score < -0.1:
        return "Negative", score
    else:
        return "Neutral", score


def process_data():
    aggregated_data = {name: {
        "followers": 0,
        "total_posts": 0,
        "total_likes": 0,
        "total_comments": 0,
        "domains": {d: 0 for d in DOMAINS},
        "sentiment": {"Positive": 0, "Negative": 0, "Neutral": 0},
        "platforms": {"Facebook": 0, "Instagram": 0}
    } for name in MLAS}
    
    aggregated_data["General/Misc"] = 0 # for domain init fix
    for name in MLAS:
        aggregated_data[name]["domains"]["General/Misc"] = 0

    # 1. FACEBOOK
    print("Processing Facebook Posts...")
    fb_files = ["Facebook_posts_5.json", "Dinesh_khatik_fb_posts.json"]
    for fb_file in fb_files:
        path = os.path.join(ROOT_DIR, fb_file)
        if not os.path.exists(path):
            continue
            
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        for post in data:
            candidate = get_candidate_name(post.get("page_name"))
            if not candidate:
                continue
                
            aggregated_data[candidate]["total_posts"] += 1
            aggregated_data[candidate]["platforms"]["Facebook"] += 1
            
            # Engagement
            likes = post.get("likes", 0)
            if isinstance(likes, str) and likes.isdigit(): likes = int(likes)
            aggregated_data[candidate]["total_likes"] += (likes or 0)
            
            comments = post.get("num_comments", 0)
            if isinstance(comments, str) and comments.isdigit(): comments = int(comments)
            aggregated_data[candidate]["total_comments"] += (comments or 0)
            
            # Followers (take max encountered)
            followers = post.get("page_followers", 0)
            if followers and followers > aggregated_data[candidate]["followers"]:
                aggregated_data[candidate]["followers"] = followers
                
            # Domain
            content = ""
            if "original_post" in post and isinstance(post["original_post"], dict):
                content = post["original_post"].get("content", "")
            if not content:
                content = post.get("message", "")
                
            domain = classify_domain(content)
            aggregated_data[candidate]["domains"][domain] += 1

    # 2. INSTAGRAM
    print("Processing Instagram Posts & Sentiments...")
    ig_path = os.path.join(ROOT_DIR, "Insta_posts_5.json")
    if os.path.exists(ig_path):
        with open(ig_path, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
        for post in data:
            candidate = get_candidate_name(post.get("user_posted"))
            if not candidate:
                continue
                
            aggregated_data[candidate]["total_posts"] += 1
            aggregated_data[candidate]["platforms"]["Instagram"] += 1
            aggregated_data[candidate]["total_likes"] += post.get("likes", 0)
            aggregated_data[candidate]["total_comments"] += post.get("num_comments", 0)
            
            domain = classify_domain(post.get("description", ""))
            aggregated_data[candidate]["domains"][domain] += 1
            
            # Sentiment Analysis on comments
            for comment_obj in post.get("latest_comments", []):
                text = comment_obj.get("comments", "")
                if text:
                    label, _ = get_sentiment(text)
                    aggregated_data[candidate]["sentiment"][label] += 1

    # Output JSON
    output_path = os.path.join(OUTPUT_DIR, "dashboard_metrics.json")
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(aggregated_data, f, ensure_ascii=False, indent=2)
        
    print(f"Data processing complete. Saved to {output_path}")

if __name__ == "__main__":
    process_data()
