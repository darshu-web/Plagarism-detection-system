#!/usr/bin/env python3
"""Fix indentation in tasks.py"""

with open('backend/workers/tasks.py', 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Fix indentation - need to use 14 spaces, not 15
new_lines = []
for i, line in enumerate(lines):
    # Lines 363-371 have wrong indentation (15 spaces instead of 14)
    if i >= 362 and i <= 370:  # 0-indexed, so 363-371 is 362-370
        # Check if line starts with 15 spaces
        if line.startswith('               '):  # 15 spaces
            # Replace with 14 spaces
            fixed_line = '              ' + line.lstrip()
            new_lines.append(fixed_line)
            print(f"Fixed line {i+1}: {repr(line[:30])} -> {repr(fixed_line[:30])}")
        else:
            new_lines.append(line)
    else:
        new_lines.append(line)

with open('backend/workers/tasks.py', 'w', encoding='utf-8') as f:
    f.writelines(new_lines)

print("\nSUCCESS: Fixed indentation in tasks.py")
