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

Open `photo_backup.py` in any text editor (Notepad works fine). Near the top of the file you will see a configuration block that looks like this:

```python
ICLOUD_APPLE_ID  = "your_apple_id@email.com"       # Replace with your Apple ID email
ICLOUD_DEST      = r"D:\PhotoBackup\iCloud_backup"  # Replace with your desired destination path
PC_SOURCE        = r"C:\Users\YourName\Pictures"    # Replace with your local photos folder path
PC_DEST          = r"D:\PhotoBackup\PC_Photos"      # Replace with your desired destination path
LOG_DIR          = r"D:\PhotoBackup\logs"           # Replace with your desired log folder path
```

Replace each placeholder value with your own:

- **ICLOUD_APPLE_ID** — The email address associated with your Apple ID (e.g. `"john.smith@gmail.com"`)
- **ICLOUD_DEST** — The folder on your external drive where iCloud photos will be downloaded (e.g. `r"E:\PhotoBackup\iCloud"`)
- **PC_SOURCE** — The folder on your PC where your existing photos are stored (e.g. `r"C:\Users\John\Pictures"`)
- **PC_DEST** — The folder on your external drive where your PC photos will be copied (e.g. `r"E:\PhotoBackup\PC_Photos"`)
- **LOG_DIR** — The folder where backup log files will be saved (e.g. `r"E:\PhotoBackup\logs"`)

> **Note:** Windows folder paths must start with `r"` and use backslashes, for example `r"E:\PhotoBackup\iCloud"`. The `r` before the quote is required — see the presentation for an explanation of why.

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
