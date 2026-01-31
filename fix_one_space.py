
file_path = 'backend/workers/tasks.py'

with open(file_path, 'r', encoding='utf-8') as f:
    lines = f.readlines()

# Range to fix: 363 to 371 (1-based), so 362 to 371 (0-based exclusive? No, 371 is included)
# Indices 362 to 370 inclusive.

start_idx = 362
end_idx = 371 # Python slice upper bound is exclusive, so 371 covers index 370

print(f"Checking lines {start_idx+1} to {end_idx}")

for i in range(start_idx, end_idx):
    original = lines[i]
    if original.startswith(" " * 15):
        # Check if it has 15 spaces but not 16? 
        # Actually my target lines have 15 or 19 spaces.
        # I want to remove exactly 1 space from the beginning.
        lines[i] = original[1:]
        print(f"Fixed line {i+1}")
    else:
        print(f"Skipping line {i+1}: starts with {len(original) - len(original.lstrip())} spaces")

with open(file_path, 'w', encoding='utf-8') as f:
    f.writelines(lines)

print("Done.")
