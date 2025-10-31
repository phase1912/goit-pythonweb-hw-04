import asyncio
import shutil
import argparse
import logging
from pathlib import Path

logging.basicConfig(
    filename="errors.log",
    level=logging.ERROR,
    format="%(asctime)s - %(levelname)s - %(message)s"
)

async def copy_file(file_path: Path, target_root: Path):
    try:
        ext = file_path.suffix[1:] if file_path.suffix else "no_extension"

        target_dir = target_root / ext
        target_dir.mkdir(parents=True, exist_ok=True)

        target_file = target_dir / file_path.name
        loop = asyncio.get_event_loop()
        await loop.run_in_executor(None, shutil.copy2, file_path, target_file)

        print(f"Copied: {file_path} → {target_file}")

    except Exception as e:
        logging.error(f"Error copying file {file_path}: {e}")

async def read_folder(source_root: Path, target_root: Path):
    try:
        tasks = []

        # realization with recursion inside of rglob
        # for file_path in source_root.rglob("*"):
        #     if file_path.is_file():
        #         tasks.append(copy_file(file_path, target_root))

        # old school realization
        for file_path in source_root.iterdir():
            if file_path.is_file():
                tasks.append(copy_file(file_path, target_root))
            else:
                await read_folder(file_path, target_root)

        await asyncio.gather(*tasks)

    except Exception as e:
        logging.error(f"Error reading folder {source_root}: {e}")

async def main():
    parser = argparse.ArgumentParser(description="Async copying files by extension")
    parser.add_argument("-s", "--source", required=True, help="Path to the source folder")
    parser.add_argument("-t", "--target", required=True, help="Path to the target folder")

    args = parser.parse_args()

    source_path = Path(args.source)
    target_path = Path(args.target)

    if not source_path.exists():
        print(f"Source folder {source_path} not found.")
        return

    target_path.mkdir(parents=True, exist_ok=True)

    print("Begin copying files...")
    await read_folder(source_path, target_path)
    print("Copying finished.!")

if __name__ == "__main__":
    asyncio.run(main())
