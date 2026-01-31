import re

def tokenize_with_spans(text):
    """
    Splits text into words and returns a list of dictionaries.
    Each dict contains: {'word': str, 'start': int, 'end': int}
    """
    words = []
    # Simple regex for word boundaries
    for match in re.finditer(r'\b\w+\b', text):
        words.append({
            'word': match.group(),
            'start': match.start(),
            'end': match.end()
        })
    return words

def map_char_span_to_word_indices(char_start, char_end, word_tokens):
    """
    Maps a character span (start, end) to a range of word indices (start_word, end_word).
    Returns (start_word_index, end_word_index)
    """
    start_word_idx = None
    end_word_idx = None
    
    # Bisect or simple iteration would work. Since docs aren't massive, iteration is okay for now.
    # A word is "matched" if it significantly overlaps with the char span.
    
    for i, token in enumerate(word_tokens):
        # Check for overlap
        if token['end'] > char_start and token['start'] < char_end:
            if start_word_idx is None:
                start_word_idx = i
            end_word_idx = i + 1 # exclusive end
            
    if start_word_idx is None:
        return 0, 0
        
    return start_word_idx, end_word_idx
