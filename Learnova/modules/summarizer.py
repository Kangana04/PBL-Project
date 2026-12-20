"""
modules/summarizer.py
Notes Summarizer for EduBot.

Provides:
  - extractive_summary()  – selects the most important sentences (no API needed)
  - extract_keywords()    – finds frequent meaningful words
  - api_summary()         – uses OpenAI/Groq if available
"""

import re
import os
from collections import Counter
from dotenv import load_dotenv

load_dotenv()

OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "").strip()
GROQ_API_KEY   = os.getenv("GROQ_API_KEY", "").strip()

# Common English stopwords to filter out from keywords
STOPWORDS = {
    "the","a","an","and","or","but","in","on","at","to","for","of","with",
    "by","from","up","about","into","through","during","is","are","was",
    "were","be","been","being","have","has","had","do","does","did","will",
    "would","could","should","may","might","shall","can","need","it","its",
    "this","that","these","those","i","we","you","he","she","they","our",
    "your","their","my","his","her","which","who","what","when","where",
    "how","all","also","as","if","so","than","then","there","not","no",
    "more","very","just","each","such","only","after","before","between",
    "both","few","most","other","some","same","too","us","any","here",
}


def _sentence_tokenize(text: str) -> list:
    """Split text into sentences."""
    sentences = re.split(r'(?<=[.!?])\s+', text.strip())
    return [s.strip() for s in sentences if len(s.strip()) > 20]


def _word_tokenize(text: str) -> list:
    """Return lowercase words, excluding stopwords and short tokens."""
    words = re.findall(r'\b[a-zA-Z]{3,}\b', text.lower())
    return [w for w in words if w not in STOPWORDS]


def extract_keywords(text: str, top_n: int = 10) -> list:
    """Extract the top_n most frequent meaningful keywords."""
    words = _word_tokenize(text)
    freq = Counter(words)
    return [word for word, _ in freq.most_common(top_n)]


def extractive_summary(text: str, num_sentences: int = 5) -> dict:
    """
    Offline extractive summarizer.
    Returns a dict with:
      - summary (str): bullet-pointed key sentences
      - keywords (list): top keywords
      - key_points (list): selected sentences as a list
    """
    sentences = _sentence_tokenize(text)
    if not sentences:
        return {
            "summary": "No meaningful content found. Please paste more detailed notes.",
            "keywords": [],
            "key_points": [],
        }

    words = _word_tokenize(text)
    freq = Counter(words)

    # Score each sentence by sum of word frequencies
    scored = []
    for sent in sentences:
        sent_words = _word_tokenize(sent)
        score = sum(freq.get(w, 0) for w in sent_words)
        scored.append((score, sent))

    # Pick top sentences (preserve original order)
    top_n = min(num_sentences, len(scored))
    top_indices = sorted(
        sorted(range(len(scored)), key=lambda i: scored[i][0], reverse=True)[:top_n]
    )
    key_points = [sentences[i] for i in top_indices]

    # Format as bullet points
    summary = "\n".join(f"• {s}" for s in key_points)
    keywords = extract_keywords(text, top_n=10)

    return {
        "summary": summary,
        "keywords": keywords,
        "key_points": key_points,
    }


def _openai_summary(text: str) -> str:
    """Generate a summary via OpenAI API."""
    try:
        import openai
        client = openai.OpenAI(api_key=OPENAI_API_KEY)
        prompt = (
            "Summarize the following study notes for a college student. "
            "Provide: 1) A concise summary in 4-6 bullet points, "
            "2) Key concepts in bold, 3) Important keywords list.\n\n"
            f"NOTES:\n{text[:3000]}"
        )
        resp = client.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
            temperature=0.5,
        )
        return resp.choices[0].message.content.strip()
    except Exception as e:
        return None


def _groq_summary(text: str) -> str:
    """Generate a summary via Groq API."""
    try:
        from groq import Groq
        client = Groq(api_key=GROQ_API_KEY)
        prompt = (
            "Summarize the following study notes for a college student. "
            "Provide: 1) A concise summary in 4-6 bullet points, "
            "2) Key concepts in bold, 3) Important keywords list.\n\n"
            f"NOTES:\n{text[:3000]}"
        )
        resp = client.chat.completions.create(
            model="llama3-8b-8192",
            messages=[{"role": "user", "content": prompt}],
            max_tokens=600,
            temperature=0.5,
        )
        return resp.choices[0].message.content.strip()
    except Exception:
        return None


def summarize(text: str, num_sentences: int = 5) -> dict:
    """
    Main summarizer entry point.
    Returns:
      - mode: 'api' or 'offline'
      - summary: formatted string
      - keywords: list of strings
      - key_points: list of strings
      - api_text: raw API response (if available)
    """
    text = text.strip()
    if not text:
        return {
            "mode": "offline",
            "summary": "Please paste your study notes above.",
            "keywords": [],
            "key_points": [],
            "api_text": None,
        }

    # Try API first
    api_text = None
    if OPENAI_API_KEY:
        api_text = _openai_summary(text)
    elif GROQ_API_KEY:
        api_text = _groq_summary(text)

    # Always run offline extractor for keywords and key_points
    offline = extractive_summary(text, num_sentences)

    return {
        "mode": "api" if api_text else "offline",
        "summary": api_text if api_text else offline["summary"],
        "keywords": offline["keywords"],
        "key_points": offline["key_points"],
        "api_text": api_text,
    }


def format_download_text(result: dict, original_notes: str) -> str:
    """Format the full summary result as plain text for download."""
    lines = [
        "=" * 60,
        "EduBot – Notes Summary",
        "=" * 60,
        "",
        "SUMMARY",
        "-------",
        result["summary"],
        "",
        "KEY POINTS",
        "----------",
    ]
    for i, pt in enumerate(result["key_points"], 1):
        lines.append(f"{i}. {pt}")

    lines += [
        "",
        "KEYWORDS",
        "--------",
        ", ".join(result["keywords"]),
        "",
        "ORIGINAL NOTES (truncated to 500 chars)",
        "----------------------------------------",
        original_notes[:500] + ("..." if len(original_notes) > 500 else ""),
        "",
        "Generated by EduBot AI Study Assistant",
    ]
    return "\n".join(lines)
