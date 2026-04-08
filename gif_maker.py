import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from PIL import Image, ImageTk, ImageDraw, ImageFilter
import os


class GifMakerApp:
    def __init__(self, root):
        self.root = root
        self.root.title("GIF Maker")
        self.root.geometry("700x620")
        self.root.resizable(True, True)
        self.root.configure(bg="#1e1e2e")

        self.images = []
        self.preview_label = None

        self._build_ui()

    def _build_ui(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("TButton", font=("Segoe UI", 10), padding=6)
        style.configure("Accent.TButton", font=("Segoe UI", 10, "bold"), padding=6,
                        background="#7c3aed", foreground="white")
        style.map("Accent.TButton", background=[("active", "#6d28d9")])

        # Header
        header = tk.Label(self.root, text="GIF Maker", font=("Segoe UI", 20, "bold"),
                          bg="#1e1e2e", fg="#c4b5fd")
        header.pack(pady=(20, 4))

        sub = tk.Label(self.root, text="Upload one or more images to create an animated GIF",
                       font=("Segoe UI", 10), bg="#1e1e2e", fg="#a1a1aa")
        sub.pack(pady=(0, 16))

        # Upload buttons row
        btn_frame = tk.Frame(self.root, bg="#1e1e2e")
        btn_frame.pack(pady=4)

        ttk.Button(btn_frame, text="Add Images", command=self.add_images).pack(side=tk.LEFT, padx=6)
        ttk.Button(btn_frame, text="Clear All", command=self.clear_images).pack(side=tk.LEFT, padx=6)

        # Image list box
        list_frame = tk.Frame(self.root, bg="#1e1e2e")
        list_frame.pack(fill=tk.BOTH, padx=20, pady=8)

        tk.Label(list_frame, text="Selected Images", font=("Segoe UI", 9, "bold"),
                 bg="#1e1e2e", fg="#a1a1aa").pack(anchor="w")

        lb_container = tk.Frame(list_frame, bg="#2a2a3e", relief="flat", bd=1)
        lb_container.pack(fill=tk.BOTH, expand=True)

        scrollbar = tk.Scrollbar(lb_container)
        scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        self.listbox = tk.Listbox(lb_container, yscrollcommand=scrollbar.set,
                                  bg="#2a2a3e", fg="#e4e4e7", selectbackground="#7c3aed",
                                  font=("Segoe UI", 9), height=7, bd=0, highlightthickness=0)
        self.listbox.pack(fill=tk.BOTH, expand=True, padx=4, pady=4)
        scrollbar.config(command=self.listbox.yview)

        list_btn_frame = tk.Frame(self.root, bg="#1e1e2e")
        list_btn_frame.pack(pady=2)
        ttk.Button(list_btn_frame, text="Move Up", command=self.move_up).pack(side=tk.LEFT, padx=4)
        ttk.Button(list_btn_frame, text="Move Down", command=self.move_down).pack(side=tk.LEFT, padx=4)
        ttk.Button(list_btn_frame, text="Remove Selected", command=self.remove_selected).pack(side=tk.LEFT, padx=4)

        # Settings
        settings_frame = tk.LabelFrame(self.root, text=" Settings ", font=("Segoe UI", 9),
                                       bg="#1e1e2e", fg="#a1a1aa", bd=1,
                                       relief="groove", padx=10, pady=8)
        settings_frame.pack(fill=tk.X, padx=20, pady=8)

        # Frame delay
        row1 = tk.Frame(settings_frame, bg="#1e1e2e")
        row1.pack(fill=tk.X, pady=3)

        tk.Label(row1, text="Frame Delay (ms):", font=("Segoe UI", 9),
                 bg="#1e1e2e", fg="#e4e4e7", width=20, anchor="w").pack(side=tk.LEFT)
        self.delay_var = tk.IntVar(value=200)
        delay_spin = tk.Spinbox(row1, from_=50, to=5000, increment=50,
                                textvariable=self.delay_var, width=8,
                                bg="#2a2a3e", fg="#e4e4e7", buttonbackground="#3a3a5e",
                                font=("Segoe UI", 9))
        delay_spin.pack(side=tk.LEFT, padx=6)

        # Loop count
        tk.Label(row1, text="Loop count (0=∞):", font=("Segoe UI", 9),
                 bg="#1e1e2e", fg="#e4e4e7", width=18, anchor="w").pack(side=tk.LEFT, padx=(20, 0))
        self.loop_var = tk.IntVar(value=0)
        loop_spin = tk.Spinbox(row1, from_=0, to=100, textvariable=self.loop_var, width=6,
                               bg="#2a2a3e", fg="#e4e4e7", buttonbackground="#3a3a5e",
                               font=("Segoe UI", 9))
        loop_spin.pack(side=tk.LEFT, padx=6)

        # Resize options
        row2 = tk.Frame(settings_frame, bg="#1e1e2e")
        row2.pack(fill=tk.X, pady=3)

        tk.Label(row2, text="Output Size:", font=("Segoe UI", 9),
                 bg="#1e1e2e", fg="#e4e4e7", width=20, anchor="w").pack(side=tk.LEFT)
        self.size_var = tk.StringVar(value="Original")
        sizes = ["Original", "320x240", "480x360", "640x480", "800x600"]
        size_menu = ttk.Combobox(row2, textvariable=self.size_var, values=sizes,
                                 width=12, state="readonly", font=("Segoe UI", 9))
        size_menu.pack(side=tk.LEFT, padx=6)

        # Single-image effect
        tk.Label(row2, text="Single-image Effect:", font=("Segoe UI", 9),
                 bg="#1e1e2e", fg="#e4e4e7", width=18, anchor="w").pack(side=tk.LEFT, padx=(20, 0))
        self.effect_var = tk.StringVar(value="Zoom In")
        effects = ["Zoom In", "Zoom Out", "Bounce", "Fade In", "Slide Right", "Rotate"]
        effect_menu = ttk.Combobox(row2, textvariable=self.effect_var, values=effects,
                                   width=12, state="readonly", font=("Segoe UI", 9))
        effect_menu.pack(side=tk.LEFT, padx=6)

        # Generate button
        gen_frame = tk.Frame(self.root, bg="#1e1e2e")
        gen_frame.pack(pady=12)

        gen_btn = tk.Button(gen_frame, text="Generate GIF", font=("Segoe UI", 12, "bold"),
                            bg="#7c3aed", fg="white", activebackground="#6d28d9",
                            activeforeground="white", relief="flat", padx=20, pady=8,
                            cursor="hand2", command=self.generate_gif)
        gen_btn.pack()

        # Status bar
        self.status_var = tk.StringVar(value="Ready — add images to get started.")
        status = tk.Label(self.root, textvariable=self.status_var,
                          font=("Segoe UI", 9), bg="#12121e", fg="#71717a",
                          anchor="w", padx=10)
        status.pack(fill=tk.X, side=tk.BOTTOM)

    # ------------------------------------------------------------------ helpers
    def _set_status(self, msg, color="#71717a"):
        self.status_var.set(msg)
        # find status label and update color
        for w in self.root.winfo_children():
            if isinstance(w, tk.Label) and w.cget("textvariable") == str(self.status_var):
                w.configure(fg=color)

    def add_images(self):
        paths = filedialog.askopenfilenames(
            title="Select Images",
            filetypes=[("Image files", "*.png *.jpg *.jpeg *.bmp *.webp *.tiff *.gif")]
        )
        for p in paths:
            if p not in self.images:
                self.images.append(p)
                self.listbox.insert(tk.END, os.path.basename(p))
        self._set_status(f"{len(self.images)} image(s) loaded.")

    def clear_images(self):
        self.images.clear()
        self.listbox.delete(0, tk.END)
        self._set_status("All images cleared.")

    def remove_selected(self):
        sel = self.listbox.curselection()
        for index in reversed(sel):
            self.images.pop(index)
            self.listbox.delete(index)
        self._set_status(f"{len(self.images)} image(s) remaining.")

    def move_up(self):
        sel = self.listbox.curselection()
        if not sel or sel[0] == 0:
            return
        i = sel[0]
        self.images[i - 1], self.images[i] = self.images[i], self.images[i - 1]
        self.listbox.delete(i - 1, i)
        self.listbox.insert(i - 1, os.path.basename(self.images[i - 1]))
        self.listbox.insert(i, os.path.basename(self.images[i]))
        self.listbox.select_set(i - 1)

    def move_down(self):
        sel = self.listbox.curselection()
        if not sel or sel[0] == len(self.images) - 1:
            return
        i = sel[0]
        self.images[i], self.images[i + 1] = self.images[i + 1], self.images[i]
        self.listbox.delete(i, i + 1)
        self.listbox.insert(i, os.path.basename(self.images[i]))
        self.listbox.insert(i + 1, os.path.basename(self.images[i + 1]))
        self.listbox.select_set(i + 1)

    # ------------------------------------------------------------------ image processing
    def _load_and_resize(self, path, size):
        img = Image.open(path).convert("RGBA")
        if size != "Original":
            w, h = map(int, size.split("x"))
            img = img.resize((w, h), Image.LANCZOS)
        return img

    def _normalize_size(self, frames):
        """Make all frames the same size (use first frame's dimensions)."""
        w, h = frames[0].size
        return [f.resize((w, h), Image.LANCZOS) for f in frames]

    def _apply_effect(self, img, effect, frame_count=12):
        """Generate animated frames from a single image."""
        frames = []
        w, h = img.size

        for i in range(frame_count):
            t = i / (frame_count - 1)  # 0.0 → 1.0

            if effect == "Zoom In":
                scale = 1.0 + 0.3 * t
                new_w, new_h = int(w * scale), int(h * scale)
                frame = img.resize((new_w, new_h), Image.LANCZOS)
                left = (new_w - w) // 2
                top = (new_h - h) // 2
                frame = frame.crop((left, top, left + w, top + h))

            elif effect == "Zoom Out":
                scale = 1.3 - 0.3 * t
                new_w, new_h = int(w * scale), int(h * scale)
                frame = img.resize((new_w, new_h), Image.LANCZOS)
                left = (new_w - w) // 2
                top = (new_h - h) // 2
                frame = frame.crop((left, top, left + w, top + h))

            elif effect == "Bounce":
                import math
                offset = int(20 * abs(math.sin(t * math.pi * 2)))
                frame = Image.new("RGBA", (w, h), (0, 0, 0, 0))
                frame.paste(img, (0, -offset), img)

            elif effect == "Fade In":
                frame = img.copy()
                alpha = frame.split()[3]
                alpha = alpha.point(lambda p: int(p * t))
                frame.putalpha(alpha)
                bg = Image.new("RGBA", (w, h), (30, 30, 46, 255))
                bg.paste(frame, mask=frame)
                frame = bg

            elif effect == "Slide Right":
                offset = int(w * (1 - t))
                frame = Image.new("RGBA", (w, h), (30, 30, 46, 255))
                frame.paste(img, (-offset, 0), img)

            elif effect == "Rotate":
                angle = 360 * t
                frame = img.rotate(-angle, expand=False, resample=Image.BICUBIC)

            else:
                frame = img.copy()

            frames.append(frame.convert("RGB"))

        return frames

    # ------------------------------------------------------------------ generate
    def generate_gif(self):
        if not self.images:
            messagebox.showwarning("No Images", "Please add at least one image first.")
            return

        save_path = filedialog.asksaveasfilename(
            defaultextension=".gif",
            filetypes=[("GIF file", "*.gif")],
            title="Save GIF As"
        )
        if not save_path:
            return

        self._set_status("Generating GIF...", "#a78bfa")
        self.root.update_idletasks()

        try:
            size_val = self.size_var.get()
            delay = self.delay_var.get()
            loop = self.loop_var.get()

            if len(self.images) == 1:
                img = self._load_and_resize(self.images[0], size_val)
                effect = self.effect_var.get()
                frames = self._apply_effect(img, effect)
            else:
                frames = [self._load_and_resize(p, size_val).convert("RGB")
                          for p in self.images]
                frames = self._normalize_size(frames)

            frames[0].save(
                save_path,
                save_all=True,
                append_images=frames[1:],
                duration=delay,
                loop=loop,
                optimize=True
            )

            self._set_status(f"GIF saved: {os.path.basename(save_path)}", "#4ade80")
            messagebox.showinfo("Success", f"GIF created successfully!\n{save_path}")

        except Exception as exc:
            self._set_status(f"Error: {exc}", "#f87171")
            messagebox.showerror("Error", f"Failed to generate GIF:\n{exc}")


if __name__ == "__main__":
    root = tk.Tk()
    app = GifMakerApp(root)
    root.mainloop()
