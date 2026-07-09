import os
import sys
import winreg
import subprocess
import tkinter as tk
from tkinter import ttk, messagebox, filedialog

class AppListerGUI:
    def __init__(self, root):
        self.root = root
        self.root.title("AppLister - System Audit & Backup Helper")
        self.root.geometry("900x650")
        self.root.minsize(800, 500)
        
        # Determine the launch directory (default to desktop if run globally)
        self.scan_dir = os.path.dirname(os.path.abspath(__file__))
        if getattr(sys, 'frozen', False):
            self.scan_dir = os.path.dirname(sys.executable)
            
        self.all_apps = []
        self.local_folders = []
        self.filtered_apps = []
        
        self.setup_styles()
        self.build_ui()
        self.refresh_data()

    def setup_styles(self):
        # Configure dark theme aesthetics
        self.bg_main = "#121212"
        self.bg_card = "#1e1e1e"
        self.bg_accent = "#007acc"
        self.bg_hover = "#0098ff"
        self.fg_main = "#ffffff"
        self.fg_secondary = "#a0a0a0"
        self.bg_input = "#2d2d2d"
        self.border_color = "#333333"

        self.root.configure(bg=self.bg_main)
        
        # TTK styles
        self.style = ttk.Style()
        self.style.theme_use("clam")
        
        # Configure scrollbar style
        self.style.configure("Vertical.TScrollbar", 
                             gripcount=0,
                             background=self.bg_input,
                             troughcolor=self.bg_main,
                             bordercolor=self.border_color,
                             arrowcolor=self.fg_main)
        
        self.style.map("Vertical.TScrollbar",
                       background=[('pressed', self.bg_accent), ('active', self.bg_card)])

    def build_ui(self):
        # Main layout frame
        main_frame = tk.Frame(self.root, bg=self.bg_main)
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        
        # 1. Header Section
        header_frame = tk.Frame(main_frame, bg=self.bg_main)
        header_frame.pack(fill=tk.X, pady=(0, 15))
        
        title_label = tk.Label(header_frame, text="AppLister", font=("Segoe UI", 24, "bold"), fg=self.fg_main, bg=self.bg_main)
        title_label.pack(side=tk.LEFT)
        
        subtitle_label = tk.Label(header_frame, text="Audit, search, and export local applications & directories", font=("Segoe UI", 10), fg=self.fg_secondary, bg=self.bg_main)
        subtitle_label.pack(side=tk.LEFT, padx=15, pady=(10, 0))
        
        # 2. Main Content Split Panel
        content_frame = tk.Frame(main_frame, bg=self.bg_main)
        content_frame.pack(fill=tk.BOTH, expand=True)
        
        # Left Panel (Directories)
        left_panel = tk.Frame(content_frame, bg=self.bg_card, width=220, bd=1, relief=tk.FLAT)
        left_panel.pack(side=tk.LEFT, fill=tk.Y, padx=0, pady=0)
        left_panel.pack_propagate(False)
        
        # Add visual separator border manually
        left_border = tk.Frame(content_frame, bg=self.border_color, width=1)
        left_border.pack(side=tk.LEFT, fill=tk.Y, padx=(0, 15))
        
        dir_title = tk.Label(left_panel, text="Folders in Launch Directory", font=("Segoe UI", 11, "bold"), fg=self.fg_main, bg=self.bg_card, anchor="w")
        dir_title.pack(fill=tk.X, padx=12, pady=(12, 5))
        
        self.dir_desc = tk.Label(left_panel, text=f"Source: {self.scan_dir}", font=("Segoe UI", 8), fg=self.fg_secondary, bg=self.bg_card, anchor="w", wraplength=200, justify=tk.LEFT)
        self.dir_desc.pack(fill=tk.X, padx=12, pady=(0, 10))
        
        # Directory listbox with scrollbar
        dir_list_frame = tk.Frame(left_panel, bg=self.bg_card)
        dir_list_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))
        
        self.dir_listbox = tk.Listbox(dir_list_frame, bg=self.bg_input, fg=self.fg_main, 
                                      selectbackground=self.bg_accent, selectforeground=self.fg_main,
                                      font=("Segoe UI", 10), bd=0, highlightthickness=0, activestyle="none")
        self.dir_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        dir_scroll = ttk.Scrollbar(dir_list_frame, orient="vertical", command=self.dir_listbox.yview, style="Vertical.TScrollbar")
        dir_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.dir_listbox.config(yscrollcommand=dir_scroll.set)
        
        # Right Panel (Applications)
        right_panel = tk.Frame(content_frame, bg=self.bg_main)
        right_panel.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        # Search & Export Bar
        actions_bar = tk.Frame(right_panel, bg=self.bg_main)
        actions_bar.pack(fill=tk.X, pady=(0, 10))
        
        # Search Box
        search_frame = tk.Frame(actions_bar, bg=self.bg_input, bd=1, highlightbackground=self.border_color, highlightthickness=1)
        search_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        
        search_icon = tk.Label(search_frame, text=" 🔍 ", font=("Segoe UI", 11), fg=self.fg_secondary, bg=self.bg_input)
        search_icon.pack(side=tk.LEFT, padx=2)
        
        self.search_var = tk.StringVar()
        self.search_var.trace_add("write", lambda *args: self.filter_apps())
        self.search_entry = tk.Entry(search_frame, textvariable=self.search_var, bg=self.bg_input, fg=self.fg_main,
                                     insertbackground=self.fg_main, font=("Segoe UI", 11), bd=0, highlightthickness=0)
        self.search_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, pady=6, padx=(0, 10))
        
        # Action Buttons
        self.btn_export = tk.Button(actions_bar, text="Export List", font=("Segoe UI", 10, "bold"), 
                                    bg=self.bg_accent, fg=self.fg_main, activebackground=self.bg_hover, 
                                    activeforeground=self.fg_main, bd=0, cursor="hand2", padx=15, pady=6, command=self.export_data)
        self.btn_export.pack(side=tk.RIGHT, padx=(10, 0))
        
        self.btn_refresh = tk.Button(actions_bar, text="Refresh", font=("Segoe UI", 10), 
                                     bg=self.bg_card, fg=self.fg_main, activebackground=self.bg_input, 
                                     activeforeground=self.fg_main, bd=1, highlightbackground=self.border_color,
                                     cursor="hand2", padx=15, pady=5, command=self.refresh_data)
        self.btn_refresh.pack(side=tk.RIGHT)
        
        # Applications Listview
        app_list_frame = tk.Frame(right_panel, bg=self.bg_card, bd=1, highlightbackground=self.border_color, highlightthickness=1)
        app_list_frame.pack(fill=tk.BOTH, expand=True)
        
        # Modern Treeview for apps list
        columns = ("name", "version")
        self.tree = ttk.Treeview(app_list_frame, columns=columns, show="headings", selectmode="browse", style="Custom.Treeview")
        self.tree.heading("name", text="Application Name", anchor="w")
        self.tree.heading("version", text="Version", anchor="w")
        
        self.tree.column("name", minwidth=200, width=500, anchor="w")
        self.tree.column("version", minwidth=100, width=150, anchor="w")
        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        
        app_scroll = ttk.Scrollbar(app_list_frame, orient="vertical", command=self.tree.yview, style="Vertical.TScrollbar")
        app_scroll.pack(side=tk.RIGHT, fill=tk.Y)
        self.tree.config(yscrollcommand=app_scroll.set)
        
        # Configure Treeview styling to fit dark theme
        self.style.configure("Custom.Treeview", 
                             background=self.bg_card, 
                             foreground=self.fg_main, 
                             rowheight=28, 
                             fieldbackground=self.bg_card,
                             font=("Segoe UI", 10),
                             borderwidth=0)
        self.style.configure("Custom.Treeview.Heading", 
                             background=self.bg_input, 
                             foreground=self.fg_main, 
                             font=("Segoe UI", 10, "bold"),
                             bordercolor=self.border_color,
                             borderwidth=1)
        
        self.style.map("Custom.Treeview", 
                       background=[('selected', self.bg_accent)],
                       foreground=[('selected', self.fg_main)])
        
        # 3. Status Bar
        self.status_bar = tk.Frame(self.root, bg=self.bg_card, height=25, bd=1, relief=tk.FLAT)
        self.status_bar.pack(fill=tk.X, side=tk.BOTTOM)
        
        self.status_label = tk.Label(self.status_bar, text="Ready", font=("Segoe UI", 9), fg=self.fg_secondary, bg=self.bg_card)
        self.status_label.pack(side=tk.LEFT, padx=15, pady=3)

    def scan_registry(self):
        paths = [
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", 0),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", winreg.KEY_WOW64_32KEY),
            (winreg.HKEY_LOCAL_MACHINE, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", winreg.KEY_WOW64_64KEY),
            (winreg.HKEY_CURRENT_USER, r"SOFTWARE\Microsoft\Windows\CurrentVersion\Uninstall", 0),
        ]
        
        apps = set()
        for hive, subkey, flags in paths:
            try:
                key = winreg.OpenKey(hive, subkey, 0, winreg.KEY_READ | flags)
                count = winreg.QueryInfoKey(key)[0]
                for i in range(count):
                    try:
                        name = winreg.EnumKey(key, i)
                        sub_key = winreg.OpenKey(key, name)
                        try:
                            display_name = winreg.QueryValueEx(sub_key, "DisplayName")[0]
                            display_version = ""
                            try:
                                display_version = winreg.QueryValueEx(sub_key, "DisplayVersion")[0]
                            except:
                                pass
                            if display_name.strip():
                                apps.add((display_name.strip(), display_version.strip()))
                        except:
                            pass
                        finally:
                            sub_key.Close()
                    except:
                        pass
                key.Close()
            except:
                pass
        return sorted(list(apps), key=lambda x: x[0].lower())

    def scan_local_folders(self):
        folders = []
        try:
            for item in os.listdir(self.scan_dir):
                full_path = os.path.join(self.scan_dir, item)
                if os.path.isdir(full_path) and not item.startswith('.'):
                    folders.append(item)
        except Exception as e:
            print(f"Error scanning local folders: {e}")
        return sorted(folders, key=str.lower)

    def refresh_data(self):
        self.status_label.config(text="Scanning system registry and local directory...")
        self.root.update_idletasks()
        
        # Load local folder backup candidates
        self.local_folders = self.scan_local_folders()
        self.dir_listbox.delete(0, tk.END)
        for folder in self.local_folders:
            self.dir_listbox.insert(tk.END, f" 📁 {folder}")
            
        # Load installed applications
        self.all_apps = self.scan_registry()
        self.filter_apps()

    def filter_apps(self):
        query = self.search_var.get().lower().strip()
        
        # Clear current tree rows
        for row in self.tree.get_children():
            self.tree.delete(row)
            
        self.filtered_apps = []
        for app_name, version in self.all_apps:
            if not query or query in app_name.lower():
                self.filtered_apps.append((app_name, version))
                self.tree.insert("", tk.END, values=(app_name, version))
                
        # Update status bar info
        self.status_label.config(
            text=f"Folders found: {len(self.local_folders)}  |  Applications listed: {len(self.filtered_apps)} (Total: {len(self.all_apps)})"
        )

    def export_data(self):
        if not self.all_apps:
            messagebox.showwarning("Warning", "No applications found to export.")
            return
            
        # Select save path
        default_file = os.path.join(self.scan_dir, "installed_apps.txt")
        file_path = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text Files", "*.txt"), ("All Files", "*.*")],
            initialfile="installed_apps.txt",
            initialdir=self.scan_dir,
            title="Export Applications & Backup List"
        )
        
        if not file_path:
            return
            
        try:
            with open(file_path, "w", encoding="utf-8") as f:
                # 1. Desktop / Launch Directory Folders list
                f.write("===================================================\n")
                f.write("    LOCAL DIRECTORIES FOR BACKUP CONSIDERATION     \n")
                f.write("===================================================\n")
                f.write(f"Source Directory: {self.scan_dir}\n\n")
                if self.local_folders:
                    for folder in self.local_folders:
                        f.write(f"- {folder}\n")
                else:
                    f.write("(No subfolders found)\n")
                f.write("\n\n")
                
                # 2. Registry list
                f.write("===================================================\n")
                f.write("          INSTALLED APPLICATIONS IN REGISTRY        \n")
                f.write("===================================================\n\n")
                for app_name, version in self.all_apps:
                    if version:
                        f.write(f"- {app_name} (v{version})\n")
                    else:
                        f.write(f"- {app_name}\n")
                        
                # 3. Attempt winget list
                f.write("\n\n")
                f.write("===================================================\n")
                f.write("             WINGET INSTALLED PACKAGES             \n")
                f.write("===================================================\n\n")
                try:
                    winget_output = subprocess.check_output("winget list", shell=True, text=True, errors="ignore")
                    f.write(winget_output)
                except Exception as e:
                    f.write(f"Could not run winget list: {str(e)}\n")
            
            messagebox.showinfo("Success", f"List successfully exported to:\n{file_path}")
        except Exception as e:
            messagebox.showerror("Error", f"Failed to export file:\n{str(e)}")

def main():
    root = tk.Tk()
    app = AppListerGUI(root)
    root.mainloop()

if __name__ == "__main__":
    main()
