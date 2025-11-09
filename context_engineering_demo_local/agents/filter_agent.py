# agents/filter_agent.py
# Placeholder for CrewAI filter agent
# Requires OPENAI_API_KEY in environment to use CrewAI agents

def create_filter_agent():
    """Create filter agent if API key is available"""
    try:
        from crewai import Agent
        filter_agent = Agent(
            name="ContextFilter",
            role="Context Quality Filter",
            goal="Remove irrelevant, noisy, or duplicate chunks and keep only the top evidence that directly answers the query.",
            backstory="You are an expert at analyzing context relevance and filtering out noise to provide only the most pertinent information.",
            verbose=True,
            allow_delegation=False
        )
        return filter_agent
    except Exception as e:
        print(f"CrewAI agent not available (set OPENAI_API_KEY): {e}")
        return None

# Simple fallback filter function
def filter_context(chunks, top_k=6):
    """Fallback filter: remove duplicates and take top K by score"""
    if not chunks:
        return []
    
    # Remove exact duplicates
    seen_texts = set()
    unique_chunks = []
    
    for chunk in chunks:
        # Create a fingerprint using first 150 chars
        fingerprint = chunk.get('text', '')[:150].strip()
        
        if fingerprint and fingerprint not in seen_texts:
            unique_chunks.append(chunk)
            seen_texts.add(fingerprint)
    
    # Sort by score and return top K
    sorted_chunks = sorted(unique_chunks, key=lambda x: x.get('score', 0.0), reverse=True)
    return sorted_chunks[:top_k]
