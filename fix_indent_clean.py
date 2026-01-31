
file_path = 'backend/workers/tasks.py'

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Indentation 14 spaces
indent_14 = " " * 14
indent_18 = " " * 18

new_lines = [
    "\n",
    f"{indent_14}# D. Stylometric (Comparison with candidate)\n",
    f"{indent_14}# Only use stylometric analysis if there are significant matches\n",
    f"{indent_14}# This helps detect patch-writing from multiple sources\n",
    f"{indent_14}if lex_score > 0.15 or sem_score > 0.4:\n",
    f"{indent_18}# Only apply stylometric penalty if there are actual matches\n",
    f"{indent_18}stylo_score = 1.0 - stylometric_consistency\n",
    f"{indent_14}else:\n",
    f"{indent_18}# No significant matches, don't penalize for writing style inconsistency\n",
    f"{indent_18}stylo_score = 0.0\n",
]

# Indices 362 to 372 (0-indexed)
# This replaces lines 363 to 372 in 1-based editor view + the preceding empty line (362)
start = 362
end = 372

print(f"Replacing lines {start+1} to {end}")
print(f"Original content sample: {repr(lines[366])}")

lines[start:end] = new_lines

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Replaced with clean block.")
