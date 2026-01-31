
# Script to replace legacy compute_span_score call
import sys

file_path = 'backend/workers/tasks.py'

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Find the block
start_idx = -1
for i, line in enumerate(lines):
    if '# STEP 4: Compute Final Score' in line:
        start_idx = i
        break

if start_idx == -1:
    print("Could not find STEP 4 block")
    sys.exit(1)

# Determine indentation of start line
stripped = lines[start_idx].lstrip()
indent = lines[start_idx][:len(lines[start_idx]) - len(stripped)]

print(f"Found block at line {start_idx+1} with indentation length {len(indent)}")

# We want to replace from start_idx to the closing parenthesis of the function call
# The call starts at start_idx + 1
# And ends at ... let's look for ')' on its own line
end_idx = -1
for i in range(start_idx + 1, len(lines)):
    if lines[i].strip() == ')':
        end_idx = i
        break
    # Failsafe: if we hit STEP 5
    if 'STEP 5' in lines[i]:
        end_idx = i - 1
        break

if end_idx == -1:
    print("Could not find end of block")
    sys.exit(1)

print(f"Replacing lines {start_idx+1} to {end_idx+1}")

# Replacement block
# Using the detected indentation
new_block = [
    f"{indent}# STEP 4: Compute Local Score for Ranking\n",
    f"{indent}# Use lexical score (overlap) to rank individual matches\n",
    f"{indent}final_score = lex_score\n"
]

lines[start_idx:end_idx+1] = new_block

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Legacy scorer call removed successfully.")
