# 📸 iCloud Photo Backup Script

A Python automation script that downloads your entire iCloud photo library to an external hard drive and copies photos from a local PC folder — with duplicate detection to ensure nothing gets copied twice.

---

## What It Does

- Downloads all photos from iCloud using `icloudpd`
- Copies photos from a local PC folder to an external drive
- Detects and skips duplicate files using MD5 hashing
- Organizes photos into `Year/Month` subfolders automatically
- Logs every action to a timestamped log file

---

## Requirements

- Windows PC
- Python 3.x — [Download here](https://www.python.org/downloads/)
- `icloudpd` Python package
- An external hard drive

---

## Installation

**1. Install Python**

Download and install Python from [python.org](https://www.python.org/downloads/).
During installation, check the box that says **"Add Python to PATH"**.

**2. Install icloudpd**

Open Command Prompt and run:

```cmd
python -m pip install icloudpd
```

Verify it installed correctly:

```cmd
python -m icloudpd --version
```

**3. Download the script**

Save `photo_backup.py` to your PC, for example:

```
C:\Users\jsav\photo_backup.py
```

---

## Configuration

Open `photo_backup.py` in any text editor and update the values at the top of the file:

```python
ICLOUD_APPLE_ID  = "your@email.com"           # Your Apple ID email
ICLOUD_DEST      = r"E:\PhotoBackup\iCloud"   # Where iCloud photos will be saved
PC_SOURCE        = r"C:\Users\jsav\Pictures"  # Your existing local photo folder
PC_DEST          = r"E:\PhotoBackup\PC_Photos" # Where local photos will be backed up
LOG_DIR          = r"E:\PhotoBackup\logs"      # Where log files will be saved
```

---

## Running the Script

Open Command Prompt and run:

```cmd
python C:\Users\jsav\photo_backup.py
```

**First run only:** icloudpd will prompt you for your iCloud password and a two-factor authentication (2FA) code sent to your iPhone. Enter both when prompted. The session will be saved so future runs won't require this step.

---

## Output Folder Structure

```
E:\PhotoBackup\
├── Alex_icloud_backup\
│   ├── 2023\
│   │   ├── 01\
│   │   └── 07\
│   └── 2024\
│       ├── 03\
│       └── 11\
├── PC_Photos\
│   └── (same year/month structure)
└── logs\
    └── backup_2026-04-01_10-30-00.txt
```

---

## Adding a Second iCloud Account

Open `photo_backup.py` and find the `main()` function near the bottom. Add a second line for the additional account:

```python
def main():
    run_icloudpd(ICLOUD_APPLE_ID, ICLOUD_DEST)
    run_icloudpd("second@email.com", r"E:\PhotoBackup\Second_icloud_backup")  # add this
    copy_with_dedup(PC_SOURCE, PC_DEST, label="PC Photos")
```

---

## Scheduling Automatic Backups (Windows Task Scheduler)

1. Open **Task Scheduler** (search for it in the Start menu)
2. Click **Create Basic Task**
3. Name it `Photo Backup` and click Next
4. Set your preferred schedule (weekly recommended) and click Next
5. Select **Start a Program** and click Next
6. In the Program field enter: `python`
7. In the Arguments field enter: `C:\Users\jsav\photo_backup.py`
8. Click Finish

The script will now run automatically on your chosen schedule.

---

## Troubleshooting

| Issue | Fix |
|---|---|
| `icloudpd` not recognized | Use `python -m icloudpd` instead |
| iCloud auth fails | Run manually once to re-authenticate: `python -m icloudpd --directory E:\PhotoBackup\Alex_icloud_backup --username your@email.com` |
| Photos not downloading | Check that 2FA completed successfully on your iPhone |
| Script stops mid-download | Just run it again — it will resume where it left off, skipping already downloaded files |
