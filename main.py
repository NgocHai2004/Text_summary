import asyncio
import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
from googletrans import Translator
from transformers import AutoTokenizer, AutoModelForSeq2SeqLM
import threading

model_name = "Falconsai/text_summarization"
tokenizer = AutoTokenizer.from_pretrained(model_name)
model = AutoModelForSeq2SeqLM.from_pretrained(model_name)


class TextSummarizerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("Text Summarizer - Tóm Tắt Văn Bản")
        self.root.geometry("900x700")
        self.root.configure(bg="#1a1a2e")
        
        self.setup_styles()
        self.create_widgets()
    
    def setup_styles(self):
        style = ttk.Style()
        style.theme_use('clam')
        
        style.configure("Title.TLabel", 
                       background="#1a1a2e", 
                       foreground="#edf2f4", 
                       font=("Segoe UI", 24, "bold"))
        
        style.configure("Subtitle.TLabel",
                       background="#1a1a2e",
                       foreground="#8d99ae",
                       font=("Segoe UI", 11))
        
        style.configure("TFrame", background="#1a1a2e")
        
        style.configure("TLabel",
                       background="#1a1a2e",
                       foreground="#edf2f4",
                       font=("Segoe UI", 11))
        
        style.configure("TRadiobutton",
                       background="#1a1a2e",
                       foreground="#edf2f4",
                       font=("Segoe UI", 10))
        
        style.configure("Accent.TButton",
                       font=("Segoe UI", 12, "bold"),
                       padding=(20, 10))
        
        style.map("Accent.TButton",
                 background=[("active", "#4361ee"), ("!active", "#3a0ca3")],
                 foreground=[("active", "#ffffff"), ("!active", "#ffffff")])
    
    def create_widgets(self):
        main_frame = ttk.Frame(self.root, padding=20)
        main_frame.pack(fill=tk.BOTH, expand=True)
        
        title_label = ttk.Label(main_frame, text="Text Summarizer", style="Title.TLabel")
        title_label.pack(pady=(0, 5))
        
        subtitle_label = ttk.Label(main_frame, 
                                   text="Tóm tắt văn bản với AI - Hỗ trợ tiếng Anh và tiếng Việt",
                                   style="Subtitle.TLabel")
        subtitle_label.pack(pady=(0, 20))
        
        lang_frame = ttk.Frame(main_frame)
        lang_frame.pack(fill=tk.X, pady=(0, 15))
        
        ttk.Label(lang_frame, text="Chọn ngôn ngữ:", font=("Segoe UI", 12, "bold")).pack(anchor=tk.W)
        
        self.lang_var = tk.StringVar(value="vi_to_vi")
        
        lang_options_frame = ttk.Frame(lang_frame)
        lang_options_frame.pack(fill=tk.X, pady=10)
        
        languages = [
            ("Việt - Việt", "vi_to_vi"),
            ("Việt - Anh", "vi_to_en"),
            ("Anh - Việt", "en_to_vi"),
            ("Anh - Anh", "en_to_en"),
        ]
        
        for text, value in languages:
            rb = ttk.Radiobutton(lang_options_frame, text=text, value=value, 
                                variable=self.lang_var, style="TRadiobutton")
            rb.pack(side=tk.LEFT, padx=15)
        
        input_frame = ttk.Frame(main_frame)
        input_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        ttk.Label(input_frame, text="Văn bản đầu vào:", font=("Segoe UI", 11, "bold")).pack(anchor=tk.W)
        
        self.input_text = scrolledtext.ScrolledText(
            input_frame, 
            height=8, 
            font=("Segoe UI", 11),
            bg="#16213e",
            fg="#edf2f4",
            insertbackground="#edf2f4",
            wrap=tk.WORD,
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.input_text.pack(fill=tk.BOTH, expand=True, pady=5)
        
        btn_frame = ttk.Frame(main_frame)
        btn_frame.pack(pady=15)
        
        self.summarize_btn = tk.Button(
            btn_frame,
            text="Tóm Tắt",
            font=("Segoe UI", 12, "bold"),
            bg="#4361ee",
            fg="white",
            activebackground="#3a0ca3",
            activeforeground="white",
            relief=tk.FLAT,
            padx=30,
            pady=10,
            cursor="hand2",
            command=self.start_summarize
        )
        self.summarize_btn.pack(side=tk.LEFT, padx=10)
        
        self.clear_btn = tk.Button(
            btn_frame,
            text="Xóa",
            font=("Segoe UI", 12, "bold"),
            bg="#e63946",
            fg="white",
            activebackground="#c1121f",
            activeforeground="white",
            relief=tk.FLAT,
            padx=30,
            pady=10,
            cursor="hand2",
            command=self.clear_all
        )
        self.clear_btn.pack(side=tk.LEFT, padx=10)
        
        output_frame = ttk.Frame(main_frame)
        output_frame.pack(fill=tk.BOTH, expand=True, pady=10)
        
        ttk.Label(output_frame, text="Kết quả tóm tắt:", font=("Segoe UI", 11, "bold")).pack(anchor=tk.W)
        
        self.output_text = scrolledtext.ScrolledText(
            output_frame,
            height=8,
            font=("Segoe UI", 11),
            bg="#16213e",
            fg="#00f5d4",
            insertbackground="#edf2f4",
            wrap=tk.WORD,
            relief=tk.FLAT,
            padx=10,
            pady=10
        )
        self.output_text.pack(fill=tk.BOTH, expand=True, pady=5)
        
        self.status_var = tk.StringVar(value="Sẵn sàng")
        self.status_label = ttk.Label(main_frame, textvariable=self.status_var, 
                                      font=("Segoe UI", 10), foreground="#8d99ae")
        self.status_label.pack(anchor=tk.W, pady=(10, 0))
    
    def start_summarize(self):
        input_text = self.input_text.get("1.0", tk.END).strip()
        if not input_text:
            messagebox.showwarning("Cảnh báo", "Vui lòng nhập văn bản cần tóm tắt!")
            return
        
        self.summarize_btn.config(state=tk.DISABLED)
        self.status_var.set("Đang xử lý...")
        
        thread = threading.Thread(target=self.run_summarize, args=(input_text,))
        thread.start()
    
    def run_summarize(self, input_text):
        try:
            lang_mode = self.lang_var.get()
            result = asyncio.run(self.summarize_text(input_text, lang_mode))
            
            self.root.after(0, lambda: self.display_result(result))
        except Exception as e:
            self.root.after(0, lambda: self.show_error(str(e)))
    
    async def summarize_text(self, input_text, lang_mode):
        translator = Translator()
        
        if lang_mode == "vi_to_vi":
            result = await translator.translate(input_text, dest="en")
            text_to_summarize = result.text
            target_lang = "vi"
        elif lang_mode == "vi_to_en":
            result = await translator.translate(input_text, dest="en")
            text_to_summarize = result.text
            target_lang = "en"
        elif lang_mode == "en_to_vi":
            text_to_summarize = input_text
            target_lang = "vi"
        else:
            text_to_summarize = input_text
            target_lang = "en"
        
        inputs = tokenizer(text_to_summarize, return_tensors="pt", max_length=512, truncation=True)
        summary_ids = model.generate(inputs["input_ids"], max_length=150, min_length=40, do_sample=False)
        summary_text = tokenizer.decode(summary_ids[0], skip_special_tokens=True)
        
        if target_lang == "vi":
            result = await translator.translate(summary_text, dest="vi")
            return result.text
        else:
            return summary_text
    
    def display_result(self, result):
        self.output_text.delete("1.0", tk.END)
        self.output_text.insert("1.0", result)
        self.status_var.set("Hoàn thành!")
        self.summarize_btn.config(state=tk.NORMAL)
    
    def show_error(self, error):
        messagebox.showerror("Lỗi", f"Có lỗi xảy ra: {error}")
        self.status_var.set("Lỗi")
        self.summarize_btn.config(state=tk.NORMAL)
    
    def clear_all(self):
        self.input_text.delete("1.0", tk.END)
        self.output_text.delete("1.0", tk.END)
        self.status_var.set("Sẵn sàng")


if __name__ == "__main__":
    root = tk.Tk()
    app = TextSummarizerApp(root)
    root.mainloop()
