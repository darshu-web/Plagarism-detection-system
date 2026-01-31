#!/usr/bin/env python3
"""Fix indentation in tasks.py - final version"""
import re

with open('backend/workers/tasks.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Pattern to find the corrupted stylometric section
# It has extra newlines and wrong indentation

# Just replace the exact buggy pattern with the correct one
buggy_pattern = r"""               # D\. Stylometric \(Comparison with candidate\)[\s\S]{0,200}stylo_score = 0\.0"""

# The correct replacement (with proper 14-space indentation)
correct_code = """              # D. Stylometric (Comparison with candidate)
              # Only use stylometric analysis if there are significant matches
              # This helps detect patch-writing from multiple sources
              if lex_score > 0.15 or sem_score > 0.4:
                  # Only apply stylometric penalty if there are actual matches
                  stylo_score = 1.0 - stylometric_consistency
              else:
                  # No significant matches, don't penalize for writing style inconsistency
                  stylo_score = 0.0"""

# Find and replace
match = re.search(buggy_pattern, content, re.MULTILINE)
if match:
    content = content[:match.start()] + correct_code + content[match.end():]
    print("Fixed the stylometric section")
else:
    print("Could not find the pattern, trying manual fix...")
    # Fallback: find the line number and replace
    lines = content.split('\n')
    for i, line in enumerate(lines):
        if 'D. Stylometric (Comparison with candidate)' in line:
            # Found it - now replace the next ~17 lines
            print(f"Found at line {i+1}, replacing...")
            # Build replacement
            replacement_lines = [
                '              # D. Stylometric (Comparison with candidate)',
                '              # Only use stylometric analysis if there are significant matches',
                '              # This helps detect patch-writing from multiple sources',
                '              if lex_score > 0.15 or sem_score > 0.4:',
                '                  # Only apply stylometric penalty if there are actual matches',
                '                  stylo_score = 1.0 - stylometric_consistency',
                '              else:',
                "                  # No significant matches, don't penalize for writing style inconsistency",
                '                  stylo_score = 0.0',
            ]
            
            # Find where it ends (look for next non-blank significant line)
            j = i + 1
            while j < len(lines) and (lines[j].strip() == '' or 'stylo_score' in lines[j] or 'Only apply' in lines[j] or 'No significant' in lines[j] or 'This helps' in lines[j] or 'Only use' in lines[j]):
                j += 1
            
            # Replace lines i through j-1 with our replacement
            lines[i:j] = replacement_lines
            content = '\n'.join(lines)
            print(f"Replaced lines {i+1} through {j}")
            break

# Write back
with open('backend/workers/tasks.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("File fixed successfully!")
