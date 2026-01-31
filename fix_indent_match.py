
# Script to fix tasks.py indentation and deduplication
# We know base indentation for the loop is 13 spaces
# So inside the loop:
# Level 1: 13 spaces
# Level 2 (inside if/for): 17 spaces
# Level 3: 21 spaces

block_to_insert = [
    "\n",
    # STEP 5: Convert to Word Indices
    f"{' '*14}# STEP 5: Convert to Word Indices for Global Scoring\n",
    f"{' '*14}# Map the character spans to word indices\n",
    f"{' '*14}for span in matching_spans:\n",
    f"{' '*18}w_start, w_end = map_char_span_to_word_indices(\n",
    f"{' '*22}span['query_start'], \n",
    f"{' '*22}span['query_end'], \n",
    f"{' '*22}doc_word_tokens\n",
    f"{' '*18})\n",
    f"{' '*18}if w_end > w_start:\n",
    f"{' '*22}all_word_matches.append({{\n",
    f"{' '*26}'start_word_index': w_start,\n",
    f"{' '*26}'end_word_index': w_end,\n",
    f"{' '*26}'source_url': cand_url\n",
    f"{' '*22}}})\n",
    "\n",
    # Matching block addition
    f"{' '*14}# Lower threshold since we're using proper span matching\n",
    f"{' '*14}if final_score > 0.05 or len(matching_spans) > 0:\n",
    f"{' '*18}matches.append({{\n",
    f"{' '*22}'source_url': cand_url,\n",
    f"{' '*22}'source_title': candidate.get('title', 'Unknown'),\n",
    f"{' '*22}'lexical_score': lex_score,\n",
    f"{' '*22}'semantic_score': sem_score,\n",
    f"{' '*22}'stylometric_score': stylo_score,\n",
    f"{' '*22}'kg_score': kg_score,\n",
    f"{' '*22}'citation_score': cite_score,\n",
    f"{' '*22}'span_score': final_score * 100,\n",
    f"{' '*22}'match_type': 'semantic',\n",
    f"{' '*22}'source_snippet': cand_text[:300],\n",
    f"{' '*22}'matched_spans_count': len(matching_spans),\n",
    f"{' '*22}'document_coverage': doc_coverage * 100\n",
    f"{' '*18}}})\n"
]

file_path = 'backend/workers/tasks.py'
with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find where to check/replace
# Original 'scorer.compute_span_score' ends at line 389 (0-indexed 388)
# We want to replace everything from line 390 down to line 423 (0-indexed 389 to 422)
# But earlier I saw duplicates. 
# Let's verify start anchor: 
# Line 390 (index 389) starts with spaces then ')'
# So we insert AFTER index 389.

start_idx = 389 
end_idx = 423  # This covers the bad block

# Extra safety: check if we see "matches.sort" which is supposed to be AFTER this block (line 425)
# Find it
sort_line_idx = -1
for i, line in enumerate(lines):
    if "matches.sort" in line:
        sort_line_idx = i
        break
        
print(f"Sort line index: {sort_line_idx}")

if sort_line_idx != -1:
    # Use sort_line_idx as the definitive end point
    # We replace from start_idx+1 to sort_line_idx
    
    # Wait, check line 389
    if ')' in lines[389]:
        print("Found closing parenthesis at 389")
        replace_start = 390 # Start replacing from line 391
        replace_end = sort_line_idx 
        
        print(f"Replacing lines {replace_start+1} to {replace_end}")
        lines[replace_start:replace_end] = block_to_insert
        
        with open(file_path, 'w', encoding='utf-8') as f:
            f.writelines(lines)
        print("Fixed indentation and removed duplication.")
    else:
        print(f"Line 389 is: {repr(lines[389])}")
