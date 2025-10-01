import tkinter as tk
from tkinter.scrolledtext import ScrolledText
from pyshell import parser, executor, state

class ShellGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("PyShell GUI")
        self.root.geometry("800x500")

        # Output text area
        self.output = ScrolledText(root, wrap=tk.WORD, state="disabled", font=("Consolas", 11))
        self.output.pack(expand=True, fill="both")

        # Input entry
        self.input_var = tk.StringVar()
        self.entry = tk.Entry(root, textvariable=self.input_var, font=("Consolas", 11))
        self.entry.pack(fill="x")
        self.entry.bind("<Return>", self.run_command)

        # Show initial prompt
        self.write_output(f"{state.PROMPT}", newline=False)

    def write_output(self, text, newline=True):
        self.output.configure(state="normal")
        self.output.insert(tk.END, text + ("\n" if newline else ""))
        self.output.see(tk.END)
        self.output.configure(state="disabled")

    def run_command(self, event=None):
        line = self.input_var.get().strip()
        self.input_var.set("")

        if not line:
            self.write_output(f"{state.PROMPT}", newline=False)
            return

        # Show command entered
        self.write_output(line)

        state.history.append(line)
        segments = parser.parse_command(line)
        if not segments:
            self.write_output(f"{state.PROMPT}", newline=False)
            return

        # Capture stdout/stderr
        import io, sys
        old_stdout, old_stderr = sys.stdout, sys.stderr
        sys.stdout, sys.stderr = io.StringIO(), io.StringIO()

        try:
            executor.run_pipeline(segments)
        except Exception as e:
            self.write_output(f"Error: {e}")

        # Collect output
        out, err = sys.stdout.getvalue(), sys.stderr.getvalue()
        if out: self.write_output(out.strip())
        if err: self.write_output(err.strip())

        # Reset stdout/stderr
        sys.stdout, sys.stderr = old_stdout, old_stderr

        # Show prompt again
        self.write_output(f"{state.PROMPT}", newline=False)

def start_gui():
    root = tk.Tk()
    gui = ShellGUI(root)
    root.mainloop()
