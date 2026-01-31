import os

file_path = 'backend/workers/tasks.py'

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the start and end indices
start_idx = -1
end_idx = -1

# Look for the except block for kg_score
for i, line in enumerate(lines):
    if 'kg_score = 0.0' in line and i > 350:
         # Check if it is the one inside except
         # line 361 in previous view
         if i + 1 < len(lines) and 'stylometric' in lines[i+2].lower():
             # close enough
             pass
         start_idx = i + 1 # Start replacing after this line
    
    if '# STEP 4: Compute Final Score' in line:
        end_idx = i
        if start_idx != -1:
            break

# Refined search based on the view_file output we just saw
# Line 361: "                      kg_score = 0.0" (indented 22)
# Line 385: "              # STEP 4: Compute Final Score" (indented 14)

start_marker = "kg_score = 0.0"
end_marker = "# STEP 4: Compute Final Score"

real_start = -1
real_end = -1

for i, line in enumerate(lines):
    if start_marker in line and i > 350 and i < 370:
        real_start = i + 1 # We want to keep the kg_score line, replace after it
    if end_marker in line and i > 380:
        real_end = i
        break

if real_start != -1 and real_end != -1:
    print(f"Replacing lines {real_start+1} to {real_end}")
    
    new_block = [
        "\n",
        "              # D. Stylometric (Comparison with candidate)\n",
        "              # Only use stylometric analysis if there are significant matches\n",
        "              # This helps detect patch-writing from multiple sources\n",
        "              if lex_score > 0.15 or sem_score > 0.4:\n",
        "                  # Only apply stylometric penalty if there are actual matches\n",
        "                  stylo_score = 1.0 - stylometric_consistency\n",
        "              else:\n",
        "                  # No significant matches, don't penalize for writing style inconsistency\n",
        "                  stylo_score = 0.0\n",
        "\n"
    ]
    
    # Replace the lines
    lines[real_start:real_end] = new_block
    
    with open(file_path, 'w', encoding='utf-8') as f:
        f.writelines(lines)
    print("Successfully replaced code block.")
else:
    print("Could not find markers.")
    print(f"Start found: {real_start}, End found: {real_end}")
