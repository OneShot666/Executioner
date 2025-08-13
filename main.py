from pathlib import Path
from datetime import datetime
from tkinter import filedialog, messagebox, scrolledtext, ttk
from tkinter import *
from PIL import Image
import importlib.util
import subprocess
import threading
import shutil
import stat
import sys
import os
import re

""" Auto-imported by ProjectMaker """


# [v0.0.1] Make basic function (interface -> use tkinter)
# [v0.0.2] Look how to use python to make .py into .exe
# [v0.0.3] Allow user to enter the path of a project and its main file
# [v0.0.4] Transform a test project into an executable + can use .ico file as icon for .exe
# [v0.0.5] Fix import bug and other problems
# [v0.0.6] Add automatization functions (main.py, icon, spec file)
# [v0.0.7] Add an undo button + go to project button
# [v0.0.8] Create log function (with name, date, hour, downloads and errors)
# ... [v1.0.0] Make documentations and use project on itself
class Executioner:
    def __init__(self):
        # Project data
        self.name =     "Executioner"
        self.creator =  "One Shot"
        self.version =  "v0.0.8"
        self.birthday = "04/08/12025"
        # Window data
        self.root = Tk()
        self.root.title(self.name)
        self.root.geometry("500x340")
        self.progress = None
        # Icon data
        self.icon_format = ".ico"
        # Log data
        self.log_file = None
        self.console =  None
        # Path & file data
        self.is_icon =      BooleanVar()
        self.project_path = StringVar()
        self.main_file =    StringVar()
        self.icon_path =    StringVar()
        # Based functions
        self.create_ui()
        self.run()

    def create_ui(self):                                                        # Create UI data (entry & buttons)
        # Project path entry
        Frame1 = Frame(self.root)
        Frame1.pack()
        Label(Frame1, text="Project path:").pack(pady=5)
        Entry(Frame1, textvariable=self.project_path, width=40).pack(side=LEFT)
        Button(Frame1, text="Browse", command=self.browse_project).pack(side=LEFT, padx=5)
        # Main file path entry
        Frame2 = Frame(self.root)
        Frame2.pack()
        Label(Frame2, text="Main file:").pack(pady=5)
        Entry(Frame2, textvariable=self.main_file, width=40).pack(side=LEFT)
        Button(Frame2, text="Browse", command=self.browse_file).pack(side=LEFT, padx=5)
        Checkbutton(self.root, text="Add icon", variable=self.is_icon, command=self.toggle_icon).pack(pady=5)
        # Icon path entry
        Frame3 = Frame(self.root)
        Frame3.pack()
        Entry(Frame3, textvariable=self.icon_path, width=40, state=DISABLED).pack(side=LEFT)
        Button(Frame3, text="Browse icon", command=self.browse_icon, state=DISABLED).pack(side=LEFT, padx=5)
        # Progress bar
        self.progress = ttk.Progressbar(self.root, orient=HORIZONTAL, length=400, mode='indeterminate')
        self.progress.pack(pady=10)
        # Buttons
        Frame4 = Frame(self.root)
        Frame4.pack()
        Button(Frame4, text="Undo", command=self.delete_executable).pack(side=LEFT, padx=30)
        Button(Frame4, text="Generate .exe", command=self.start_builder).pack(side=LEFT, padx=25)
        Button(Frame4, text="Go to project", command=self.go_to_executable).pack(side=LEFT, padx=25, pady=15)
        # Console
        self.console = scrolledtext.ScrolledText(self.root, height=20, wrap=WORD)
        self.console.pack(fill=BOTH, expand=True)

    class Logger:
        """Subclass that simulate a file-like object to be used by system writing functions"""
        def __init__(self, widget, stream, log_file):
            self.widget = widget
            self.stream = stream
            self.log_file = log_file
        def write(self, message):
            if self.widget:
                self.widget.insert("end", message)
                self.widget.see("end")
            self.log_file.write(message)                                        # Write in log
            self.log_file.flush()
            self.stream.write(message)                                          # Also in console on interface
            self.stream.flush()
        def flush(self):
            self.stream.flush()
            self.log_file.flush()

    def run(self):
        self.root.mainloop()                                                    # Launch program

    def browse_project(self):
        path = filedialog.askdirectory()
        if path:
            self.project_path.set(path)
            self.auto_detect_files()
            self.start_logging(Path(self.project_path.get()).name)

    def browse_file(self):
        path = filedialog.askopenfilename(filetypes=[("Main file", "*.py")])
        if path:
            self.main_file.set(path)

    def browse_icon(self):
        path = filedialog.askopenfilename(filetypes=[("Image files", "*.ico;*.png;*.jpg;*.jpeg;*.bmp"),
            ("All files", "*.*")])
        if path:
            self.icon_path.set(path)

    def auto_detect_files(self):
        """ Auto-detect main file and icon """
        project_dir = Path(self.project_path.get())

        main_candidates = list(project_dir.rglob("main.py"))                    # Looking for main file
        if main_candidates:
            self.main_file.set(str(main_candidates[0]))

        images_dir = project_dir / "images"                                     # Looking for icon file
        if images_dir.exists() and images_dir.is_dir():
            ico_candidates = list(images_dir.glob("*.ico"))
            if ico_candidates:
                self.icon_path.set(str(ico_candidates[0]))

    def start_logging(self, project_name):
        """ Create log file and redirect writing functions """
        logs_dir = Path("logs")                                                 # Create logs/ dir if doesn't exists
        logs_dir.mkdir(exist_ok=True)

        now_str = datetime.now().strftime("%Y-%m-%d_%Hh%Mm%Ss")                 # Name file base on project, date & hour
        log_file_path = logs_dir / f"{project_name}_{now_str}.log"

        self.log_file = open(log_file_path, "a", encoding="utf-8")              # "a": Open as adding
        self.log_file.write(f"Projet : {project_name}\n")                       # Write data
        self.log_file.write(f"Date   : {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")   # Diff format from file name
        self.log_file.write("=" * 50 + "\n")                                    # Separation
        self.log_file.flush()

        sys_out = sys.__stdout__
        sys_der = sys.__stderr__
        sys.stdout = self.Logger(self.console, sys_out, self.log_file)          # Redirect writing functions
        sys.stderr = self.Logger(self.console, sys_der, self.log_file)

    def toggle_icon(self):
        """ Activate/Disable entry state for icon path """
        if self.is_icon.get():
            self.icon_path_entry_state(NORMAL)
        else:
            self.icon_path_entry_state(DISABLED)

    def icon_path_entry_state(self, state):
        for widget in self.root.pack_slaves():
            if isinstance(widget, Frame):
                for child in widget.pack_slaves():
                    if isinstance(child, Entry) and child.cget("textvariable") == str(self.icon_path) or \
                            isinstance(child, Button) and child.cget("text") == "Browse icon":
                        child.config(state=state)

    @staticmethod
    def force_delete(func, path, _):
        """ Force to delete a file or directory (even if in use) """
        os.chmod(path, stat.S_IWRITE)
        func(path)

    def delete_executable(self):                                                # Undo button
        """ Delete build/ directory & .spec and .exe files"""
        self.progress.start()
        if self.project_path.get():
            print("\nDeleting current project executable...")
            project_dir = Path(self.project_path.get())

            build_dir = project_dir / "build"                                   # Delete build/
            if build_dir.exists():
                shutil.rmtree(build_dir, onerror=self.force_delete)
                print("Directory build deleted")

            build_dir = project_dir / "dist"                                    # Delete dist/ (previous versions)
            if build_dir.exists():
                shutil.rmtree(build_dir, onerror=self.force_delete)
                print("Directory dist deleted")

            spec_files = list(project_dir.glob("*.spec"))                       # Delete first found .spec
            if spec_files:
                spec_file = spec_files[0]
                spec_file.unlink()
                print(f"File .spec deleted : {spec_file.name}")

            exe_files = list(project_dir.glob("*.exe"))                         # Delete first found .exe
            if exe_files:
                exe_file = exe_files[0]
                exe_file.unlink()
                print(f"File .exe deleted : {exe_file.name}")
            print("")

            messagebox.showinfo("Undo finished", "Executable has been deleted from current project")
        else:
            messagebox.showwarning("No project selected", "Please select a project before using undo function")
        self.progress.stop()

    def go_to_executable(self):                                                 # Open file explorer to .exe file
        """ Open file explorer at project path """
        self.progress.start()
        project_dir = Path(self.project_path.get())
        if project_dir.exists():
            exe_path = project_dir / f"{project_dir.name}.exe"
            if exe_path.exists():
                subprocess.Popen(f'explorer /select,"{exe_path}"')
            else:
                subprocess.Popen(f'explorer "{project_dir}"')
        else:
            messagebox.showwarning("Error", "No project selected yet")
        self.progress.stop()

    def start_builder(self):                                                    # Allow interface to stay updated
        threading.Thread(target=self.generate_executable, daemon=True).start()

    def generate_executable(self):
        """ Run command, install required import and create executable file """
        os.chdir(self.project_path.get())

        self.ensure_pyinstaller()
        self.fix_quit_calls()
        self.install_missing_packages()

        command = [sys.executable, "-m", "PyInstaller"]
        exe_output_dir = str(Path(self.project_path.get()))                     # Put executable outside of dist/
        build_dir = Path(self.project_path.get()) / "build"                     # Auto-detect spec file
        spec_files = list(build_dir.glob("*.spec"))

        if spec_files:                                                          # If spec file exists
            spec_path = spec_files[0]
            print(f"Spec file detected : {spec_path}")
            command += [str(spec_path), "--distpath", exe_output_dir]           # Build executable from it
        else:                                                                   # Else build it from scratch
            command += ["--onefile", "--noconsole", "--specpath",
                "build", "--distpath", exe_output_dir]

            if self.is_icon.get() and self.icon_path.get():
                icon_path = self.convert_to_ico(self.icon_path.get())
                if icon_path:
                    command.append(f"--icon={icon_path}")
            command.append(self.main_file.get())
            project_name = Path(self.project_path.get()).name
            command.extend(["--name", project_name])                            # give file project's name

        # Launch command
        self.progress.start()
        try:
            print(f"Command : {' '.join(command)}")
            process = subprocess.Popen(command, stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT, text=True, bufsize=1)
            for line in process.stdout:
                print(line, end="")                                             # Line appears on interface
            process.stdout.close()
            process.wait()
            messagebox.showinfo("Success", f"Executable generated in: {exe_output_dir}")
        except subprocess.CalledProcessError as e:
            messagebox.showerror("Error", f"Error during compilation:\n{e}")
        finally:
            self.progress.stop()

    @staticmethod
    def ensure_pyinstaller():                                                   # Try to install pyinstaller library
        try:
            importlib.import_module("PyInstaller")
        except ImportError:
            print("Installing PyInstaller...")
            subprocess.check_call([sys.executable, "-m", "pip", "install", "pyinstaller"])

    def fix_quit_calls(self):
        """ Replace only isolated sys.exit() function by sys.exit() and add 'import sys' if require """
        project_dir = Path(self.project_path.get())
        pattern = r'(?<!\.)\bquit\s*\(\s*\)'

        for py_file in project_dir.rglob("*.py"):
            with open(py_file, "r", encoding="utf-8", errors="ignore") as f:
                code = f.read()

            if re.search(pattern, code):
                new_code = re.sub(pattern, 'sys.exit()', code)

                if "import sys" not in new_code:
                    new_code = "import sys\n" + new_code

                with open(py_file, "w", encoding="utf-8") as f:
                    f.write(new_code)

    def install_missing_packages(self):
        """ Analyze project and automatically install missing libraries (filtered) """
        project_dir = Path(self.project_path.get())
        RequiredModules = set()
        Blacklist = {"tkinter", "pathlib", "sys", "os", "re", "subprocess",
            "importlib", "xattr", "ntpath", "posixpath", "zipimport", "builtins"}   # Ignored modules

        for py_file in project_dir.rglob("*.py"):                               # Search imports
            with open(py_file, "r", encoding="utf-8", errors="ignore") as f:
                for line in f:
                    match = re.match(r'^\s*(?:from|import)\s+([a-zA-Z0-9_]+)', line)
                    if match:
                        mod_name = match.group(1)
                        if mod_name not in Blacklist:
                            RequiredModules.add(mod_name)

        Missing = []                                                            # Missing modules
        for module in RequiredModules:
            if module in sys.builtin_module_names:                              # Standard pygame module
                continue
            try:
                if importlib.util.find_spec(module) is None:
                    Missing.append(module)
            except ValueError:
                continue

        for module in Missing:                                                  # Install missing modules
            if module.lower() == "pil":
                module = "Pillow"
            try:
                print(f"Installing {module}...")
                process = subprocess.Popen([sys.executable, "-m", "pip", "install", module],
                    stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, bufsize=1)
                for line in process.stdout:
                    print(line, end="")                                         # Redirigé vers Tkinter
                process.stdout.close()
                process.wait()

                if process.returncode != 0:
                    print(f"Error : Impossible to install {module} -> Module ignored !\n")
                else:
                    print(f"Success : {module} installed successfully.\n")
            except Exception as e:
                print(f"Error installing {module}: {e}")

    def convert_to_ico(self, image_path):
        """ Try to convert image type file into .ico and save it. Return final path """
        image_path = Path(str(image_path))

        if image_path.suffix.lower() == self.icon_format:                       # Return path if already .ico
            return str(image_path)

        print(f"Convertion of icon from {image_path.suffix} to {self.icon_format}")
        suffix = image_path.suffix.lower()
        ico_path = image_path.with_suffix(self.icon_format)                     # Create .ico file path
        new_format = self.icon_format.replace(".", "").upper()
        try:                                                                    # Open and convert image
            img = Image.open(image_path)
            img.save(ico_path, format=new_format)
            print(f"Success : {suffix} file convert to {new_format} : {ico_path}\n")
            return str(ico_path)
        except Exception as e:
            print(f"Error : Convertion into {new_format} file impossible : {e}\n")
            return None


if __name__ == "__main__":
    Executioner()
