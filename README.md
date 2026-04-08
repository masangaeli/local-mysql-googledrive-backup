# 🚀 Local MySQL Backup to Dropbox

A production-ready Python script to automatically back up **MySQL databases**, compress them, and upload to **Dropbox** with **FIFO retention** (last 7 backups kept automatically).

Ideal for cron jobs, Docker, or Kubernetes environments.

---

## ✨ Features

| Feature | Description |
|---|---|
| 🗄️ MySQL Dump | Back up databases using `mysqldump` |
| 📦 Compression | Auto-compress backups as `.sql.gz` |
| ☁️ Dropbox Upload | Seamless upload to your Dropbox app folder |
| 🔁 FIFO Rotation | Keeps last 7 backups, deletes oldest automatically |
| 🕒 Timestamped Files | Clear history and easy recovery points |
| 🔐 Safe Execution | No shell injection vulnerabilities |
| ⚙️ Configurable | Simple `config.json`-based setup |
| 🐳 Container-Ready | Works in Docker and Kubernetes |

---

## 📁 Backup Structure

Your Dropbox folder will look like this:

```
/Backup/
├── db_2026-04-01_02-00-00.sql.gz
├── db_2026-04-02_02-00-00.sql.gz
├── db_2026-04-03_02-00-00.sql.gz
└── ...
```

> **Only the latest 7 backups are retained.** Older files are removed automatically on each run.

---

## 📋 Requirements

- Python **3.8+** (3.10+ recommended)
- `mysqldump` installed and available in `PATH`
- Install Python dependencies:

```bash
pip install -r requirements.txt
```

---

## ⚙️ Setup

### 1. Create a Dropbox App

1. Go to the [Dropbox Developer Console](https://www.dropbox.com/developers/apps)
2. Create a new app:
   - **Access type:** App Folder *(recommended)* or Full Dropbox
3. Under the **Permissions** tab, enable:
   - `files.content.write`
   - `files.content.read`
4. Generate and copy your **Access Token**

### 2. Create `config.json`

```json
{
  "db_name": "your_database",
  "db_user": "your_user",
  "db_pass": "your_password",
  "db_host": "127.0.0.1",
  "db_port": 3306,
  "drp_token": "your_dropbox_token",
  "db_backup_name": "your_backup_name"
}
```

---

## ⏱️ Scheduling with Cron

Automate backups using a cron job. The example below runs a backup every day at **2:00 AM**:

```cron
0 2 * * * /usr/bin/python3 /path/to/app.py
```

> Use [crontab.guru](https://crontab.guru) to build and validate custom cron expressions.

---

## 🔁 How FIFO Rotation Works

1. A new timestamped backup file is created on each run
2. The file is compressed and uploaded to Dropbox
3. If more than **7 backups** exist, the oldest ones are deleted automatically

This ensures you always maintain a rolling window of recent recovery points without manual cleanup.

---

## 🔐 Security Recommendations

- Use a **dedicated Dropbox account** exclusively for backups
- **Never commit or expose** your access token publicly
- Restrict app permissions to only the required scopes
- Store backups in an isolated folder (e.g., `/Backup/`)

---

## 🐳 Docker Notes

Ensure your container image includes `mysqldump`:

```dockerfile
RUN apt-get update && apt-get install -y default-mysql-client
```

---

## ⚠️ Troubleshooting

**`mysqldump` not found**

Verify the installation:
```bash
mysqldump --version
```

Install if missing:
```bash
apt install -y default-mysql-client
```

**Connection errors**

Check the following:
- Database host and port in `config.json`
- User credentials and privileges
- Network access (especially in Docker/Kubernetes environments)

---

## 🚀 Planned Improvements

- 🔐 Backup encryption (AES)
- ☁️ Multi-cloud support (AWS S3, Google Cloud Storage)
- 📊 Structured logging and monitoring
- 🔁 Automatic retry mechanism on failure
- 🧠 Incremental backup support

---

## 📜 License

This project is licensed under the  
[Creative Commons Attribution 4.0 International License (CC BY 4.0)](LICENSE).

---

## ⚠️ Disclaimer

This software is provided **"as-is"** without any warranty of any kind.  
Use at your own risk. Always verify your backups and test recovery procedures before relying on them in production.