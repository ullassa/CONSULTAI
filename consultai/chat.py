# consultai/chat.py
import re
from typing import List, Tuple
from .api_client import APIClient

# retrieved: list of (passage, passage_score, best_sentence, sentence_score)
# Example item: ("...text...", 0.24, "It was originally developed by James Gosling ...", 0.21)

_EXTRACT_PATTERNS = [
    re.compile(r"\b(?:originally\s+)?developed\s+by\s+([A-Z][A-Za-z\.\s'-]+?)(?:,|\s+at|\s+in|\s+was|\.$)", re.I),
    re.compile(r"\bcreated\s+by\s+([A-Z][A-Za-z\.\s'-]+?)(?:,|\s+at|\s+in|\s+was|\.$)", re.I),
    re.compile(r"\bdesigned\s+by\s+([A-Z][A-Za-z\.\s'-]+?)(?:,|\s+at|\s+in|\s+was|\.$)", re.I),
    re.compile(r"\bby\s+([A-Z][A-Za-z\.\s'-]+?)\s+at\s+([A-Z][A-Za-z\.\s'-]+)", re.I),  # "by X at Y"
]

def _short_source_snippet(passage: str, length: int = 140) -> str:
    s = passage.replace("\n", " ").strip()
    return (s[:length].rstrip() + "...") if len(s) > length else s

def _snippet_answer_from_contexts(contexts: List[Tuple[str, float, str, float]]) -> str:
    """Build a clean deduped snippet list if concise extraction fails."""
    lines = ["Based on your documents (focused excerpts):\n"]
    for idx, (passage, pscore, best_sent, sscore) in enumerate(contexts, start=1):
        lines.append(f"{idx}. (passage={pscore:.3f}, sentence={sscore:.3f}) — {best_sent}")
        lines.append(f"   [source] {_short_source_snippet(passage)}")
    return "\n".join(lines)

def _attempt_extract_factual_answer(contexts: List[Tuple[str, float, str, float]]):
    """
    Try to find a short factual answer like 'James Gosling' using regex heuristics.
    Returns (answer_text, citation_index) or (None, None).
    """
    # Prioritize contexts by sentence_score (descending), then passage_score.
    sorted_ctx = sorted(contexts, key=lambda t: (t[3], t[1]), reverse=True)

    # search for patterns in best_sentence first, then in passage if needed
    for idx, (passage, pscore, best_sent, sscore) in enumerate(sorted_ctx):
        text_candidates = [best_sent, passage]
        for text in text_candidates:
            if not text:
                continue
            # pattern-based extraction
            for pat in _EXTRACT_PATTERNS:
                m = pat.search(text)
                if m:
                    # build concise answer
                    groups = m.groups()
                    # cases: single group -> name only; two groups -> name + org
                    if len(groups) == 1 and groups[0]:
                        name = groups[0].strip()
                        # try to capture year if present nearby in passage
                        year_match = re.search(r"(19|20)\d{2}", passage)
                        year = f", {year_match.group(0)}" if year_match else ""
                        answer = f"{name}{year}"
                        return answer, idx  # idx is index in sorted list (0-based)
                    elif len(groups) >= 2 and groups[0]:
                        name = groups[0].strip()
                        org = groups[1].strip() if groups[1] else ""
                        year_match = re.search(r"(19|20)\d{2}", passage)
                        year = f", {year_match.group(0)}" if year_match else ""
                        answer = f"{name} (at {org}){year}"
                        return answer, idx
    return None, None

def _should_use_factual_extraction(query: str) -> bool:
    """Determine if query needs factual extraction vs detailed explanation"""
    factual_keywords = ['who', 'when', 'where', 'developed by', 'created by', 'designed by', 
                       'invented', 'founder', 'author', 'year', 'date']
    explanatory_keywords = ['features', 'benefits', 'advantages', 'characteristics', 'properties',
                           'capabilities', 'what is', 'how does', 'explain', 'describe', 'detailed',
                           'overview', 'summary', 'list', 'examples', 'characters', 'content',
                           'about', 'pdf', 'document']
    
    query_lower = query.lower()
    
    # Check for explanatory intent first (these need detailed answers)
    for keyword in explanatory_keywords:
        if keyword in query_lower:
            return False
    
    # Then check for factual intent
    for keyword in factual_keywords:
        if keyword in query_lower:
            return True
    
    # Default to detailed explanation for ambiguous queries
    return False

