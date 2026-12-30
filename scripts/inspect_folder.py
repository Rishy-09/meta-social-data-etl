from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
RAW_DATA_DIR = BASE_DIR / "raw_data"

def show_tree(path, max_depth=3, current_depth=0):
    if current_depth > max_depth:
        return

    for item in sorted(path.iterdir()):
        indent = "  " * current_depth
        print(f"{indent}- {item.name}")

        if item.is_dir():
            show_tree(item, max_depth, current_depth + 1)

if __name__ == "__main__":
    print("Inspecting raw_data folder:\n")
    show_tree(RAW_DATA_DIR)