"""Test improved Wikipedia search with diverse queries."""

from jarvis import search_wikipedia

test_queries = [
    # Famous people
    ("Lionel Messi", "footballer"),
    ("Albert Einstein", "scientist"),
    ("Cristiano Ronaldo", "footballer"),
    ("Taylor Swift", "singer"),
    ("Elon Musk", "entrepreneur"),
    
    # Topics
    ("Machine Learning", "technology"),
    ("Quantum Physics", "science"),
    ("Ancient Egypt", "history"),
    ("Climate Change", "environment"),
    ("Artificial Intelligence", "technology"),
    
    # Conversational queries
    ("Tell me about Marie Curie", "scientist"),
    ("Who is Napoleon", "history"),
    ("What is Python", "programming"),
]

print("\n" + "="*70)
print("WIKIPEDIA SEARCH QUALITY TEST")
print("="*70)

passed = 0
failed = 0

for query, expected_category in test_queries:
    print(f"\n📝 Query: '{query}'")
    result = search_wikipedia(query)
    
    # Check if result is meaningful
    is_good = len(result) > 60 and "could not fetch" not in result.lower()
    
    if is_good:
        print(f"✓ PASS - Got quality answer")
        print(f"  Length: {len(result)} chars")
        print(f"  Preview: {result[:100]}...")
        passed += 1
    else:
        print(f"✗ FAIL - Poor result")
        print(f"  Result: {result[:100]}")
        failed += 1

print("\n" + "="*70)
print(f"RESULTS: {passed} passed, {failed} failed ({100*passed//(passed+failed)}% success)")
print("="*70 + "\n")
