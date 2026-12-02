import tkinter as tk
from tkinter import filedialog, messagebox
import subprocess
import psutil
import os
import json

CONFIG_FILE = "booster_config.json"

# LDPlayer 9 හි ප්‍රධාන Process නම්
LDPLAYER_PROCESSES = ["dnplayer.exe", "Ld9BoxHeadless.exe", "LdVBoxHeadless.exe"]

# Background එකේ නැවැත්විය යුතු අනවශ්‍ය Apps
APPS_TO_KILL = ["chrome.exe", "msedge.exe", "OneDrive.exe", "Spotify.exe", "Discord.exe", "Teams.exe"]

def load_path():
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r") as f:
                return json.load(f).get("emulator_path", "")
        except Exception:
            return ""
    default_path = r"C:\LDPlayer\LDPlayer9\dnplayer.exe"
    return default_path if os.path.exists(default_path) else ""

def save_path(path):
    with open(CONFIG_FILE, "w") as f:
        json.dump({"emulator_path": path}, f)

def select_emulator():
    file_path = filedialog.askopenfilename(
        title="LDPlayer 9 (dnplayer.exe) තෝරන්න",
        filetypes=[("Executable Files", "*.exe")]
    )
    if file_path:
        save_path(file_path)
        path_label.config(text=f"Selected: {os.path.basename(file_path)}", fg="#00ff00")
        messagebox.showinfo("Saved", "LDPlayer 9 සාර්ථකව සම්බන්ධ කරන ලදී!")

def boost_system():
    status_label.config(text="RAM නිදහස් කර System එක Boost කරමින් පවතී...", fg="yellow")
    root.update()
    
    # 1. Windows High Performance Mode Active කිරීම
    try:
        subprocess.run("powercfg /setactive 8c5e7fda-e8bf-4a96-9a85-a6e23a8c635c", shell=True)
    except Exception:
        pass

    # 2. Background Apps ඉවත් කිරීම
    killed_count = 0
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            if proc.info['name'] in APPS_TO_KILL:
                proc.kill()
                killed_count += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass

    # 3. Temp Files මකා දැමීම
    temp_folder = os.environ.get('TEMP')
    if temp_folder:
        subprocess.run(f'del /q /f /s "{temp_folder}\\*"', shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    return killed_count

def set_ldplayer_priority():
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            if proc.info['name'] in LDPLAYER_PROCESSES:
                p = psutil.Process(proc.info['pid'])
                p.nice(psutil.HIGH_PRIORITY_CLASS)
        except Exception:
            pass

def launch_game():
    emu_path = load_path()
    if not emu_path or not os.path.exists(emu_path):
        messagebox.showwarning("Emulator නැත", "කරුණාකර පළමුව 'Select LDPlayer 9' click කර dnplayer.exe තෝරන්න.")
        return

    killed = boost_system()
    subprocess.Popen([emu_path])
    
    status_label.config(text=f"Boost සාර්ථකයි! (Apps {killed}ක් ඉවත් කළා). LDPlayer Open වේ...", fg="#00ff00")
    root.after(12000, set_ldplayer_priority)

# --- UI Design ---
root = tk.Tk()
root.title("PUBG Flash - LDPlayer 9 Booster")
root.geometry("440x320")
root.configure(bg="#121212")
root.resizable(False, False)

title_label = tk.Label(root, text="PUBG FLASH BOOSTER", font=("Arial", 18, "bold"), bg="#121212", fg="#ff9900")
title_label.pack(pady=(20, 5))

sub_label = tk.Label(root, text="LDPlayer 9 Low-End PC Optimizer", font=("Arial", 10), bg="#121212", fg="#aaaaaa")
sub_label.pack(pady=(0, 15))

current_path = load_path()
path_text = f"Selected: {os.path.basename(current_path)}" if current_path else "LDPlayer 9 තෝරා නොමැත"
path_color = "#00ff00" if current_path else "#ff5555"

path_label = tk.Label(root, text=path_text, font=("Arial", 9), bg="#121212", fg=path_color)
path_label.pack(pady=5)

select_btn = tk.Button(root, text="Select LDPlayer 9 (dnplayer.exe)", font=("Arial", 10), bg="#333333", fg="white", width=28, command=select_emulator, cursor="hand2")
select_btn.pack(pady=5)

launch_btn = tk.Button(root, text="BOOST & PLAY PUBG", font=("Arial", 12, "bold"), bg="#ff9900", fg="black", width=24, height=2, command=launch_game, cursor="hand2")
launch_btn.pack(pady=20)

status_label = tk.Label(root, text="Ready to Boost", font=("Arial", 9), bg="#121212", fg="#888888")
status_label.pack(pady=5)

root.mainloop()
