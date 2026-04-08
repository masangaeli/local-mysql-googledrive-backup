import json
import os
import sys
import subprocess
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

# Credentials
db_name = config_data['db_name']
db_user = config_data['db_user']
db_pass = config_data['db_pass']
db_port = str(config_data['db_port'])
db_host = config_data['db_host']
drp_token = config_data['drp_token']
db_backup_name = config_data['db_backup_name']

# Backup file path
backup_path = os.path.join(cwd, db_backup_name + ".sql")

# 🔍 Check mysqldump exists
def check_mysqldump():
    try:
        subprocess.run(["mysqldump", "--version"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, check=True)
    except Exception:
        sys.exit("ERROR: mysqldump is not installed or not in PATH")

# 🗄️ Create database backup safely
def create_backup():
    print("Creating database backup...")

    try:
        with open(backup_path, "w") as f:
            subprocess.run([
                "mysqldump",
                "-h", db_host,
                "-P", db_port,
                "-u", db_user,
                f"-p{db_pass}",
                db_name
            ], stdout=f, stderr=subprocess.PIPE, text=True, check=True)

        print(f"Backup created at {backup_path}")

    except subprocess.CalledProcessError as e:
        print("mysqldump failed:")
        print(e.stderr)
        sys.exit(1)

# ☁️ Upload to Dropbox
def upload_to_dropbox():
    print("Connecting to Dropbox...")

    try:
        dbx = dropbox.Dropbox(drp_token)
        dbx.users_get_current_account()
    except AuthError:
        sys.exit("ERROR: Invalid Dropbox access token")

    dropbox_path = f"/Backup/{db_backup_name}.sql"

    try:
        with open(backup_path, "rb") as f:
            print(f"Uploading {backup_path} to Dropbox as {dropbox_path}...")
            dbx.files_upload(f.read(), dropbox_path, mode=WriteMode('overwrite'))

        print("Upload successful!")

    except ApiError as err:
        if (err.error.is_path() and
                err.error.get_path().reason.is_insufficient_space()):
            sys.exit("ERROR: Dropbox storage full.")
        else:
            print(err)
            sys.exit(1)

# 🧹 Clean up local file
def cleanup():
    try:
        os.remove(backup_path)
        print("Local backup file removed.")
    except Exception as e:
        print(f"Warning: Failed to delete local file: {e}")

# 🔁 Main flow
def main():
    check_mysqldump()
    create_backup()
    upload_to_dropbox()
    cleanup()

if __name__ == "__main__":
    main()