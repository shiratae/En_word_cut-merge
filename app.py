import os
import csv
import threading
import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import json
SETTINGS_FILE = "settings.json"

from pydub import AudioSegment
from pydub.silence import split_on_silence

# ==========================================
# メイン処理
# ==========================================

def process_audio():

    input_dir = input_dir_var.get()
    output_dir = output_dir_var.get()
    csv_path = csv_var.get()

    try:
        min_silence_len = int(min_silence_var.get())
        silence_thresh = int(silence_thresh_var.get())
        keep_silence = int(keep_silence_var.get())
        group_size = int(group_size_var.get())
    except:
        messagebox.showerror("Error", "数値設定が不正です")
        return

    if not os.path.exists(input_dir):
        messagebox.showerror("Error", "入力フォルダが存在しません")
        return

    if not os.path.exists(csv_path):
        messagebox.showerror("Error", "CSVが存在しません")
        return

    os.makedirs(output_dir, exist_ok=True)

    temp_dir = os.path.join(output_dir, "_temp")
    os.makedirs(temp_dir, exist_ok=True)

    log("=== 開始 ===")

    pages = []

    with open(csv_path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)

        for row in reader:

            if not row["filename"].strip():
                continue

            if not row["start_number"].strip():
                log("[ERROR] start_number が空です")
                continue

            if not row["count"].strip():
                log("[ERROR] count が空です")
                continue

            pages.append({
                "filename": row["filename"].strip(),
                "start_number": int(row["start_number"]),
                "count": int(row["count"])
            })

    all_word_files = []

    # ==========================================
    # ページごと処理
    # ==========================================

    for page in pages:

        filepath = os.path.join(input_dir, page["filename"])

        if not os.path.exists(filepath):
            log(f"[ERROR] ファイルが存在しません: {page['filename']}")
            continue

        log(f"処理中: {page['filename']}")

        audio = AudioSegment.from_mp3(filepath)

        chunks = split_on_silence(
            audio,
            min_silence_len=min_silence_len,
            silence_thresh=silence_thresh,
            keep_silence=keep_silence
        )

        expected = page["count"] * 2

        if len(chunks) != expected:
            log(f"[WARNING] 分割数異常")
            log(f" expected={expected} actual={len(chunks)}")

        word_number = page["start_number"]

        for i in range(0, len(chunks), 2):

            if i + 1 >= len(chunks):
                break

            combined = chunks[i] + chunks[i + 1]

            outname = f"{word_number}.mp3"
            outpath = os.path.join(temp_dir, outname)

            combined.export(outpath, format="mp3")

            all_word_files.append((word_number, outpath))

            log(f" 作成: {outname}")

            word_number += 1

    # ==========================================
    # 番号順
    # ==========================================

    all_word_files.sort(key=lambda x: x[0])

    if not all_word_files:
        log("ファイルなし")
        return

    min_num = (all_word_files[0][0] // group_size) * group_size + 1
    max_num = all_word_files[-1][0]

    # ==========================================
    # 50個ずつ結合
    # ==========================================

    for start in range(min_num, max_num + 1, group_size):

        end = start + group_size - 1

        combined = AudioSegment.empty()

        found = False

        for num, path in all_word_files:

            if start <= num <= end:
                combined += AudioSegment.from_mp3(path)
                found = True

        if not found:
            continue

        outname = f"{start}-{end}.mp3"
        outpath = os.path.join(output_dir, outname)

        combined.export(outpath, format="mp3")

        log(f"[EXPORT] {outname}")

    log("=== 完了 ===")

# ==========================================
# スレッド実行
# ==========================================

def start_process():
       save_settings()
       thread = threading.Thread(target=process_audio)
       thread.start()

# ==========================================
# ログ
# ==========================================

def log(text):
    log_box.insert(tk.END, text + "\n")
    log_box.see(tk.END)

# ==========================================
# GUI
# ==========================================

root = tk.Tk()
root.title("英単語音源整理ツール")
root.geometry("800x700")

# ------------------------------------------

input_dir_var = tk.StringVar()
output_dir_var = tk.StringVar()
csv_var = tk.StringVar()

min_silence_var = tk.StringVar(value="900")
silence_thresh_var = tk.StringVar(value="-40")
keep_silence_var = tk.StringVar(value="400")
group_size_var = tk.StringVar(value="50")

# ==========================================
# フォルダ選択
# ==========================================

frame = tk.Frame(root)
frame.pack(fill="x", padx=10, pady=5)

tk.Label(frame, text="入力フォルダ").pack(anchor="w")

tk.Entry(frame, textvariable=input_dir_var).pack(fill="x")

tk.Button(
    frame,
    text="選択",
    command=lambda: input_dir_var.set(filedialog.askdirectory())
).pack(anchor="e")

# ==========================================

frame2 = tk.Frame(root)
frame2.pack(fill="x", padx=10, pady=5)

tk.Label(frame2, text="出力フォルダ").pack(anchor="w")

tk.Entry(frame2, textvariable=output_dir_var).pack(fill="x")

tk.Button(
    frame2,
    text="選択",
    command=lambda: output_dir_var.set(filedialog.askdirectory())
).pack(anchor="e")

# ==========================================

frame3 = tk.Frame(root)
frame3.pack(fill="x", padx=10, pady=5)

tk.Label(frame3, text="CSVファイル").pack(anchor="w")

tk.Entry(frame3, textvariable=csv_var).pack(fill="x")

tk.Button(
    frame3,
    text="選択",
    command=lambda: csv_var.set(
        filedialog.askopenfilename(
            filetypes=[("CSV files", "*.csv")]
        )
    )
).pack(anchor="e")

# ==========================================
# 設定
# ==========================================

settings = tk.LabelFrame(root, text="設定")
settings.pack(fill="x", padx=10, pady=10)

tk.Label(settings, text="最小無音(ms)").grid(row=0, column=0)
tk.Entry(settings, textvariable=min_silence_var, width=10).grid(row=0, column=1)

tk.Label(settings, text="無音判定(dB)").grid(row=1, column=0)
tk.Entry(settings, textvariable=silence_thresh_var, width=10).grid(row=1, column=1)

tk.Label(settings, text="残す無音(ms)").grid(row=2, column=0)
tk.Entry(settings, textvariable=keep_silence_var, width=10).grid(row=2, column=1)

tk.Label(settings, text="結合単語数").grid(row=3, column=0)
tk.Entry(settings, textvariable=group_size_var, width=10).grid(row=3, column=1)

# ==========================================
# 実行
# ==========================================

tk.Button(
    root,
    text="実行",
    height=2,
    command=start_process
).pack(fill="x", padx=10, pady=10)

# ==========================================
# ログ
# ==========================================

# ==========================================
# 設定保存
# ==========================================

def save_settings():

    settings = {
        "input_dir": input_dir_var.get(),
        "output_dir": output_dir_var.get(),
        "csv_path": csv_var.get(),
        "min_silence": min_silence_var.get(),
        "silence_thresh": silence_thresh_var.get(),
        "keep_silence": keep_silence_var.get(),
        "group_size": group_size_var.get()
    }

    with open(SETTINGS_FILE, "w", encoding="utf-8") as f:
        json.dump(settings, f, ensure_ascii=False, indent=2)

# ==========================================
# 設定読込
# ==========================================

def load_settings():

    if not os.path.exists(SETTINGS_FILE):
        return

    with open(SETTINGS_FILE, "r", encoding="utf-8") as f:
        settings = json.load(f)

    input_dir_var.set(settings.get("input_dir", ""))
    output_dir_var.set(settings.get("output_dir", ""))
    csv_var.set(settings.get("csv_path", ""))

    min_silence_var.set(settings.get("min_silence", "700"))
    silence_thresh_var.set(settings.get("silence_thresh", "-40"))
    keep_silence_var.set(settings.get("keep_silence", "400"))
    group_size_var.set(settings.get("group_size", "50"))

log_box = scrolledtext.ScrolledText(root, height=20)
log_box.pack(fill="both", expand=True, padx=10, pady=10)

load_settings()
root.mainloop()