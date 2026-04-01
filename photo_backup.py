import os
import sys
import shutil
import hashlib
import logging
import subprocess
from datetime import datetime
from pathlib import Path

# ============================================================
#  CONFIGURATION — edit these values as needed
# ============================================================

ICLOUD_APPLE_ID     = "your_apple_id@email.com"       # Replace with your Apple ID email
ICLOUD_DEST         = r"D:\PhotoBackup\iCloud_backup"  # Replace with your desired destination path

PC_SOURCE           = r"C:\Users\YourName\Pictures"    # Replace with your local photos folder path
PC_DEST             = r"D:\PhotoBackup\PC_Photos"      # Replace with your desired destination path

LOG_DIR             = r"D:\PhotoBackup\logs"           # Replace with your desired log folder path

# Photo file extensions to copy from PC source folder
PHOTO_EXTENSIONS    = {".jpg", ".jpeg", ".png", ".heic", ".gif", ".bmp",
                       ".tiff", ".tif", ".mp4", ".mov", ".avi", ".mkv"}

# ============================================================
#  LOGGING SETUP
# ============================================================

os.makedirs(LOG_DIR, exist_ok=True)
log_filename = os.path.join(LOG_DIR, f"backup_{datetime.now().strftime('%Y-%m-%d_%H-%M-%S')}.txt")

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    handlers=[
        logging.FileHandler(log_filename, encoding="utf-8"),
        logging.StreamHandler(sys.stdout)
    ]
)
log = logging.getLogger(__name__)

# ============================================================
#  HELPERS
# ============================================================

def file_hash(path: str, chunk_size: int = 65536) -> str:
    """Return MD5 hash of a file for duplicate detection."""
    h = hashlib.md5()
    with open(path, "rb") as f:
        while chunk := f.read(chunk_size):
            h.update(chunk)
    return h.hexdigest()


def build_hash_index(folder: str) -> dict:
    """Walk an existing destination folder and index all files by hash."""
    index = {}
    if not os.path.exists(folder):
        return index
    log.info(f"  Indexing existing files in: {folder}")
    for root, _, files in os.walk(folder):
        for fname in files:
            fpath = os.path.join(root, fname)
            try:
                h = file_hash(fpath)
                index[h] = fpath
            except Exception as e:
                log.warning(f"  Could not hash {fpath}: {e}")
    log.info(f"  Index complete — {len(index)} existing files found")
    return index


def dated_subfolder(dest_root: str, file_path: str) -> str:
    """Return a YYYY/MM subfolder path based on file modification time."""
    try:
        mtime = os.path.getmtime(file_path)
        dt = datetime.fromtimestamp(mtime)
        return os.path.join(dest_root, str(dt.year), f"{dt.month:02d}")
    except Exception:
        return os.path.join(dest_root, "unknown_date")


def copy_with_dedup(src_folder: str, dest_root: str, label: str):
    """
    Copy all photo/video files from src_folder to dest_root,
    skipping duplicates detected by MD5 hash.
    """
    log.info(f"\n{'='*60}")
    log.info(f"  Copying: {label}")
    log.info(f"  Source : {src_folder}")
    log.info(f"  Dest   : {dest_root}")
    log.info(f"{'='*60}")

    os.makedirs(dest_root, exist_ok=True)
    existing = build_hash_index(dest_root)

    copied = skipped_dup = skipped_ext = errors = 0

    for root, _, files in os.walk(src_folder):
        for fname in files:
            ext = Path(fname).suffix.lower()
            if ext not in PHOTO_EXTENSIONS:
                skipped_ext += 1
                continue

            src_path = os.path.join(root, fname)
            try:
                h = file_hash(src_path)
                if h in existing:
                    log.debug(f"  SKIP (duplicate): {fname}")
                    skipped_dup += 1
                    continue

                subfolder = dated_subfolder(dest_root, src_path)
                os.makedirs(subfolder, exist_ok=True)

                # Avoid filename collision (same name, different content)
                dest_path = os.path.join(subfolder, fname)
                if os.path.exists(dest_path):
                    stem, suffix = os.path.splitext(fname)
                    dest_path = os.path.join(subfolder, f"{stem}_{h[:6]}{suffix}")

                shutil.copy2(src_path, dest_path)
                existing[h] = dest_path
                log.info(f"  COPIED: {fname}  →  {dest_path}")
                copied += 1

            except Exception as e:
                log.error(f"  ERROR copying {src_path}: {e}")
                errors += 1

    log.info(f"\n  {label} summary:")
    log.info(f"    Copied        : {copied}")
    log.info(f"    Skipped (dup) : {skipped_dup}")
    log.info(f"    Skipped (ext) : {skipped_ext}")
    log.info(f"    Errors        : {errors}")


# ============================================================
#  iCLOUD DOWNLOAD
# ============================================================

def run_icloudpd(apple_id: str, dest: str):
    """Run icloudpd to sync iCloud photos for one Apple ID."""
    log.info(f"\n{'='*60}")
    log.info(f"  iCloud sync: {apple_id}")
    log.info(f"  Destination: {dest}")
    log.info(f"{'='*60}")

    os.makedirs(dest, exist_ok=True)

    cmd = [
        sys.executable, "-m", "icloudpd",
        "--directory", dest,
        "--username", apple_id,
        "--recent", "0",          # 0 = download all (not just recent)
        "--auto-delete",           # remove local copies of iCloud-deleted photos
        "--no-progress-bar",       # cleaner log output
        "--folder-structure", "{:%Y/%m}",  # organize by year/month only, no day subfolders
    ]

    log.info(f"  Running: {' '.join(cmd)}")
    log.info("  You may be prompted for your iCloud password and 2FA code.\n")

    try:
        result = subprocess.run(cmd, check=False)
        if result.returncode == 0:
            log.info("  icloudpd completed successfully.")
        else:
            log.warning(f"  icloudpd exited with code {result.returncode}. Check output above for details.")
    except Exception as e:
        log.error(f"  Failed to run icloudpd: {e}")


# ============================================================
#  MAIN
# ============================================================

def main():
    start = datetime.now()
    log.info(f"\n{'#'*60}")
    log.info(f"  Photo Backup Started: {start.strftime('%Y-%m-%d %H:%M:%S')}")
    log.info(f"{'#'*60}\n")

    # Step 1: Download from iCloud
    run_icloudpd(ICLOUD_APPLE_ID, ICLOUD_DEST)

    # Step 2: Copy from local PC Pictures folder
    copy_with_dedup(PC_SOURCE, PC_DEST, label="PC Photos")

    # Done
    elapsed = datetime.now() - start
    log.info(f"\n{'#'*60}")
    log.info(f"  Backup complete. Total time: {elapsed}")
    log.info(f"  Log saved to: {log_filename}")
    log.info(f"{'#'*60}\n")


if __name__ == "__main__":
    main()
