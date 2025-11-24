"""
Query Expansion for Follow-up Questions
Resolves pronouns and references based on conversation history
"""

import re


def expand_query(query: str, conversation_history: list) -> str:
    """
    Expand follow-up queries by resolving pronouns and references.
    
    Examples:
        - "what is its population?" + history("Delhi") → "what is Delhi's population?"
        - "tell me more about it" + history("machine learning") → "tell me more about machine learning"
    
    Args:
        query: Current user query
        conversation_history: List of {message, response} dicts
    
    Returns:
        Expanded query with pronouns resolved
    """
    if not conversation_history or len(conversation_history) == 0:
        return query
    
    # Get last question and extract main topic
    last_entry = conversation_history[-1]
    last_question = last_entry.get('message', '').lower()
    last_response = last_entry.get('response', '')
    
    # Extract topic from last question
    topic = extract_topic(last_question, last_response)
    
    if not topic:
        return query
    
    # Check if current query is a follow-up (contains pronouns/references)
    query_lower = query.lower()
    
    # Patterns that indicate follow-up questions
    follow_up_patterns = [
        r'\bits\b',           # "its population"
        r'\bthat\b',          # "that city"
        r'\bthis\b',          # "this topic"
        r'\bthe same\b',      # "the same thing"
        r'\bthere\b',         # "there"
        r'\bthey\b',          # "they"
        r'\bthem\b',          # "them"
        r'\bhe\b',            # "he"
        r'\bshe\b',           # "she"
    ]
    
    is_follow_up = any(re.search(pattern, query_lower) for pattern in follow_up_patterns)
    
    # Also check for questions that start with common follow-up words
    follow_up_starters = [
        'what about',
        'how about',
        'tell me more',
        'what else',
        'and',
        'also',
    ]
    
    is_follow_up = is_follow_up or any(query_lower.startswith(starter) for starter in follow_up_starters)
    
    if not is_follow_up:
        return query
    
    # Expand the query by resolving pronouns
    expanded = query
    
    # Special case: "tell me more" should add topic context
    if any(query_lower.startswith(phrase) for phrase in ['tell me more', 'what else', 'more about']):
        if topic not in expanded.lower():
            expanded = f"{expanded} about {topic}"
    else:
        # Replace pronouns with the topic
        replacements = {
            r'\bits\b': topic + "'s",
            r'\bthat\b': topic,
            r'\bthis\b': topic,
            r'\bthere\b': topic,
            r'\bthe same\b': topic,
            r'\bit\b': topic,
        }
        
        for pattern, replacement in replacements.items():
            expanded = re.sub(pattern, replacement, expanded, flags=re.IGNORECASE)
    
    # If query is very short (< 20 chars) and still vague, add topic context
    if len(expanded) < 20 and topic not in expanded.lower():
        expanded = f"{expanded} about {topic}"
    
    return expanded


def extract_topic(question: str, response: str) -> str:
    """
    Extract the main topic from a question or response.
    
    Examples:
        - "what is the capital of India?" → "India"
        - "what is machine learning?" → "machine learning"
        - "what is the population of Tokyo?" → "Tokyo"
    
    Args:
        question: User's question
        response: System's response
    
    Returns:
        Main topic as string, or empty string if not found
    """
    question_lower = question.lower()
    
    # Pattern 1: "capital of X", "population of X", "area of X"
    match = re.search(r'(?:capital|population|area|size|history|location) of ([^?]+)', question_lower)
    if match:
        topic = match.group(1).strip()
        # Clean up trailing words
        topic = re.sub(r'\s+(?:is|was|are|were).*', '', topic).strip()
        if topic:
            return topic.title()
    
    # Pattern 2: "what is X?" or "what is the X?"
    match = re.search(r'what (?:is|are) (?:the |a )?([^?]+)', question_lower)
    if match:
        topic = match.group(1).strip()
        # Remove prepositions at the end
        topic = re.sub(r'\s+(?:of|in|about|for|with|on|at).*', '', topic).strip()
        if topic and len(topic) > 2:
            return topic
    
    # Pattern 3: "tell me about X" or "explain X"
    match = re.search(r'(?:about|explain|describe) ([^?]+)', question_lower)
    if match:
        return match.group(1).strip()
    
    # Pattern 4: Extract capitalized words from response (likely entities)
    # Look for capitalized words in first 200 chars of response
    response_preview = response[:200]
    capitalized = re.findall(r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)\b', response_preview)
    
    # Filter out common words
    common_words = {'The', 'It', 'This', 'That', 'These', 'Those', 'Source', 'Based'}
    capitalized = [c for c in capitalized if c not in common_words]
    
    if capitalized:
        # Return the most common capitalized word/phrase
        from collections import Counter
        most_common = Counter(capitalized).most_common(1)
        if most_common:
            return most_common[0][0]
    
    return ""


# Example usage and testing
if __name__ == "__main__":
    print("=" * 60)
    print("  QUERY EXPANSION DEMONSTRATION")
    print("=" * 60)
    print()
    
    # Test case 1: Capital of India → its population
    history1 = [
        {
            "message": "what is the capital of India?",
            "response": "The capital of India is New Delhi. Delhi has been the capital since 1911..."
        }
    ]
    
    query1 = "what is its population?"
    expanded1 = expand_query(query1, history1)
    print("Test 1: Follow-up about population")
    print(f"  Previous: {history1[0]['message']}")
    print(f"  Current:  {query1}")
    print(f"  Expanded: {expanded1}")
    print(f"  ✅ {'India' in expanded1 or 'Delhi' in expanded1}")
    print()
    
    # Test case 2: Machine learning → tell me more
    history2 = [
        {
            "message": "what is machine learning?",
            "response": "Machine learning is a subset of artificial intelligence..."
        }
    ]
    
    query2 = "tell me more about it"
    expanded2 = expand_query(query2, history2)
    print("Test 2: Tell me more follow-up")
    print(f"  Previous: {history2[0]['message']}")
    print(f"  Current:  {query2}")
    print(f"  Expanded: {expanded2}")
    print(f"  ✅ {'machine learning' in expanded2.lower()}")
    print()
    
    # Test case 3: Non-follow-up (should not expand)
    history3 = [
        {
            "message": "what is Python?",
            "response": "Python is a programming language..."
        }
    ]
    
    query3 = "what is machine learning?"
    expanded3 = expand_query(query3, history3)
    print("Test 3: New topic (no expansion)")
    print(f"  Previous: {history3[0]['message']}")
    print(f"  Current:  {query3}")
    print(f"  Expanded: {expanded3}")
    print(f"  ✅ {expanded3 == query3}")
    print()
    
    # Test case 4: Multiple follow-ups
    history4 = [
        {
            "message": "what is the population of Tokyo?",
            "response": "Tokyo has a population of approximately 14 million..."
        }
    ]
    
    query4 = "what about its area?"
    expanded4 = expand_query(query4, history4)
    print("Test 4: Follow-up with 'what about'")
    print(f"  Previous: {history4[0]['message']}")
    print(f"  Current:  {query4}")
    print(f"  Expanded: {expanded4}")
    print(f"  ✅ {'Tokyo' in expanded4}")
    print()
    
    print("=" * 60)
    print("✅ Query expansion demonstration complete!")
    print("=" * 60)
