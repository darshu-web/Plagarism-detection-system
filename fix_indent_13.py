
file_path = 'backend/workers/tasks.py'

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Indentation 13 spaces
indent_13 = " " * 13
indent_17 = " " * 17

new_lines = [
    "\n",
    f"{indent_13}# D. Stylometric (Comparison with candidate)\n",
    f"{indent_13}# Only use stylometric analysis if there are significant matches\n",
    f"{indent_13}# This helps detect patch-writing from multiple sources\n",
    f"{indent_13}if lex_score > 0.15 or sem_score > 0.4:\n",
    f"{indent_17}# Only apply stylometric penalty if there are actual matches\n",
    f"{indent_17}stylo_score = 1.0 - stylometric_consistency\n",
    f"{indent_13}else:\n",
    f"{indent_17}# No significant matches, don't penalize for writing style inconsistency\n",
    f"{indent_17}stylo_score = 0.0\n",
]

# Indices 362 to 372 (0-indexed)
start = 362
end = 372

print(f"Replacing lines {start+1} to {end} using 13/17 spaces")
lines[start:end] = new_lines

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Replaced with 13/17 space block.")
