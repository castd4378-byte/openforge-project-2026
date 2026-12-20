tools/project_inspector.py
from pathlib import Path
from collections import Counter
import argparse
import json

IGNORED_DIRS = {
    ".git",
    "__pycache__",
    ".venv",
    "venv",
    "node_modules",
}

ASSET_TYPES = {
    "Scripts": {".py", ".lua", ".js", ".ts", ".cs"},
    "Images": {".png", ".jpg", ".jpeg", ".gif", ".webp"},
    "Audio": {".mp3", ".wav", ".ogg", ".flac"},
    "3D Models": {".obj", ".fbx", ".glb", ".gltf", ".blend"},
    "Documents": {".md", ".txt", ".pdf"},
}


def inspect_project(root: Path) -> dict:
    files = []
    directories = []
    extensions = Counter()
    categories = Counter()

    for path in root.rglob("*"):
        if any(part in IGNORED_DIRS for part in path.relative_to(root).parts):
            continue

        if path.is_dir():
            directories.append(path)
            continue

        if path.is_file():
            files.append(path)
            extension = path.suffix.lower() or "[no extension]"
            extensions[extension] += 1

            for category, types in ASSET_TYPES.items():
                if extension in types:
                    categories[category] += 1

    empty_dirs = [
        str(directory.relative_to(root))
        for directory in directories
        if not any(directory.iterdir())
    ]

    return {
        "project": root.name,
        "total_files": len(files),
        "total_folders": len(directories),
        "categories": dict(categories),
        "file_types": dict(extensions.most_common()),
        "empty_folders": empty_dirs,
    }


def main():
    parser = argparse.ArgumentParser(
        description="Inspect a game development project."
    )
    parser.add_argument("path", nargs="?", default=".")
    parser.add_argument("--json", action="store_true")
    args = parser.parse_args()

    root = Path(args.path).expanduser().resolve()

    if not root.is_dir():
        parser.error(f"Not a valid directory: {root}")

    report = inspect_project(root)

    if args.json:
        print(json.dumps(report, indent=4))
        return

    print("\n========== OPENFORGE PROJECT INSPECTOR ==========")
    print(f"\nProject: {report['project']}")
    print(f"Total files: {report['total_files']}")
    print(f"Total folders: {report['total_folders']}")

    print("\n--- Asset Categories ---")
    for category, count in report["categories"].items():
        print(f"{category}: {count}")

    print("\n--- File Types ---")
    for extension, count in report["file_types"].items():
        print(f"{extension}: {count}")

    print("\n--- Empty Folders ---")
    if report["empty_folders"]:
        for folder in report["empty_folders"]:
            print(folder)
    else:
        print("No empty folders found.")

    print("\nInspection complete!\n")


if __name__ == "__main__":
    main()
