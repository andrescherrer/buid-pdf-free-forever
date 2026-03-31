#!/usr/bin/env python3
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from merge_pdfs import merge_pdfs

try:
    from tkinterdnd2 import DND_FILES, TkinterDnD
except ImportError:
    DND_FILES = None
    TkinterDnD = None


def parse_drop_files(raw_data: str) -> list[str]:
    files = []
    token = ""
    inside_braces = False

    for char in raw_data:
        if char == "{":
            inside_braces = True
            continue
        if char == "}":
            inside_braces = False
            if token:
                files.append(token)
                token = ""
            continue
        if char == " " and not inside_braces:
            if token:
                files.append(token)
                token = ""
            continue
        token += char

    if token:
        files.append(token)

    return files


class App:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Juntar PDFs")
        self.root.geometry("700x460")

        self.files: list[str] = []
        self.status_var = tk.StringVar(value="Adicione arquivos PDF.")

        self.build_ui()

    def build_ui(self) -> None:
        container = ttk.Frame(self.root, padding=12)
        container.pack(fill="both", expand=True)

        info = ttk.Label(
            container,
            text="Arraste e solte PDFs na lista ou clique em 'Adicionar PDFs'.",
        )
        info.pack(anchor="w", pady=(0, 8))

        self.listbox = tk.Listbox(container, selectmode=tk.EXTENDED)
        self.listbox.pack(fill="both", expand=True)

        if DND_FILES is not None:
            self.listbox.drop_target_register(DND_FILES)
            self.listbox.dnd_bind("<<Drop>>", self.on_drop)

        actions = ttk.Frame(container)
        actions.pack(fill="x", pady=10)

        ttk.Button(actions, text="Adicionar PDFs", command=self.add_files).pack(
            side="left", padx=(0, 6)
        )
        ttk.Button(actions, text="Remover selecionados", command=self.remove_selected).pack(
            side="left", padx=6
        )
        ttk.Button(actions, text="Limpar lista", command=self.clear_files).pack(
            side="left", padx=6
        )
        ttk.Button(actions, text="Subir", command=self.move_up).pack(side="right", padx=6)
        ttk.Button(actions, text="Descer", command=self.move_down).pack(side="right", padx=6)

        footer = ttk.Frame(container)
        footer.pack(fill="x")

        ttk.Label(footer, textvariable=self.status_var).pack(side="left")
        ttk.Button(footer, text="Gerar PDF unificado", command=self.export).pack(side="right")

    def add_files(self) -> None:
        selected = filedialog.askopenfilenames(
            title="Selecionar arquivos PDF",
            filetypes=[("PDF", "*.pdf")],
        )
        self.add_unique_files(selected)

    def on_drop(self, event: tk.Event) -> None:
        dropped = parse_drop_files(event.data)
        self.add_unique_files(dropped)

    def add_unique_files(self, new_files) -> None:
        added = 0
        for file_path in new_files:
            path = str(Path(file_path))
            if Path(path).suffix.lower() != ".pdf":
                continue
            if path not in self.files:
                self.files.append(path)
                self.listbox.insert(tk.END, path)
                added += 1
        self.status_var.set(f"{len(self.files)} arquivo(s) na lista. {added} novo(s).")

    def remove_selected(self) -> None:
        selected = list(self.listbox.curselection())
        if not selected:
            return
        for index in reversed(selected):
            del self.files[index]
            self.listbox.delete(index)
        self.status_var.set(f"{len(self.files)} arquivo(s) na lista.")

    def clear_files(self) -> None:
        self.files.clear()
        self.listbox.delete(0, tk.END)
        self.status_var.set("Lista limpa.")

    def move_up(self) -> None:
        selected = list(self.listbox.curselection())
        if not selected or selected[0] == 0:
            return
        for index in selected:
            self.files[index - 1], self.files[index] = self.files[index], self.files[index - 1]
            text = self.listbox.get(index)
            self.listbox.delete(index)
            self.listbox.insert(index - 1, text)
        self.listbox.selection_clear(0, tk.END)
        for index in selected:
            self.listbox.selection_set(index - 1)

    def move_down(self) -> None:
        selected = list(self.listbox.curselection())
        if not selected or selected[-1] == len(self.files) - 1:
            return
        for index in reversed(selected):
            self.files[index + 1], self.files[index] = self.files[index], self.files[index + 1]
            text = self.listbox.get(index)
            self.listbox.delete(index)
            self.listbox.insert(index + 1, text)
        self.listbox.selection_clear(0, tk.END)
        for index in selected:
            self.listbox.selection_set(index + 1)

    def export(self) -> None:
        if not self.files:
            messagebox.showwarning("Atencao", "Adicione pelo menos um arquivo PDF.")
            return

        output = filedialog.asksaveasfilename(
            title="Salvar PDF unificado",
            defaultextension=".pdf",
            filetypes=[("PDF", "*.pdf")],
            initialfile="unificado.pdf",
        )
        if not output:
            return

        try:
            merge_pdfs(self.files, output)
        except Exception as exc:  # Keep GUI feedback user-friendly.
            messagebox.showerror("Erro", str(exc))
            self.status_var.set("Falha ao gerar PDF.")
            return

        self.status_var.set(f"PDF gerado: {output}")
        messagebox.showinfo("Sucesso", f"PDF gerado com sucesso:\n{output}")


def main() -> None:
    root = TkinterDnD.Tk() if TkinterDnD is not None else tk.Tk()
    app = App(root)
    if TkinterDnD is None:
        app.status_var.set(
            "Instale tkinterdnd2 para arrastar/soltar. O resto funciona normalmente."
        )
    root.mainloop()


if __name__ == "__main__":
    main()
