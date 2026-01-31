#!/usr/bin/env python3
"""Fix stylometric score - line by line approach"""

# Read all lines
with open('backend/workers/tasks.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the line and replace it with the conditional
new_lines = []
i = 0
while i < len(lines):
    line = lines[i]
    
    # Check if this is the stylo_score line we want to replace
    if 'stylo_score = 1.0 - stylometric_consistency' in line and 'if' not in line:
        # Get the indentation
        indent = '              '
        
        # Remove the old comment lines and the assignment
        # Go back to remove comments
        # Comments are at i-3, i-2, i-1
        # Pop the last 3 lines from new_lines (the comments)
        if len(new_lines) >= 3:
            new_lines = new_lines[:-3]
        
        # Add new code
        new_lines.append(indent + '# D. Stylometric (Comparison with candidate)\r\n')
        new_lines.append(indent + '# Only use stylometric analysis if there are significant matches\r\n')
        new_lines.append(indent + '# This helps detect patch-writing from multiple sources\r\n')
        new_lines.append(indent + 'if lex_score > 0.15 or sem_score > 0.4:\r\n')
        new_lines.append(indent + '    # Only apply stylometric penalty if there are actual matches\r\n')
        new_lines.append(indent + '    stylo_score = 1.0 - stylometric_consistency\r\n')
        new_lines.append(indent + 'else:\r\n')
        new_lines.append(indent + '    # No significant matches, don\'t penalize for writing style inconsistency\r\n')
        new_lines.append(indent + '    stylo_score = 0.0\r\n')
        
        print(f"Replaced line {i+1}")
        i += 1
        continue
    
    new_lines.append(line)
    i += 1

# Write back
with open('backend/workers/tasks.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("SUCCESS: Stylometric score fix applied!")
