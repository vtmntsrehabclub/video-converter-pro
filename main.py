import os
import ffmpeg
import tkinter as tk
from tkinter import filedialog, messagebox
import threading

def convert_video(input_file, output_format):
    """!Функция конвертации, работающая в отдельном потоке."""
    try:
        # Формируем путь для выходного файла в той же папке, что и оригинал
        base_path = os.path.splitext(input_file)[0]
        output_file = f"{base_path}.{output_format}"

        # Проверка на существование файла
        if os.path.exists(output_file):
            if not messagebox.askyesno("Файл существует", f"Файл {os.path.basename(output_file)} уже есть. Перезаписать?"):
                return

        def run_ffmpeg():
            try:
                # Начинаем процесс
                (
                    ffmpeg
                    .input(input_file)
                    .output(output_file)
                    .output(output_file, preset='ultrafast')
                    .run(capture_stdout=True, capture_stderr=True)
                )
                # Передаем вызов окна в главный поток (root)
                root.after(0, lambda: messagebox.showinfo("Готово!", f"Файл успешно сохранен:\n{output_file}"))
            except ffmpeg.Error as e:
                err_msg = e.stderr.decode('utf8')
                root.after(0, lambda: messagebox.showerror("Ошибка FFmpeg", f"Произошла ошибка при обработке:\n{err_msg}"))
            except Exception as e:
                root.after(0, lambda: messagebox.showerror("Ошибка", f"Непредвиденная ошибка: {e}"))

        # Запуск в потоке, чтобы GUI не «зависал»
        thread = threading.Thread(target=run_ffmpeg, daemon=True)
        thread.start()
        messagebox.showinfo("Запуск", "Конвертация началась. Это может занять время в зависимости от размера файла.")

    except Exception as e:
        messagebox.showerror("Ошибка", f"Не удалось начать конвертацию: {e}")

def select_file():
    """Открывает стандартное окно выбора файла."""
    file_path = filedialog.askopenfilename(
        title="Выберите видеофайл",
        filetypes=[
            ("Видео файлы", "*.mp4 *.avi *.mkv *.mov *.webm"),
            ("Все файлы", "*.*")
        ]
    )
    if file_path:
        file_entry.delete(0, tk.END)
        file_entry.insert(0, file_path)

def start_conversion(fmt):
    """Проверяет данные перед запуском конвертации."""
    input_file = file_entry.get()
    if not input_file or not os.path.exists(input_file):
        messagebox.showwarning("Внимание", "Пожалуйста, сначала выберите существующий файл.")
        return
    convert_video(input_file, fmt)

# --- Создание интерфейса ---
root = tk.Tk()
root.title("Video Converter Pro")
root.geometry("500x350")
root.resizable(False, False)

# Основной контейнер с отступами
main_frame = tk.Frame(root, padx=20, pady=20)
main_frame.pack(expand=True, fill="both")

# Секция выбора файла
tk.Label(main_frame, text="1. Выберите исходный файл:", font=("Arial", 10, "bold")).pack(anchor="w")
file_frame = tk.Frame(main_frame)
file_frame.pack(fill="x", pady=10)

file_entry = tk.Entry(file_frame, font=("Arial", 10))
file_entry.pack(side="left", fill="x", expand=True, padx=(0, 5))

btn_browse = tk.Button(file_frame, text="Обзор...", command=select_file)
btn_browse.pack(side="right")

# Секция выбора формата
tk.Label(main_frame, text="2. Выберите целевой формат:", font=("Arial", 10, "bold")).pack(anchor="w", pady=(15, 5))

# Сетка для кнопок форматов
buttons_frame = tk.Frame(main_frame)
buttons_frame.pack(fill="x")

formats = ["mp4", "avi", "mkv", "mov", "webm"]
# Размещаем кнопки в два ряда для красоты
for i, fmt in enumerate(formats):
    btn = tk.Button(
        buttons_frame,
        text=fmt.upper(),
        width=10,
        height=2,
        bg="#f0f0f0",
        command=lambda f=fmt: start_conversion(f)
    )
    btn.grid(row=i // 3, column=i % 3, padx=5, pady=5)


root.mainloop()
