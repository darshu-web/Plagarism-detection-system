from retrieval.web_search import WebSearcher
import logging

logging.basicConfig(level=logging.INFO)

def test_wiki():
    print("Testing Wikipedia Search...")
    searcher = WebSearcher()
    
    # Test query
    query = "Artificial Intelligence"
    print(f"Querying: {query}")
    
    try:
        results = searcher.search_wikipedia(query)
        print(f"Found {len(results)} results from Wikipedia")
        
        for i, res in enumerate(results, 1):
            print(f"{i}. {res['title']}")
            print(f"   URL: {res['url']}")
            print(f"   Snippet: {res['snippet'][:100]}...")
            
        if len(results) > 0:
            print("\n✅ Wikipedia Search is WORKING")
        else:
            print("\n❌ Wikipedia Search returned NO results")
            
    except Exception as e:
        print(f"\n❌ Error: {e}")

if __name__ == "__main__":
    test_wiki()
