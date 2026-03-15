import re
from typing import List, Dict, Any


def extract_observations(text_blocks: List[Dict[str, str]]) -> List[Dict[str, Any]]:
    """Very small heuristic extractor. Scans text blocks for lines containing common keywords and returns observations.

    Each observation: {id, location, text, keywords, severity_guess, source}
    """
    observations = []
    obs_id = 1
    keywords = ['observation', 'finding', 'issue', 'damage', 'anomaly', 'leak', 'hot', 'temperature', 'trip']
    for block in text_blocks:
        path = block.get('path')
        text = block.get('text', '') or ''
        # split into candidate lines
        lines = [ln.strip() for ln in re.split(r'\r?\n', text) if ln.strip()]
        for ln in lines:
            lower = ln.lower()
            if any(k in lower for k in keywords) or re.search(r'\btemp(?:erature)?\b|\b\d{2,3}°?c\b', lower):
                severity = 'medium'
                if any(w in lower for w in ['urgent', 'danger', 'critical', 'fire']):
                    severity = 'high'
                elif any(w in lower for w in ['minor', 'cosmetic', 'low']):
                    severity = 'low'
                observations.append({
                    'id': obs_id,
                    'location': infer_location(ln),
                    'text': ln,
                    'keywords': [k for k in keywords if k in lower],
                    'severity_guess': severity,
                    'source': path,
                })
                obs_id += 1
    return observations


def infer_location(line: str) -> str:
    # very small heuristic: look for patterns like 'Panel A', 'Roof', 'Section 2'
    m = re.search(r'\b(panel\s+\w+|roof|floor\s+\d+|section\s+\d+|bay\s+\d+|room\s+\d+)\b', line, re.IGNORECASE)
    if m:
        return m.group(0)
    # fallback: return empty / unknown
    return 'unspecified'
