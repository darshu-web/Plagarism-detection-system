"""
Test script to verify plagiarism detection API functionality.
Tests web search and similarity detection features.
"""

import requests
import json
import time

BASE_URL = "http://localhost:8000"

def test_health():
    """Test if the API is running"""
    print("\n" + "="*60)
    print("TEST 1: Health Check")
    print("="*60)
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status Code: {response.status_code}")
        print(f"Response: {response.json()}")
        print("✅ Health check passed")
        return True
    except Exception as e:
        print(f"❌ Health check failed: {e}")
        return False

def test_submit_document():
    """Test document submission for plagiarism detection"""
    print("\n" + "="*60)
    print("TEST 2: Document Submission")
    print("="*60)
    
    # Sample text for testing
    sample_text = """
    Machine learning is a subset of artificial intelligence that enables 
    computers to learn from data without being explicitly programmed. 
    Deep learning uses neural networks with multiple layers to process 
    complex patterns in data. Convolutional neural networks are particularly 
    effective for computer vision tasks.
    
    Natural language processing is another important application of machine 
    learning. It enables computers to understand, interpret, and generate 
    human language.
    """
    
    try:
        # Submit the document
        payload = {
            "text": sample_text,
            "title": "Test Document - ML Overview",
            "search_web": True  # Enable web search
        }
        
        print("Submitting document...")
        response = requests.post(
            f"{BASE_URL}/api/documents/submit",
            json=payload
        )
        
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200 or response.status_code == 201:
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)}")
            
            # Extract task ID or document ID
            task_id = result.get('task_id') or result.get('id')
            print(f"\n📝 Task/Document ID: {task_id}")
            print("✅ Document submitted successfully")
            return task_id
        else:
            print(f"Response: {response.text}")
            print("❌ Document submission failed")
            return None
            
    except Exception as e:
        print(f"❌ Error during submission: {e}")
        return None

def test_check_status(task_id):
    """Check the status of a submitted document"""
    print("\n" + "="*60)
    print("TEST 3: Check Analysis Status")
    print("="*60)
    
    if not task_id:
        print("⚠️  No task ID provided, skipping status check")
        return None
    
    try:
        # Wait a bit for processing
        print("Waiting for analysis to complete...")
        time.sleep(3)
        
        # Check status
        response = requests.get(f"{BASE_URL}/api/tasks/{task_id}/status")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"Response: {json.dumps(result, indent=2)}")
            print("✅ Status check passed")
            return result
        else:
            print(f"Response: {response.text}")
            print("❌ Status check failed")
            return None
            
    except Exception as e:
        print(f"❌ Error checking status: {e}")
        return None

def test_get_results(task_id):
    """Get the plagiarism detection results"""
    print("\n" + "="*60)
    print("TEST 4: Get Analysis Results")
    print("="*60)
    
    if not task_id:
        print("⚠️  No task ID provided, skipping results check")
        return
    
    try:
        # Wait for processing to complete
        print("Waiting for analysis to complete...")
        time.sleep(5)
        
        # Get results
        response = requests.get(f"{BASE_URL}/api/documents/{task_id}/results")
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"\n📊 ANALYSIS RESULTS:")
            print("-" * 60)
            
            # Overall similarity
            if 'overall_similarity' in result:
                print(f"Overall Similarity: {result['overall_similarity']:.2%}")
            
            # Web search results
            if 'web_matches' in result:
                print(f"\n🔍 Web Matches Found: {len(result['web_matches'])}")
                for i, match in enumerate(result['web_matches'][:3], 1):
                    print(f"  {i}. {match.get('url', 'N/A')}")
                    print(f"     Similarity: {match.get('similarity', 0):.2%}")
            
            # Similarity spans
            if 'similar_spans' in result:
                print(f"\n📍 Similar Spans Found: {len(result['similar_spans'])}")
                for i, span in enumerate(result['similar_spans'][:3], 1):
                    print(f"  {i}. '{span.get('text', 'N/A')[:50]}...'")
                    print(f"     Score: {span.get('score', 0):.2%}")
            
            print("\n" + json.dumps(result, indent=2))
            print("\n✅ Results retrieved successfully")
            
            # Summary
            print("\n" + "="*60)
            print("VERIFICATION SUMMARY")
            print("="*60)
            web_search_working = 'web_matches' in result or 'sources' in result
            similarity_working = 'overall_similarity' in result or 'similar_spans' in result
            
            print(f"🔍 Web Search: {'✅ WORKING' if web_search_working else '❌ NOT DETECTED'}")
            print(f"🔬 Similarity Detection: {'✅ WORKING' if similarity_working else '❌ NOT DETECTED'}")
            
        else:
            print(f"Response: {response.text}")
            print("❌ Failed to get results")
            
    except Exception as e:
        print(f"❌ Error getting results: {e}")

def main():
    print("\n" + "="*60)
    print("PLAGIARISM DETECTION SYSTEM - API TEST")
    print("="*60)
    
    # Run tests sequentially
    if not test_health():
        print("\n⚠️  API is not responsive. Make sure the backend is running.")
        return
    
    task_id = test_submit_document()
    test_check_status(task_id)
    test_get_results(task_id)
    
    print("\n" + "="*60)
    print("TESTS COMPLETED")
    print("="*60)

if __name__ == "__main__":
    main()
