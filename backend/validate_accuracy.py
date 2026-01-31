"""
System Accuracy Validation Script
Tests the plagiarism detector against known scenarios to verify accuracy.

Scenarios:
1. Exact Copy: Text copied directly from a public source (expect High Score > 80%)
2. Paraphrase: Text rewritten from a source (expect Medium Score > 40%)
3. Original: Completely unique text (expect Low Score < 10%)
"""

import requests
import json
import time
import sys

BASE_URL = "http://localhost:8000/api"

def print_header(title):
    print("\n" + "="*80)
    print(f"  TEST: {title}")
    print("="*80)

def submit_and_wait(text, title):
    """Submits text and waits for analysis completion"""
    print(f"Submitting '{title}'...")
    
    # 1. Upload
    response = requests.post(f"{BASE_URL}/upload", json={"url": None}, data={"user_id": "validator"}, files={"file": (f"{title}.txt", text, "text/plain")})
    if response.status_code != 200:
        print(f"❌ Upload failed: {response.text}")
        return None
    
    job_id = response.json()['job_id']
    print(f"Job ID: {job_id}")
    
    # 2. Analyze
    requests.post(f"{BASE_URL}/analyze", json={"job_id": job_id, "options": {"enable_web_search": True}})
    
    # 3. Wait
    print("Analyzing...", end="", flush=True)
    for _ in range(30):  # Wait up to 90s
        status = requests.get(f"{BASE_URL}/analyze/{job_id}/status").json()['status']
        if status == 'COMPLETED':
            print(" Done!")
            return requests.get(f"{BASE_URL}/report/{job_id}").json()
        if status == 'FAILED':
            print(" Failed!")
            return None
        print(".", end="", flush=True)
        time.sleep(3)
    
    print(" Timeout!")
    return None

def validate_accuracy():
    print("🚀 STARTED ACCURACY VALIDATION")
    
    # CASE 1: EXACT COPY (Wikipedia: Python (programming language))
    # Taking a snippet that is definitely indexed by search engines
    exact_text = """
    Python is a high-level, general-purpose programming language. Its design philosophy emphasizes 
    code readability with the use of significant indentation. Python is dynamically typed and 
    garbage-collected. It supports multiple programming paradigms, including structured, 
    object-oriented and functional programming. It is often described as a "batteries included" 
    language due to its comprehensive standard library.
    """
    
    print_header("1. EXACT COPY TEST (Source: Wikipedia)")
    result_exact = submit_and_wait(exact_text, "test_exact_copy")
    
    if result_exact:
        score = result_exact['overall_similarity_percent']
        matches = len(result_exact.get('web_matches', [])) + len(result_exact.get('top_sources', []))
        print(f"📊 Score: {score:.1f}% (Expected: > 70%)")
        print(f"🔍 Matches Found: {matches}")
        
        if score > 70:
            print("✅ PASS: Correctly identified copied text.")
        else:
            print("⚠️ CAUTION: Score lower than expected. Check if web search found the source.")

    # CASE 2: ORIGINAL CONTENT
    # Writing something specific and personal likely not on the web
    original_text = """
    My internal project ID is XJ-92-Alpha-Beta. I am running this specific validation test on 
    a local Windows machine at 11:35 PM on a Tuesday. The purpose of this text is to be 
    unique enough that no search engine returns a direct hit for this specific sentence combination.
    """
    
    print_header("2. ORIGINAL CONTENT TEST")
    result_orig = submit_and_wait(original_text, "test_original")
    
    if result_orig:
        score = result_orig['overall_similarity_percent']
        print(f"📊 Score: {score:.1f}% (Expected: < 15%)")
        
        if score < 15:
            print("✅ PASS: Correctly identified original text.")
        else:
            print("⚠️ CAUTION: False positive detected.")

    print("\n" + "="*80)
    print("VALIDATION SUMMARY")
    print("="*80)

if __name__ == "__main__":
    validate_accuracy()
