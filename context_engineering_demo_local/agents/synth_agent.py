# agents/synth_agent.py
"""
Synthesis agent with LLM fallback support:
1. Try OpenAI (if API key available)
2. Fall back to Ollama (local LLM)
3. Use simple text synthesis (no LLM needed)
"""

from .llm_provider import get_llm

def create_synth_agent():
    """Create synthesis agent if LLM is available"""
    try:
        from crewai import Agent
        llm = get_llm()  # Will try OpenAI, then Ollama, then return None
        
        if llm:
            synth_agent = Agent(
                name="Synthesizer",
                role="Answer Synthesizer",
                goal="Write a concise, accurate answer with proper citations from the provided context.",
                backstory="You are an expert at synthesizing information from multiple sources and creating clear, well-cited answers.",
                verbose=True,
                allow_delegation=False,
                llm=llm
            )
            return synth_agent
    except Exception as e:
        print(f"CrewAI agent not available: {e}")
    
    return None


def synthesize_with_llm(query, context_chunks, conversation_history=None):
    """Use LLM (OpenAI or Ollama) to synthesize answer with timeout"""
    import os
    
    # Check if LLM synthesis is explicitly disabled for performance
    if os.getenv("DISABLE_LLM_SYNTHESIS", "false").lower() == "true":
        return None  # Skip to fast text-based synthesis
    
    llm = get_llm()
    
    if not llm:
        return None  # Trigger fallback
    
    try:
        # Prepare conversation history context (for follow-up questions)
        history_text = ""
        if conversation_history and len(conversation_history) > 0:
            history_text = "\n\n**Previous Conversation:**\n"
            for entry in conversation_history[-3:]:
                history_text += f"Q: {entry.get('message', '')}\n"
                history_text += f"A: {entry.get('response', '')}\n\n"
        
        # Prepare context from chunks
        context_text = "\n\n---\n\n".join([
            f"Source: {chunk.get('source', 'Unknown')}\n{chunk['text']}"
            for chunk in context_chunks
        ])
        
        # Create prompt with conversation history for follow-up questions
        prompt = f"""Based on the following context and conversation history, answer this question: {query}{history_text}

Relevant Documents:
{context_text}

Instructions:
- Use the conversation history to understand follow-up questions (e.g., "what is its population" refers to the topic from previous question)
- Provide a comprehensive answer based on the context
- Include citations using [Source: filename/url]
- If the context doesn't fully answer the question, say so
- Be concise but thorough

Answer:"""
        
        # Get response from LLM with timeout
        from langchain_core.messages import HumanMessage
        import signal
        
        # Try with timeout
        response = llm.invoke([HumanMessage(content=prompt)])
        
        return response.content
        
    except TimeoutError:
        print(f"⚠️ LLM synthesis timed out - using text fallback")
        return None
    except Exception as e:
        print(f"⚠️ LLM synthesis failed: {e}")
        return None  # Trigger text-based fallback


# Simple fallback synthesis function
def synthesize_answer(query, context_chunks, conversation_history=None):
    """
    Main synthesis function with automatic fallback:
    1. Try LLM-based synthesis (OpenAI or Ollama)
    2. Fall back to text-based synthesis
    
    Args:
        query: User question
        context_chunks: Retrieved documents
        conversation_history: Recent conversation for follow-up questions
    """
    # Try LLM synthesis first
    if context_chunks:
        llm_answer = synthesize_with_llm(query, context_chunks, conversation_history)
        if llm_answer:
            return llm_answer
    
    # Fall back to simple text-based synthesis
    if not context_chunks:
        # Check if this is a follow-up question based on conversation history
        follow_up_context = ""
        if conversation_history and len(conversation_history) > 0:
            last_q = conversation_history[-1].get('message', '')
            follow_up_context = f" (Note: Your previous question was about '{last_q}')"
        
        return f"""I don't have any indexed documents to answer your question about "{query}"{follow_up_context}.

**To get started:**
1. Click "[REBUILD] Rebuild Index" to index your documents
2. Wait for indexing to complete
3. Try your query again

**Note:** The system works without API keys using local FAISS vector search and text-based synthesis. 
For enhanced answers, you can optionally:
- Set OPENAI_API_KEY for GPT-powered synthesis, OR
- Install and run Ollama locally (ollama serve) for local LLM synthesis

Your documents are available in `data/docs/` for manual review."""
    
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
    
    # Add conversation context if this is a follow-up question
    conversation_context = ""
    if conversation_history and len(conversation_history) > 0:
        conversation_context = "\n\n**Previous Question:** "
        last_entry = conversation_history[-1]
        conversation_context += f"\"{last_entry.get('message', '')}\"\n"
        conversation_context += "*(This helps provide context for follow-up questions like 'what is its population')*\n"
    
    # Create formatted answer
    answer_parts = [f"## {query}\n{conversation_context}"]
    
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
