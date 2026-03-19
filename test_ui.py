import tkinter as tk
from tkinter import filedialog, messagebox
import os

def show_file_page():
    name = name_entry.get().strip()
    if not name:
        messagebox.showwarning("입력 오류", "이름을 입력해주세요.")
        return  # 이름이 비어있으면 진행하지 않음
    
    root.title("파일 업로드")
    name_page.pack_forget()
    file_page.pack()
    greeting_label.config(text=f"{name}(으)로 시작합니다.")

def go_back():
    root.title("로그인 페이지")
    file_page.pack_forget()
    name_page.pack()

def open_file():
    file_path = filedialog.askopenfilename()

    if file_path:
        file_name = os.path.basename(file_path)
        file_label.config(text=f"선택한 파일: {file_name}")

def update_greeting(*args):
    name = name_var.get().strip()
    greeting_label.config(text=f"{name}(으)로 시작합니다.")

def main():
    global root, name_page, file_page, name_var, name_entry, greeting_label, file_label

    root = tk.Tk()
    root.title("로그인 페이지")
    root.geometry("400x300")

    # 첫 번째 페이지 (이름 입력)
    name_page = tk.Frame(root)
    tk.Label(name_page, text="이름을 입력하세요:").pack(pady=10)
    name_var = tk.StringVar()
    name_var.trace_add("write", update_greeting)  # 한글 입력 실시간 반영
    name_entry = tk.Entry(name_page, textvariable=name_var)
    name_entry.pack(pady=5)
    tk.Button(name_page, text="확인", command=show_file_page).pack()
    name_page.pack()

    # 두 번째 페이지 (파일 추가)
    file_page = tk.Frame(root)
    greeting_label = tk.Label(file_page, text="")
    greeting_label.pack(pady=10)
    file_label = tk.Label(file_page, text="파일을 추가하세요.")
    file_label.pack()

    button_frame = tk.Frame(file_page)
    tk.Button(button_frame, text="파일 넣기", command=open_file).pack(side=tk.LEFT,padx=5)
    tk.Button(button_frame, text="파일 일차성 검사", command=open_file).pack(side=tk.LEFT,padx=5)
    button_frame.pack(pady=5)

    button_frame_2 = tk.Frame(file_page)
    tk.Button(button_frame_2, text="취소", command=go_back).pack(side=tk.BOTTOM,pady=5)
    button_frame_2.pack(side=tk.LEFT, padx=(74, 50))  # 왼쪽 여백을 없애고 오른쪽으로만 여백 추가
    button_frame_2.pack(pady=5, anchor="w")  

    root.mainloop()

if __name__ == "__main__":
    main()
