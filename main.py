"""Velvet Static publisher for the fridge-at-3-a.m. picture.

The artwork ships beside this script as a binary image file.
Running the script copies those exact bytes to the entry path,
so repeated runs always produce the identical picture file.
Only the Python standard library is used and nothing is fetched.
"""

from os import environ
from pathlib import Path

BUNDLED_ARTWORK_NAME = "fridge-image.jpg"
PUBLISHED_ENTRY_NAME = "entry.png"
FALLBACK_OUTPUT_FOLDER = "/output"
OUTPUT_FOLDER_VARIABLE = "MAKEFUN_OUTPUT_DIR"
COPY_CHUNK_BYTES = 65536
MAXIMUM_ENTRY_BYTES = 1048576
JPEG_OPENING_BYTES = b"\xff\xd8\xff"
PNG_OPENING_BYTES = b"\x89PNG\r\n\x1a\n"


def refuse_a_broken_artwork(source_path):
    artwork_size = source_path.stat().st_size
    if artwork_size == 0:
        raise ValueError("bundled artwork is empty")
    if artwork_size > MAXIMUM_ENTRY_BYTES:
        raise ValueError("bundled artwork exceeds the entry size cap")
    with source_path.open("rb") as artwork_stream:
        opening_bytes = artwork_stream.read(len(PNG_OPENING_BYTES))
    looks_like_jpeg = opening_bytes.startswith(JPEG_OPENING_BYTES)
    looks_like_png = opening_bytes.startswith(PNG_OPENING_BYTES)
    if not (looks_like_jpeg or looks_like_png):
        raise ValueError("bundled artwork is neither JPEG nor PNG")


def artwork_beside_this_script():
    script_folder = Path(__file__).resolve().parent
    return script_folder / BUNDLED_ARTWORK_NAME


def folder_for_the_entry():
    chosen_folder = environ.get(OUTPUT_FOLDER_VARIABLE)
    if chosen_folder:
        return Path(chosen_folder)
    return Path(FALLBACK_OUTPUT_FOLDER)


def stream_artwork_to_entry(source_path, entry_path):
    with source_path.open("rb") as artwork_stream:
        with entry_path.open("wb") as entry_stream:
            while True:
                next_chunk = artwork_stream.read(COPY_CHUNK_BYTES)
                if not next_chunk:
                    break
                entry_stream.write(next_chunk)


def publish_the_picture():
    source_path = artwork_beside_this_script()
    refuse_a_broken_artwork(source_path)
    output_folder = folder_for_the_entry()
    output_folder.mkdir(parents=True, exist_ok=True)
    entry_path = output_folder / PUBLISHED_ENTRY_NAME
    stream_artwork_to_entry(source_path, entry_path)
    return entry_path


if __name__ == "__main__":
    publish_the_picture()
