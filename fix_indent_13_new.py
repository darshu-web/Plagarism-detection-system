
# Final fix for tasks.py
# We know line 389 ends with spaces + ')' and has 13 spaces indent
# We want to replace matching logic from lines 392 to 424.

# Base indentation: 13 spaces
base_indent = " " * 13

# Level 2 (inside if/for): 17 spaces
nested_indent = " " * 17

# Level 3: 21 spaces
deep_indent = " " * 21

block_to_insert = [
    f"{base_indent}# STEP 5: Convert to Word Indices for Global Scoring\n",
    f"{base_indent}# Map the character spans to word indices\n",
    f"{base_indent}for span in matching_spans:\n",
    f"{nested_indent}w_start, w_end = map_char_span_to_word_indices(\n",
    f"{deep_indent}span['query_start'], \n",
    f"{deep_indent}span['query_end'], \n",
    f"{deep_indent}doc_word_tokens\n",
    f"{nested_indent})\n",
    f"{nested_indent}if w_end > w_start:\n",
    f"{deep_indent}all_word_matches.append({{\n",
    f"{deep_indent}    'start_word_index': w_start,\n",
    f"{deep_indent}    'end_word_index': w_end,\n",
    f"{deep_indent}    'source_url': cand_url\n",
    f"{deep_indent}}})\n",
    "\n",
    f"{base_indent}# Lower threshold since we're using proper span matching\n",
    f"{base_indent}if final_score > 0.05 or len(matching_spans) > 0:\n",
    f"{nested_indent}matches.append({{\n",
    f"{deep_indent}'source_url': cand_url,\n",
    f"{deep_indent}'source_title': candidate.get('title', 'Unknown'),\n",
    f"{deep_indent}'lexical_score': lex_score,\n",
    f"{deep_indent}'semantic_score': sem_score,\n",
    f"{deep_indent}'stylometric_score': stylo_score,\n",
    f"{deep_indent}'kg_score': kg_score,\n",
    f"{deep_indent}'citation_score': cite_score,\n",
    f"{deep_indent}'span_score': final_score * 100,\n",
    f"{deep_indent}'match_type': 'semantic',\n",
    f"{deep_indent}'source_snippet': cand_text[:300],\n",
    f"{deep_indent}'matched_spans_count': len(matching_spans),\n",
    f"{deep_indent}'document_coverage': doc_coverage * 100\n",
    f"{nested_indent}}})\n"
]

file_path = 'backend/workers/tasks.py'
with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Determine where to replace
# We want to start after line 389 (which is the closing parenthesis of scorer.compute_span_score)
start_repl = 390

# We want to replace until we hit "matches.sort"
end_repl = -1
for i, line in enumerate(lines):
    if "matches.sort" in line:
        end_repl = i
        break

if end_repl != -1:
    print(f"Replacing lines {start_repl+1} to {end_repl} with cleaned block")
    lines[start_repl:end_repl] = block_to_insert
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print("Code replaced successfully.")
else:
    print("Could not find matches.sort")
