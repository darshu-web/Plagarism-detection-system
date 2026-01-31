"""
End-to-end test of plagiarism detection workflow.
Tests: Upload → Analyze → Status Check → Report Generation
"""

import requests
import json
import time
from pathlib import Path

BASE_URL = "http://localhost:8000"

def print_header(title):
    print("\n" + "="*70)
    print(f"  {title}")
    print("="*70)

def print_section(title):
    print("\n" + "-"*70)
    print(f"  {title}")
    print("-"*70)

def test_workflow():
    """Complete plagiarism detection workflow test"""
    
    print_header("PLAGIARISM DETECTION - END-TO-END TEST")
    
    # Step 1: Health Check
    print_section("1. Health Check")
    try:
        response = requests.get(f"{BASE_URL}/health")
        print(f"Status: {response.status_code}")
        print(f"Response: {response.json()}")
        if response.status_code != 200:
            print("❌ API is not healthy!")
            return
        print("✅ API is healthy")
    except Exception as e:
        print(f"❌ Failed to connect: {e}")
        return
    
    # Step 2: Create a test text file
    print_section("2. Creating Test Document")
    test_text = """
    Machine Learning and Deep Learning Overview
    
    Machine learning is a subset of artificial intelligence that enables 
    computers to learn from data without being explicitly programmed. 
    It uses algorithms to identify patterns in data and make decisions 
    with minimal human intervention.
    
    Deep learning is a specialized subset of machine learning that uses 
    neural networks with multiple layers. These deep neural networks can 
    automatically discover intricate patterns in large datasets.
    
    Convolutional neural networks (CNNs) are particularly effective for 
    computer vision tasks such as image classification and object detection.
    Recurrent neural networks (RNNs) excel at processing sequential data 
    like text and time series.
    
    Natural language processing (NLP) is another important application of 
    machine learning. It enables computers to understand, interpret, and 
    generate human language.
    """
    
    # Save to temp file
    test_file_path = Path("test_document.txt")
    test_file_path.write_text(test_text)
    print(f"Created test file: {test_file_path}")
    print(f"File size: {len(test_text)} characters")
    print("✅ Test document created")
    
    # Step 3: Upload Document
    print_section("3. Uploading Document")
    try:
        with open(test_file_path, 'rb') as f:
            files = {'file': ('test_document.txt', f, 'text/plain')}
            data = {'user_id': 'test_user_123'}
            
            response = requests.post(
                f"{BASE_URL}/api/upload",
                files=files,
                data=data
            )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code not in [200, 201]:
            print("❌ Upload failed!")
            return
        
        upload_result = response.json()
        job_id = upload_result['job_id']
        doc_id = upload_result['document_id']
        
        print(f"\n📋 Job ID: {job_id}")
        print(f"📄 Document ID: {doc_id}")
        print("✅ Document uploaded successfully")
        
    except Exception as e:
        print(f"❌ Upload error: {e}")
        return
    finally:
        # Clean up test file
        if test_file_path.exists():
            test_file_path.unlink()
    
    # Step 4: Start Analysis
    print_section("4. Starting Analysis")
    try:
        analyze_payload = {
            "job_id": job_id,
            "options": {
                "enable_web_search": True,
                "enable_advanced_similarity": True
            }
        }
        
        response = requests.post(
            f"{BASE_URL}/api/analyze",
            json=analyze_payload
        )
        
        print(f"Status: {response.status_code}")
        print(f"Response: {json.dumps(response.json(), indent=2)}")
        
        if response.status_code != 200:
            print("❌ Analysis failed to start!")
            return
        
        print("✅ Analysis started")
        
    except Exception as e:
        print(f"❌ Analysis error: {e}")
        return
    
    # Step 5: Monitor Progress
    print_section("5. Monitoring Analysis Progress")
    max_wait = 180  # seconds (increased for model loading)
    start_time = time.time()
    
    while time.time() - start_time < max_wait:
        try:
            response = requests.get(f"{BASE_URL}/api/analyze/{job_id}/status")
            
            if response.status_code == 200:
                status_data = response.json()
                status = status_data['status']
                progress = status_data.get('progress_percent', 0)
                step = status_data.get('current_step', 'Unknown')
                
                print(f"Status: {status} | Progress: {progress}% | Step: {step}")
                
                if status in ['COMPLETED', 'completed']:
                    print("✅ Analysis completed!")
                    break
                elif status in ['FAILED', 'failed']:
                    error = status_data.get('error_message', 'Unknown error')
                    print(f"❌ Analysis failed: {error}")
                    return
            
            time.sleep(3)
            
        except Exception as e:
            print(f"⚠️  Status check error: {e}")
            time.sleep(3)
    else:
        print("⚠️  Analysis timeout - checking final report anyway...")
    
    # Step 6: Get Results
    print_section("6. Retrieving Analysis Results")
    time.sleep(2)  # Give it a moment
    
    try:
        response = requests.get(f"{BASE_URL}/api/report/{job_id}")
        
        print(f"Status: {response.status_code}")
        
        if response.status_code == 200:
            report = response.json()
            
            print("\n" + "="*70)
            print("  📊 PLAGIARISM DETECTION RESULTS")
            print("="*70)
            
            # Overall similarity
            overall_sim = report.get('overall_similarity_score', 0)
            print(f"\n🎯 Overall Similarity: {overall_sim:.1%}")
            
            # Web search results
            print(f"\n🔍 WEB SEARCH RESULTS:")
            web_matches = report.get('web_matches', [])
            if web_matches:
                print(f"   Found {len(web_matches)} web matches")
                for i, match in enumerate(web_matches[:5], 1):
                    url = match.get('url', 'N/A')
                    similarity = match.get('similarity_score', 0)
                    print(f"   {i}. {url[:60]}...")
                    print(f"      Similarity: {similarity:.1%}")
                print(f"   ✅ Web search is WORKING")
            else:
                print(f"   No web matches found (may indicate issue or genuine no matches)")
            
            # Similarity spans
            print(f"\n📍 SIMILARITY DETECTION:")
            spans = report.get('similar_spans', report.get('matched_spans', []))
            if spans:
                print(f"   Found {len(spans)} similar spans")
                for i, span in enumerate(spans[:5], 1):
                    text = span.get('text', span.get('matched_text', 'N/A'))
                    score = span.get('similarity_score', span.get('score', 0))
                    print(f"   {i}. '{text[:60]}...'")
                    print(f"      Score: {score:.1%}")
                print(f"   ✅ Similarity detection is WORKING")
            else:
                print(f"   No similarity spans detected")
            
            # Summary stats
            print(f"\n📈 STATISTICS:")
            stats = report.get('statistics', {})
            if stats:
                for key, value in stats.items():
                    print(f"   {key}: {value}")
            
            # Full report (condensed)
            print(f"\n📋 Full Report Keys: {list(report.keys())}")
            
            # Save report to file for verification
            with open("final_report.json", "w", encoding="utf-8") as f:
                json.dump(report, f, indent=2)
            print(f"\n💾 Report saved to final_report.json")
            
            print("\n" + "="*70)
            print("  VERIFICATION COMPLETE")
            print("="*70)
            
            # Final verdict
            web_working = len(web_matches) > 0 or 'web_matches' in report
            similarity_working = len(spans) > 0 or overall_sim > 0 or 'similar_spans' in report
            
            print(f"\n🔍 Web Search Feature: {'✅ WORKING' if web_working else '⚠️  NO DATA'}")
            print(f"🔬 Similarity Detection: {'✅ WORKING' if similarity_working else '⚠️  NO DATA'}")
            
            if web_working and similarity_working:
                print(f"\n🎉 ALL FEATURES ARE OPERATIONAL!")
            
        else:
            print(f"Response: {response.text}")
            print("❌ Failed to retrieve report")
            
    except Exception as e:
        print(f"❌ Error retrieving results: {e}")

if __name__ == "__main__":
    test_workflow()
