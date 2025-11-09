# agents/synth_agent.py
# Placeholder for CrewAI synthesis agent
# Requires OPENAI_API_KEY in environment to use CrewAI agents

def create_synth_agent():
    """Create synthesis agent if API key is available"""
    try:
        from crewai import Agent
        synth_agent = Agent(
            name="Synthesizer",
            role="Answer Synthesizer",
            goal="Write a concise, accurate answer with proper citations from the provided context.",
            backstory="You are an expert at synthesizing information from multiple sources and creating clear, well-cited answers.",
            verbose=True,
            allow_delegation=False
        )
        return synth_agent
    except Exception as e:
        print(f"CrewAI agent not available (set OPENAI_API_KEY): {e}")
        return None

# Simple fallback synthesis function
def synthesize_answer(query, context_chunks):
    """Fallback synthesis: create answer from context"""
    if not context_chunks:
        return f"""I don't have any indexed documents to answer your question about "{query}".

**To get started:**
1. Make sure Milvus is running: `docker-compose up -d`
2. Click "[REBUILD] Rebuild Index" to index your documents
3. Wait for indexing to complete
4. Try your query again

**Without Milvus:**
The system requires Milvus vector database for semantic search. If you can't run Milvus, the documents are available in `data/docs/` for manual review."""
    
    # Remove duplicates based on source and text similarity
    unique_chunks = []
    seen_texts = set()
    for chunk in context_chunks:
        # Use first 100 chars as fingerprint to detect duplicates
        fingerprint = chunk['text'][:100].strip()
        if fingerprint not in seen_texts:
            unique_chunks.append(chunk)
            seen_texts.add(fingerprint)
    
    # Extract key information from chunks
    all_text = " ".join([c['text'] for c in unique_chunks])
    
    # Group chunks by source
    sources_grouped = {}
    for chunk in unique_chunks:
        src = chunk['source']
        if src not in sources_grouped:
            sources_grouped[src] = []
        sources_grouped[src].append(chunk['text'])
    
    # Create formatted answer
    answer_parts = [f"## {query}\n"]
    
    # Add synthesized content from each source
    for source, texts in sources_grouped.items():
        combined_text = " ".join(texts)
        # Extract the most relevant sentences (up to 300 chars per source)
        preview = combined_text[:300].strip()
        if len(combined_text) > 300:
            preview += "..."
        answer_parts.append(f"\n**From {source}:**\n{preview}\n")
    
    # Add summary
    answer_parts.append(f"\n---\n\n**Summary:** Found {len(unique_chunks)} relevant passages from {len(sources_grouped)} source(s) related to your query about \"{query}\". The information above combines context from your indexed documents.")
    
    return "\n".join(answer_parts)
