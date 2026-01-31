#!/usr/bin/env python3
"""Fix stylometric score calculation in tasks.py"""

with open('backend/workers/tasks.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Define the old and new code
old_code = """              # D. Stylometric (Comparison)
              # Use the intrinsic consistency score
              # Low consistency (high score here) indicates potential plagiarism
              stylo_score = 1.0 - stylometric_consistency"""

new_code = """              # D. Stylometric (Comparison with candidate)
              # Only use stylometric analysis if there are significant matches
              # This helps detect patch-writing from multiple sources
              if lex_score > 0.15 or sem_score > 0.4:
                  # Only apply stylometric penalty if there are actual matches
                  stylo_score = 1.0 - stylometric_consistency
              else:
                  # No significant matches, don't penalize for writing style inconsistency
                  stylo_score = 0.0"""

# Replace
if old_code in content:
    content = content.replace(old_code, new_code)
    print("SUCCESS: Found and replaced stylometric score logic")
else:
    print("ERROR: Could not find exact match for old code")
    print("Searching for partial match...")
    if "stylo_score = 1.0 - stylometric_consistency" in content:
        print("Found the line, but surrounding context doesn't match")
    else:
        print("Could not find the line at all")

# Write back
with open('backend/workers/tasks.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("File written successfully")