def compose_answer(query: str, retrieved: List[Tuple[str, float, str, float]]) -> str:
    """
    Hybrid approach:
    1) If PDF has relevant content (good scores): use PDF-based answer
    2) If PDF content is poor/missing: use free API for general knowledge
    3) Combine both when appropriate
    """
    
    # Check if we have good PDF content
    has_good_content = False
    if retrieved:
        # Check if any passage has decent scores
        best_passage_score = max(r[1] for r in retrieved)
        best_sentence_score = max(r[3] for r in retrieved if r[3])
        
        # Consider content "good" if we have decent scores
        has_good_content = (best_passage_score > 0.1 or best_sentence_score > 0.1)
    
    # If we have good PDF content, use the original logic
    if has_good_content:
        contexts = retrieved
        use_factual = _should_use_factual_extraction(query)
        
        if use_factual:
            answer, idx_in_sorted = _attempt_extract_factual_answer(contexts)
            if answer:
                sorted_ctx = sorted(contexts, key=lambda t: (t[3], t[1]), reverse=True)
                chosen = sorted_ctx[idx_in_sorted]
                passage, pscore, best_sent, sscore = chosen
                src = _short_source_snippet(passage, length=180)
                return f"{answer}\n\nSource (snippet): {src}\n\n(If you want more detail, expand supporting passages.)"
        
        # Return comprehensive answer from PDF
        pdf_answer = _create_comprehensive_answer(contexts, query)
        
        # If PDF answer is too short, supplement with API
        if len(pdf_answer.split()) < 10:
            api_client = APIClient()
            api_response = api_client.get_fallback_response(
                f"Please provide a brief answer to: {query}"
            )
            return f"**From your document:**\n{pdf_answer}\n\n**Additional context:**\n{api_response}"
        
        return pdf_answer
    
    # No good PDF content - use API for general knowledge
    else:
        api_client = APIClient()
        
        # Create context-aware prompt
        context_info = ""
        if retrieved:
            # Even if scores are low, include some context
            best_passages = sorted(retrieved, key=lambda t: t[1], reverse=True)[:2]
            context_info = f"\n\nContext from uploaded document (may be related):\n"
            for i, (passage, _, _, _) in enumerate(best_passages, 1):
                snippet = _short_source_snippet(passage, 100)
                context_info += f"{i}. {snippet}\n"
        
        prompt = f"""Question: {query}
        
Please provide a clear, helpful answer. {context_info}

If the question is about specific content in a document that I don't have access to, please mention that."""
        
        api_response = api_client.get_fallback_response(prompt)
        
        # Add note about document context if available
        if context_info:
            return f"{api_response}\n\n*Note: I also found some potentially related content in your uploaded document - check the 'Supporting passages' section below.*"
        else:
            return f"{api_response}\n\n*This answer is from general knowledge. Upload relevant documents for more specific information.*"

def _create_comprehensive_answer(contexts: List[Tuple[str, float, str, float]], query: str) -> str:
    """Create a comprehensive answer by combining information from multiple passages"""
    if not contexts:
        return "No relevant information found."
    
    # Sort by best scores
    sorted_contexts = sorted(contexts, key=lambda t: (t[3], t[1]), reverse=True)
    
    answer_lines = []
    seen_content = set()
    
    # Check query type for appropriate formatting
    query_lower = query.lower()
    is_features_query = any(word in query_lower for word in ['features', 'characteristics', 'properties', 'benefits', 'advantages'])
    is_overview_query = any(word in query_lower for word in ['overview', 'describe', 'pdf', 'document', 'about', 'content'])
    
    if is_overview_query:
        answer_lines.append("Here's what I found in your document:\n")
    elif is_features_query:
        answer_lines.append("Based on your document, here are the key details:\n")
    else:
        answer_lines.append("Here's what I found in your documents:\n")
    
    # For overview queries, be more inclusive of content
    max_items = 7 if is_overview_query else 5
    
    # Collect the best sentences, avoiding duplicates
    for idx, (passage, pscore, best_sent, sscore) in enumerate(sorted_contexts[:max_items]):
        if not best_sent:
            continue
            
        # Simple deduplication
        content_key = best_sent.lower().strip()[:100]
        if content_key in seen_content:
            continue
        seen_content.add(content_key)
        
        # Clean up the sentence
        clean_sentence = best_sent.strip()
        if not clean_sentence.endswith('.'):
            clean_sentence += '.'
            
        answer_lines.append(f"• {clean_sentence}")
        
        # For overview queries, include more context
        if is_overview_query and (sscore > 0.2 or pscore > 0.15):
            # Look for additional relevant sentences in the same passage
            sentences = passage.split('.')
            added_context = 0
            for sent in sentences:
                sent = sent.strip()
                if (len(sent) > 30 and sent.lower() not in content_key and 
                    sent not in clean_sentence and added_context < 2):
                    answer_lines.append(f"  - {sent}.")
                    added_context += 1
        elif sscore > 0.3 and pscore > 0.2:
            # Look for additional relevant sentences in the same passage
            sentences = passage.split('.')
            for sent in sentences:
                sent = sent.strip()
                if len(sent) > 30 and sent.lower() not in content_key and any(word in sent.lower() for word in ['feature', 'advantage', 'benefit', 'characteristic', 'property']):
                    if sent not in clean_sentence:
                        answer_lines.append(f"  - {sent}.")
                        break
    
    if len(answer_lines) == 1:  # Only had the header
        return _snippet_answer_from_contexts(sorted_contexts[:3])
    
    # Add source reference
    answer_lines.append(f"\n*Based on {len([c for c in contexts if c[2]])} relevant passages from your document(s).*")
    
    return "\n".join(answer_lines)
