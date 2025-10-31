"""
fetch_logs.py
Copies Pi-hole logs or DB from Raspberry Pi to local machine,
optionally runs prep_logs.py to clean and refresh the data.
"""

import paramiko
from pathlib import Path
import subprocess
import os
import datetime
import os
os.chdir(os.path.dirname(os.path.abspath(__file__)))


# ---- CONFIG ----
PI_HOST = "192.168.1.160"       # your Pi IP
PI_USER = "dan"                  # username
PI_PASS = os.getenv("PI_PASS")
REMOTE_PATH = "/var/log/pihole/pihole.log"
LOCAL_PATH = Path("logs_sample.csv")  # destination file

# ---- FETCH FUNCTION ----
def fetch_pihole_logs(run_clean=True):
    print(f"[{datetime.datetime.now():%Y-%m-%d %H:%M:%S}] Starting log fetch...")

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(PI_HOST, username=PI_USER, password=PI_PASS)

    # Run a remote sudo copy command to create a world-readable temp log
    temp_path = "/home/pi/pihole_temp.log"
    stdin, stdout, stderr = ssh.exec_command(f"sudo cp /var/log/pihole/pihole.log {temp_path} && sudo chmod 644 {temp_path}")
    stdout.channel.recv_exit_status()  # wait for completion

    sftp = ssh.open_sftp()
    sftp.get(temp_path, str(LOCAL_PATH))
    sftp.close()
    ssh.close()

    print(f"✅ Copied Pi-hole log → {LOCAL_PATH}")


    if run_clean:
        print("🧹 Running prep_logs.py ...")
        subprocess.run(["python", "prep_logs.py"], check=True)
        print("✅ Cleaning complete (logs_clean.csv updated)")

    print("🏁 Done.")

# ---- CLI entrypoint ----
if __name__ == "__main__":
    fetch_pihole_logs()
