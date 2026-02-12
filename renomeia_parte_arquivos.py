#!/usr/bin/python3
from csv import Sniffer
from pathlib import Path
import shutil
from tkinter import Tk, Button, Frame, Label, filedialog, messagebox, ttk, IntVar, Text, END
from threading import Thread


FONT=("Arial", 14, "bold")
GEOMETRY = "680x700"


class Worker(Thread):
    def __init__(self, fn, *args, **kwargs):
        super().__init__()
        self.fn = fn
        self.args = args
        self.kwargs = kwargs

    def run(self):
        self.fn(*self.args, **self.kwargs)
        del self.fn, self.args, self.kwargs


class App(Tk):
    def __init__(self):
        super().__init__()
        self.title("Seleciona tuas coisas ai, vai, CuUuida!")
        self.config(bg="skyblue")
        self.geometry(GEOMETRY)
        self.progress = IntVar()
        frame_run = Frame(self, bg="skyblue")
        self.l0 = Label(self, text="Selecione o arquivo csv", font=FONT)
        self.l1 = Label(self, text="Selecione a pasta com arquivos", font=FONT)
        self.l2 = Label(self, text="0%", font=FONT)
        self.btn0 = Button(self, text="-", font=FONT, command=self.select_csv)
        self.btn1 = Button(self, text="-", font=FONT, command=self.select_folder)
        self.btn2 = Button(frame_run, text="Copia arquivos", font=FONT, command=lambda: Worker(self.copy_file, self.btn2).start())
        self.btn3 = Button(frame_run, text="Renomeia arquivos", font=FONT, command=lambda: Worker(self.copy_file, self.btn3).start())
        self.text_log = Text(self, height=8)
        self.pbar = ttk.Progressbar(self, maximum=100, variable=self.progress)
        self.progress.set(0)

        self.l0.pack(padx=10, pady=10, expand=True, fill="both")
        self.btn0.pack(expand=True, fill="both", padx=10, pady=10)
        self.separator(self).pack(fill="x")
        self.l1.pack(padx=10, pady=10, expand=True, fill="both")
        self.btn1.pack(expand=True, fill="both", padx=10, pady=10)
        self.separator(self).pack(fill="x")
        self.btn1.pack(expand=True, fill="both", padx=10, pady=10)
        frame_run.pack(expand=True, fill="both", padx=10, pady=10)
        self.btn2.pack(expand=True, side="left", fill="both", padx=10, pady=10)
        self.btn3.pack(expand=True, side="right", fill="both", padx=10, pady=10)
        self.text_log.pack(expand=True, fill="both", padx=10, pady=10)
        self.pbar.pack(expand=True, side="left", fill="both", padx=10, pady=10)
        self.l2.pack(expand=True, side="right", fill="both", padx=10, pady=10)

    def copy_file(self, widget):
        if self.btn2["text"] == "-" or self.btn3["text"] == "-":
            messagebox.showwarning(title="Seleciona as coisas", message="Precisa selecionar o arquivo csv e a pasta com os arquivos para renomear")
        else:
            try:
                self.btn0["state"] = "disable"
                self.btn1["state"] = "disable"
                self.btn2["state"] = "disable"
                self.btn3["state"] = "disable"
                delimiter = ","
                delimiter = Sniffer().sniff(open(self.btn0["text"]).read(5000)).delimiter
                count = 0
                to_edit = []
                with open(self.btn0["text"]) as fr:
                    self.text_log.insert(END, "Verificando se os arquivos existem...\n")
                    for line in fr:
                        fields = line.strip().split(delimiter)
                        for file_fastq_gz in Path(self.btn1["text"]).iterdir():
                            if fields[0] in file_fastq_gz.name:
                                new_file = file_fastq_gz.name.replace(fields[0], fields[1])
                                to_edit.append((file_fastq_gz, file_fastq_gz.parent / new_file))
                                del file_fastq_gz, new_file
                for file_fastq_gz, new_file in to_edit:
                    if widget["text"] == self.btn2["text"]:
                        self.text_log.insert(END, f"Copiando: {file_fastq_gz} => {new_file}\n")
                        shutil.copyfile(file_fastq_gz, file_fastq_gz.parent / new_file)
                    if widget["text"] == self.btn3["text"]:
                        self.text_log.insert(END, f"Renomeando: {file_fastq_gz} => {new_file}\n")
                        shutil.move(file_fastq_gz, file_fastq_gz.parent / new_file)
                    count += 1
                    self.update_label(int((count / len(to_edit)) * 100))
                    self.update_idletasks()
                msg = f"{count} arquivos foram renomeados" if count else "Não achou nada oh"
                title = "Oh..." if msg == "Não achou nada oh" else "Deu bom!!!"
                messagebox.showinfo(title=title, message=msg)
                self.progress.set(0)
                self.text_log.delete('1.0', END)
            except FileNotFoundError:
                messagebox.showerror(
                    title="Não achou a pasta",
                    message="Por alguma razão misteriosa (escrita ou localização) a pasta não foi encontrada 👀"
                )

    def update_label(self, perc):
        self.progress.set(perc)
        self.l2["text"] = str(perc) + "%"
        if str(perc) + "%" == "100%":
            self.l2["text"] = "0%"
            self.btn0["state"] = "normal"
            self.btn1["state"] = "normal"
            self.btn2["state"] = "normal"
            self.btn3["state"] = "normal"


    def separator(self, widget):
        return Label(widget, text="", bg="skyblue", height=1)

    def select_csv(self):
        if (file_csv := filedialog.askopenfile(
            title="Selecione o arquivo com a lista de nomes",
            filetypes=[("Arquivo csv", "*.csv")],
            # initialdir=Path().home()
            )
        ) is not None:
            self.btn0["text"] = file_csv.name

    def select_folder(self):
        if (folder := filedialog.askdirectory(
            title="Seleciona a pasta com os arquivos p/ renomear",
            # initialdir=Path().home()
            )
        ) not in [None, (), "", " "]:
            self.btn1["text"] = folder


def main():
    app = App()
    app.mainloop()


if __name__ == "__main__":
    main()
