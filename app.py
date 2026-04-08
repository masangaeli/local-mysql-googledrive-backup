import json
import os
import sys
import subprocess
import gzip
import shutil
from datetime import datetime
import dropbox
from dropbox.files import WriteMode
from dropbox.exceptions import ApiError, AuthError

# Detect script folder
cwd = os.path.dirname(os.path.abspath(__file__))

# Load config
try:
    with open(os.path.join(cwd, "config.json"), "r") as config_file:
        config_data = json.load(config_file)
except Exception as e:
    sys.exit(f"Failed to read config.json: {e}")

# Config values
db_name = config_data['db_name']
db_user = config_data['db_user']
db_pass = config_data['db_pass']
db_port = str(config_data['db_port'])
db_host = config_data['db_host']
drp_token = config_data['drp_token']
db_backup_name = config_data['db_backup_name']

# Settings
MAX_BACKUPS = 7
dropbox_folder = "/Backup"

# Timestamped filename
timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
sql_filename = f"{db_backup_name}_{timestamp}.sql"
gz_filename = f"{sql_filename}.gz"

backup_sql_path = os.path.join(cwd, sql_filename)
backup_gz_path = os.path.join(cwd, gz_filename)
dropbox_path = f"{dropbox_folder}/{gz_filename}"

# Check mysqldump
def check_mysqldump():
    try:
        subprocess.run(
            ["mysqldump", "--version"],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            check=True
        )
    except Exception:
        sys.exit("ERROR: mysqldump not installed")

# Create DB backup
def create_backup():
    print("Creating database backup...")
    try:
        with open(backup_sql_path, "w") as f:
            subprocess.run([
                "mysqldump",
                "-h", db_host,
                "-P", db_port,
                "-u", db_user,
                f"-p{db_pass}",
                db_name
            ], stdout=f, stderr=subprocess.PIPE, text=True, check=True)

        print(f"Backup created: {backup_sql_path}")
    except subprocess.CalledProcessError as e:
        print("mysqldump failed:")
        print(e.stderr)
        sys.exit(1)

# Compress backup
def compress_backup():
    print("Compressing backup...")
    try:
        with open(backup_sql_path, 'rb') as f_in:
            with gzip.open(backup_gz_path, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)

        os.remove(backup_sql_path)
        print(f"Compressed to: {backup_gz_path}")
    except Exception as e:
        print(f"Compression failed: {e}")
        sys.exit(1)

# Upload to Dropbox
def upload_to_dropbox(dbx):
    print(f"Uploading {gz_filename} to Dropbox...")
    try:
        with open(backup_gz_path, "rb") as f:
            dbx.files_upload(f.read(), dropbox_path, mode=WriteMode('add'))
        print("Upload successful!")
    except ApiError as err:
        if (err.error.is_path() and
                err.error.get_path().reason.is_insufficient_space()):
            sys.exit("ERROR: Dropbox storage full.")
        else:
            print(err)
            sys.exit(1)

# FIFO cleanup on Dropbox
def cleanup_old_backups(dbx):
    print("Applying FIFO cleanup (keep last 7)...")
    try:
        result = dbx.files_list_folder(dropbox_folder)

        files = [
            f for f in result.entries
            if isinstance(f, dropbox.files.FileMetadata)
            and f.name.startswith(db_backup_name)
        ]

        files.sort(key=lambda x: x.client_modified)

        if len(files) > MAX_BACKUPS:
            to_delete = files[:len(files) - MAX_BACKUPS]

            for f in to_delete:
                print(f"Deleting old backup: {f.name}")
                dbx.files_delete_v2(f.path_lower)

    except Exception as e:
        print(f"Cleanup failed: {e}")

# Cleanup local file
def cleanup_local():
    try:
        os.remove(backup_gz_path)
        print("Local file removed.")
    except Exception as e:
        print(f"Warning: cleanup failed: {e}")

# Main flow
def main():
    check_mysqldump()

    # Connect Dropbox
    try:
        dbx = dropbox.Dropbox(drp_token)
        dbx.users_get_current_account()
    except AuthError:
        sys.exit("ERROR: Invalid Dropbox token")

    create_backup()
    compress_backup()
    upload_to_dropbox(dbx)
    cleanup_old_backups(dbx)
    cleanup_local()

if __name__ == "__main__":
    main()