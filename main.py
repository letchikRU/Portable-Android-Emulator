import os
import subprocess
import threading
import sys
import urllib.request
import zipfile
import shutil
import customtkinter as ctk
from tkinter import filedialog, messagebox

# --- Portable Paths Configuration ---
if getattr(sys, 'frozen', False):
    # If built with PyInstaller, base directory is the folder where the executable resides
    APP_DIR = os.path.dirname(sys.executable)
else:
    # If running as standard script
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

SDK_DIR = os.path.join(APP_DIR, "Android_Portable_System")
os.makedirs(SDK_DIR, exist_ok=True)

# Important: Set AVDs (Virtual Devices) to be saved inside this portable folder instead of C:\Users\xxx\.android
os.environ["ANDROID_HOME"] = SDK_DIR
os.environ["ANDROID_SDK_ROOT"] = SDK_DIR
os.environ["ANDROID_USER_HOME"] = os.path.join(SDK_DIR, ".android")
os.environ["ANDROID_AVD_HOME"] = os.path.join(SDK_DIR, ".android", "avd")
os.environ["ANDROID_EMULATOR_HOME"] = os.path.join(SDK_DIR, ".android")

CMDLINE_TOOLS_DIR = os.path.join(SDK_DIR, "cmdline-tools", "latest", "bin")
EMULATOR_DIR = os.path.join(SDK_DIR, "emulator")
PLATFORM_TOOLS_DIR = os.path.join(SDK_DIR, "platform-tools")

SDKMANAGER_BAT = os.path.join(CMDLINE_TOOLS_DIR, "sdkmanager.bat")
AVDMANAGER_BAT = os.path.join(CMDLINE_TOOLS_DIR, "avdmanager.bat")
EMULATOR_EXE = os.path.join(EMULATOR_DIR, "emulator.exe")
ADB_EXE = os.path.join(PLATFORM_TOOLS_DIR, "adb.exe")

CMDLINE_TOOLS_URL = "https://dl.google.com/android/repository/commandlinetools-win-11479570_latest.zip"

ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class EmulatorApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Portable Android Emulator Manager")
        self.geometry("1000x800")
        self.is_launching = False
        self.launch_animation_thread = None
        self.emulator_process = None
        
        self.grid_columnconfigure((0, 1), weight=1)
        self.grid_rowconfigure(2, weight=1)

        # Header Title
        self.title_label = ctk.CTkLabel(self, text="Portable Android Emulator", font=ctk.CTkFont(size=28, weight="bold"))
        self.title_label.grid(row=0, column=0, columnspan=2, padx=20, pady=(20, 10))

        # --- PORTABLE STORAGE INFO SECTION ---
        self.storage_frame = ctk.CTkFrame(self, fg_color="transparent")
        self.storage_frame.grid(row=1, column=0, columnspan=2, padx=20, pady=5, sticky="ew")
        self.storage_frame.grid_columnconfigure(1, weight=1)

        self.storage_label = ctk.CTkLabel(self.storage_frame, text="All Data Saved To:", font=ctk.CTkFont(weight="bold"))
        self.storage_label.grid(row=0, column=0, padx=(10, 5), pady=10)

        self.storage_entry = ctk.CTkEntry(self.storage_frame)
        self.storage_entry.grid(row=0, column=1, padx=5, pady=10, sticky="ew")
        self.storage_entry.insert(0, SDK_DIR)
        self.storage_entry.configure(state="readonly")

        self.open_storage_btn = ctk.CTkButton(self.storage_frame, text="Open Folder", width=120, command=self.open_storage_folder)
        self.open_storage_btn.grid(row=0, column=2, padx=(5, 10), pady=10)

        # --- SETUP SECTION (LEFT COLUMN) ---
        self.setup_frame = ctk.CTkFrame(self)
        self.setup_frame.grid(row=2, column=0, padx=(20, 10), pady=10, sticky="nsew")
        
        self.setup_label = ctk.CTkLabel(self.setup_frame, text="⚙️ 1. Setup & Build Device", font=ctk.CTkFont(size=18, weight="bold"))
        self.setup_label.pack(pady=(20, 15))
        
        self.progress_label = ctk.CTkLabel(self.setup_frame, text="Ready", font=ctk.CTkFont(size=16, weight="bold"), text_color="#00FFAA")
        self.progress_label.pack(pady=(0, 5))
        
        # Completely transparent container to hold the progress bar later
        self.progress_container = ctk.CTkFrame(self.setup_frame, fg_color="transparent", height=15, width=350)
        self.progress_container.pack(pady=(0, 15))
        self.progress_container.pack_propagate(False) # Keep space reserved
        
        # We start with NO progress bar object at all
        self.progress_bar = None
        
        self.version_var = ctk.StringVar(value="system-images;android-29;google_apis;x86")
        self.version_dropdown = ctk.CTkOptionMenu(
            self.setup_frame, 
            variable=self.version_var,
            values=[
                "system-images;android-34;google_apis_playstore;x86_64 (Android 14 API 34)",
                "system-images;android-33;google_apis_playstore;x86_64 (Android 13 API 33)",
                "system-images;android-32;google_apis_playstore;x86_64 (Android 12L API 32)",
                "system-images;android-31;google_apis_playstore;x86_64 (Android 12 API 31)",
                "system-images;android-30;google_apis_playstore;x86_64 (Android 11 API 30)",
                "system-images;android-29;google_apis;x86 (Android 10 API 29)",
                "system-images;android-28;google_apis;x86 (Android 9 API 28)",
                "system-images;android-27;google_apis;x86 (Android 8.1 API 27)"
            ],
            width=350,
            height=35
        )
        self.version_dropdown.pack(pady=5)
        
        self.create_btn = ctk.CTkButton(self.setup_frame, text="Automated Download & Build", height=40, width=350, command=self.start_creation_thread)
        self.create_btn.pack(pady=15)
        
        self.log_textbox = ctk.CTkTextbox(self.setup_frame, state="disabled", font=ctk.CTkFont(family="Consolas", size=12))
        self.log_textbox.pack(padx=20, pady=(0, 20), fill="both", expand=True)

        # --- CONTROL SECTION (RIGHT COLUMN) ---
        self.control_frame = ctk.CTkFrame(self)
        self.control_frame.grid(row=2, column=1, padx=(10, 20), pady=10, sticky="nsew")
        self.control_frame.grid_columnconfigure(0, weight=1)
        
        self.control_label = ctk.CTkLabel(self.control_frame, text="📱 2. Emulator Controls", font=ctk.CTkFont(size=18, weight="bold"))
        self.control_label.pack(pady=(20, 15))

        # Device Resolution
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        if sw < 100 or sh < 100:
            sw, sh = 1920, 1080
            
        self.screen_var = ctk.StringVar(value=f"Default (Your Monitor: {sw}x{sh})")
        self.screen_dropdown = ctk.CTkOptionMenu(
            self.control_frame,
            variable=self.screen_var,
            values=[
                f"Default (Your Monitor: {sw}x{sh})",
                "Phone / Vertical (1080x1920)",
                "Tablet / Landscape (1920x1200)",
                "TV / Big Screen (1920x1080)",
                "Compact Phone (720x1280)"
            ],
            width=350,
            height=35
        )
        self.screen_dropdown.pack(pady=10)

        # Options
        self.options_frame = ctk.CTkFrame(self.control_frame, fg_color="transparent")
        self.options_frame.pack(pady=10)
        
        self.cold_boot_var = ctk.BooleanVar(value=False)
        self.cold_boot_chk = ctk.CTkCheckBox(self.options_frame, text="Cold Boot (No Snapshot)", variable=self.cold_boot_var)
        self.cold_boot_chk.pack(side="left", padx=10)
        
        self.no_audio_var = ctk.BooleanVar(value=False)
        self.no_audio_chk = ctk.CTkCheckBox(self.options_frame, text="Disable Audio", variable=self.no_audio_var)
        self.no_audio_chk.pack(side="left", padx=10)

        # Action Buttons
        self.play_btn = ctk.CTkButton(self.control_frame, text="▶ Launch Emulator", fg_color="#28a745", hover_color="#218838", font=ctk.CTkFont(size=16, weight="bold"), height=50, width=350, command=self.launch_emulator)
        self.play_btn.pack(pady=(30, 10))
        
        self.install_apk_btn = ctk.CTkButton(self.control_frame, text="📦 Install APK", height=40, width=350, command=self.install_apk)
        self.install_apk_btn.pack(pady=10)
        
        self.wipe_btn = ctk.CTkButton(self.control_frame, text="🗑️ Wipe Data (Factory Reset)", fg_color="#dc3545", hover_color="#c82333", height=40, width=350, command=self.wipe_emulator)
        self.wipe_btn.pack(pady=10)

    def open_storage_folder(self):
        self.log_msg("-> Action: open_storage_folder()")
        try:
            os.startfile(SDK_DIR)
        except Exception as e:
            self.log_msg(f"Could not open folder: {e}")

    def log_msg(self, msg):
        self.after(0, self._log_msg_gui, msg)

    def _log_msg_gui(self, msg):
        self.log_textbox.configure(state="normal")
        self.log_textbox.insert("end", str(msg) + "\n")
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def set_progress(self, text, val=None):
        self.after(0, self._set_progress_gui, text, val)
        
    def _set_progress_gui(self, text, val):
        if text is not None:
            self.progress_label.configure(text=text)
        if val is not None:
            if val <= 0:
                # If value is 0 or less, completely destroy the progress bar widget
                if self.progress_bar is not None:
                    self.progress_bar.destroy()
                    self.progress_bar = None
            else:
                # If value > 0 and progress bar doesn't exist, create it
                if self.progress_bar is None:
                    self.progress_bar = ctk.CTkProgressBar(self.progress_container, width=350, height=15)
                    self.progress_bar.pack(expand=True, fill="both")
                    
                val = max(0.0, min(1.0, val)) # Clamp
                if val >= 1.0:
                    self.progress_bar.configure(progress_color="#28a745") # Green
                else:
                    self.progress_bar.configure(progress_color="#1f538d") # Default Blue
                
                self.progress_bar.set(val)

    def run_cmd(self, cmd, input_text=None):
        self.log_msg(f"-> Action: run_cmd(cmd={cmd})")
        try:
            process = subprocess.Popen(
                cmd,
                stdin=subprocess.PIPE if input_text else None,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                creationflags=subprocess.CREATE_NO_WINDOW
            )
            
            if input_text:
                process.stdin.write(input_text)
                process.stdin.flush()
                process.stdin.close()
                
            import time
            from queue import Queue, Empty
            
            q = Queue()
            def reader():
                for line in iter(process.stdout.readline, ''):
                    q.put(line)
            
            t = threading.Thread(target=reader, daemon=True)
            t.start()
            
            last_pct_update = 0
            while process.poll() is None or not q.empty():
                try:
                    line = q.get(timeout=0.1).strip()
                    if not line:
                        continue
                        
                    # Format sdkmanager progress bars
                    if '%' in line and '[' in line and ']' in line:
                        now = time.time()
                        if now - last_pct_update > 0.5 or '100%' in line:
                            clean_log = line.split(']')[-1].strip()
                            
                            # Dynamically calculate currently downloaded MBs in .temp folder
                            temp_dir = os.path.join(SDK_DIR, ".temp")
                            temp_mb = 0
                            if os.path.exists(temp_dir):
                                for dp, _, fns in os.walk(temp_dir):
                                    for fn in fns:
                                        fp = os.path.join(dp, fn)
                                        if os.path.exists(fp) and not os.path.islink(fp):
                                            try:
                                                temp_mb += os.path.getsize(fp)
                                            except:
                                                pass
                            temp_mb = temp_mb / (1024 * 1024)
                            
                            try:
                                pct_str = clean_log.split('%')[0].strip()
                                pct = float(pct_str)
                                if pct > 0 and pct <= 100 and temp_mb > 0:
                                    total_est = (temp_mb / pct) * 100
                                    remain_mb = total_est - temp_mb
                                    self.set_progress(f"Downloaded: {temp_mb:.1f} MB  |  Remaining: {remain_mb:.1f} MB  |  Total: {total_est:.1f} MB", pct / 100.0)
                                else:
                                    self.set_progress(f"SDK Progress: {clean_log}")
                            except Exception:
                                self.set_progress(f"SDK Progress: {clean_log}")
                                
                            last_pct_update = now
                    else:
                        self.log_msg(line)
                except Empty:
                    pass # Safely ignore empty queue without forcing heavy UI updates
                    
            process.stdout.close()
            process.wait()
            return process.returncode
        except Exception as e:
            self.log_msg(f"Error: {e}")
            return -1

    def start_creation_thread(self):
        self.log_msg("-> Action: start_creation_thread()")
        self.create_btn.configure(state="disabled")
        
        self.set_progress("Initializing...", 0.0)
        threading.Thread(target=self.download_and_create, daemon=True).start()

    def download_sdk_tools(self):
        self.log_msg("-> Action: download_sdk_tools()")
        if not os.path.exists(SDKMANAGER_BAT):
            self.log_msg("Command line tools not found. Downloading...")
            zip_path = os.path.join(SDK_DIR, "cmdline-tools.zip")
            
            self.log_msg("Downloading cmdline-tools from Google SDK servers...")
            
            last_update_size = [0]
            # Custom reporthook to show MBs downloaded
            def report_progress(block_num, block_size, total_size):
                downloaded = block_num * block_size
                if total_size > 0:
                    downloaded_mb = downloaded / (1024 * 1024)
                    total_mb = total_size / (1024 * 1024)
                    remain_mb = total_mb - downloaded_mb
                    
                    if downloaded - last_update_size[0] > 1024 * 1024 or downloaded >= total_size:
                        self.set_progress(f"Downloaded: {downloaded_mb:.1f} MB  |  Remaining: {remain_mb:.1f} MB  |  Total: {total_mb:.1f} MB", downloaded / total_size)
                        last_update_size[0] = downloaded
                else:
                    downloaded_mb = downloaded / (1024 * 1024)
                    if downloaded - last_update_size[0] > 1024 * 1024:
                        self.set_progress(f"Tools: {downloaded_mb:.1f} MB...")
                        last_update_size[0] = downloaded

            try:
                urllib.request.urlretrieve(CMDLINE_TOOLS_URL, zip_path, reporthook=report_progress)
            except Exception as e:
                self.log_msg(f"Failed to download tools: {e}")
                return False
            
            self.log_msg("Extracting tools...")
            import time
            temp_extract_dir = os.path.join(SDK_DIR, "temp_extract")
            os.makedirs(temp_extract_dir, exist_ok=True)
            
            try:
                with zipfile.ZipFile(zip_path, 'r') as zip_ref:
                    zip_ref.extractall(temp_extract_dir)
            except Exception as e:
                self.log_msg(f"Failed to extract zip file: {e}")
                return False
            
            extracted_cmdline_tools = os.path.join(temp_extract_dir, "cmdline-tools")
            target_tools = os.path.join(SDK_DIR, "cmdline-tools", "latest")
            
            # Create the parent cmdline-tools directory if it doesn't exist
            os.makedirs(os.path.join(SDK_DIR, "cmdline-tools"), exist_ok=True)
            
            # Robust extraction/move logic
            if os.path.exists(target_tools):
                self.log_msg("Existing tools directory found, attempting to clean...")
                try:
                    shutil.rmtree(target_tools, ignore_errors=True)
                    time.sleep(1) # Wait for filesystem lock to release
                except Exception as e:
                    self.log_msg(f"Could not remove old tools dir: {e}")
                    
            try:
                # Wait briefly for Antivirus to finish inspecting the newly extracted files
                time.sleep(2)
                
                try:
                    shutil.move(extracted_cmdline_tools, target_tools)
                except Exception as e:
                    self.log_msg(f"Move failed, trying copy: {e}")
                    shutil.copytree(extracted_cmdline_tools, target_tools, dirs_exist_ok=True)
            except Exception as e:
                self.log_msg(f"Failed to place cmdline-tools: {e}")
                return False
            finally:
                shutil.rmtree(temp_extract_dir, ignore_errors=True)
                
            try:
                os.remove(zip_path)
            except Exception as e:
                self.log_msg(f"Warning: Could not remove zip file {zip_path}: {e}")
                
            self.log_msg("Command line tools processing complete!")
        else:
            self.log_msg("Command line tools already present.")
        return True

    def download_and_create(self):
        self.log_msg("-> Action: download_and_create()")
        try:
            if not self.download_sdk_tools():
                return
            
            self.log_msg("Accepting SDK licenses...")
            self.run_cmd([SDKMANAGER_BAT, "--sdk_root=" + SDK_DIR, "--licenses"], input_text="y\ny\ny\ny\ny\ny\ny\ny\n")
            
            self.log_msg("Downloading Platform Tools & Emulator...")
            self.run_cmd([SDKMANAGER_BAT, "--sdk_root=" + SDK_DIR, "platform-tools", "emulator"])
            
            selected_package = self.version_var.get().split()[0]
            self.log_msg(f"Downloading System Image: {selected_package}...")
            self.run_cmd([SDKMANAGER_BAT, "--sdk_root=" + SDK_DIR, selected_package])
            
            self.log_msg("Creating AVD profile 'PortableAVD'...")
            self.run_cmd([AVDMANAGER_BAT, "create", "avd", "-n", "PortableAVD", "-k", selected_package, "--force"], input_text="no\n")
            
            self.log_msg("\nDevice creation complete! You can now launch the emulator.")
            self.set_progress("Ready", 1.0)
        except Exception as e:
            self.log_msg(f"Process failed: {e}")
            self.set_progress("Failed", None)
        finally:
            self.after(0, lambda: self.create_btn.configure(state="normal"))

    def launch_emulator(self):
        self.log_msg("-> Action: launch_emulator()")
        if not os.path.exists(EMULATOR_EXE):
            messagebox.showerror("Error", "Emulator not downloaded yet. Please request a download first.")
            return
            
        # --- AVD Screen Size & Density Fix ---
        # Instead of using -skin which hides the emulator's hardware frame (and the full-screen button),
        # we edit the config.ini to set the internal resolution and DPI so it is not small.
        avd_config_path = os.path.join(os.environ["ANDROID_AVD_HOME"], "PortableAVD.avd", "config.ini")
        try:
            import re
            screen_choice = self.screen_var.get()
            width, height = 1080, 1920
            density = 420
            
            res_match = re.search(r"\(.*?(\d+)x(\d+)\)", screen_choice)
            if res_match:
                width = int(res_match.group(1))
                height = int(res_match.group(2))
                
            if "Phone" in screen_choice:
                # Lower physical rendering bounds slightly for speed while keeping aspect ratio
                width, height = 720, 1280
                density = 320
            elif "Tablet" in screen_choice:
                width, height = 1280, 800
                density = 240
            elif "TV" in screen_choice:
                width, height = 1280, 720
                density = 213
            elif "Compact" in screen_choice:
                width, height = 480, 800
                density = 240
            else:
                density = 320
                
            if os.path.exists(avd_config_path):
                with open(avd_config_path, "r") as f:
                    config_lines = f.readlines()
                
                new_config = []
                for line in config_lines:
                    if not any(line.startswith(prefix) for prefix in ["hw.lcd.width", "hw.lcd.height", "hw.lcd.density", "skin.name"]):
                        new_config.append(line)
                
                new_config.append(f"hw.lcd.width={width}\n")
                new_config.append(f"hw.lcd.height={height}\n")
                new_config.append(f"hw.lcd.density={density}\n")
                
                # --- SPEED OPTIMIZATIONS ---
                new_config.append(f"hw.ramSize=4096\n") # 4GB RAM
                new_config.append(f"hw.cpu.ncore=4\n")  # Force 4 cores internally
                new_config.append(f"vm.heapSize=512\n") # Larger heap = fewer garbage collection stutters
                new_config.append(f"hw.gpu.enabled=yes\n")
                new_config.append(f"hw.gpu.mode=auto\n") # Auto selects fastest rendering path
                new_config.append(f"hw.mainKeys=no\n") # Enable software navbar so home/back buttons work
                new_config.append(f"hw.keyboard=yes\n") # Enable hardware keyboard input natively
                new_config.append(f"hw.camera.back=none\n") # Disable cameras to save resources
                new_config.append(f"hw.camera.front=none\n")
                
                with open(avd_config_path, "w") as f:
                    f.writelines(new_config)
        except Exception as e:
            self.log_msg(f"Could not update AVD config: {e}")

        self.log_msg("Launching Emulator...")
        # -gpu auto: Let Android Studio pick the best graphics driver (Host / Angle / Swiftshader)
        # -accel on: Strictly enforce hardware virtualization (Intel HAXM / Windows WHPX)
        cmd = [
            EMULATOR_EXE, 
            "-avd", "PortableAVD", 
            "-gpu", "auto", 
            "-no-boot-anim",
            "-qemu", "-enable-kvm" # Force KVM/Hypervisor hardware acceleration if available
        ]

        if self.cold_boot_var.get():
            cmd.append("-no-snapshot-load")
        if self.no_audio_var.get():
            cmd.append("-no-audio")
            
        self.is_launching = True
        self.play_btn.configure(state="disabled", text="Launching...")
        
        # Start emulator detached but pipe to a crash log to capture errors like missing Hypervisor
        self.emulator_log_path = os.path.join(SDK_DIR, "emulator_crash.log")
        self.emulator_log_file = open(self.emulator_log_path, "w")
        self.emulator_process = subprocess.Popen(
            cmd, 
            stdout=self.emulator_log_file, 
            stderr=subprocess.STDOUT,
            cwd=EMULATOR_DIR,
            creationflags=subprocess.CREATE_NO_WINDOW | subprocess.CREATE_NEW_PROCESS_GROUP
        )
        
        # Start the ADB polling animation thread
        self.launch_animation_thread = threading.Thread(target=self._monitor_emulator_boot, daemon=True)
        self.launch_animation_thread.start()

    def _monitor_emulator_boot(self):
        self.log_msg("-> Action: _monitor_emulator_boot()")
        import time
        start_time = time.time()
        dots = 0
        
        # Give the emulator a few seconds to actually start the process before polling
        for _ in range(30):
            time.sleep(0.1)
            # Check if it crashed immediately (e.g. no Hypervisor installed)
            if self.emulator_process.poll() is not None:
                self.emulator_log_file.close()
                try:
                    with open(self.emulator_log_path, "r") as f:
                        crash_log = f.read().strip()
                except:
                    crash_log = "Unknown error."
                
                self.log_msg(f"\n[CRITICAL ERROR] Emulator crashed on startup!\nReason:\n{crash_log}\n")
                if "hypervisor" in crash_log.lower() or "acceleration" in crash_log.lower():
                    self.log_msg("-> FIX: You must enable 'Windows Hypervisor Platform' in Windows Features.")
                self.is_launching = False
                self.after(0, lambda: self.play_btn.configure(state="normal", text="Launch Emulator"))
                return
        
        while self.is_launching and (time.time() - start_time < 120): # Time out after 2 minutes
            try:
                result = subprocess.run([ADB_EXE, "devices"], capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
                # Check if emulator is in 'device' state (meaning fully online)
                if "emulator-" in result.stdout and "offline" not in result.stdout and "device" in result.stdout:
                    self.log_msg("\nEmulator has successfully booted!")
                    self.is_launching = False
                    self.after(0, lambda: self.play_btn.configure(state="normal", text="▶ Launch Emulator"))
                    return
            except Exception as e:
                pass # ADB might not be ready yet
                
            self.after(0, self._update_boot_dots, dots)
            
            dots = (dots + 1) % 4
            time.sleep(1)
            
        if self.is_launching:
            self.log_msg("\nCould not confirm boot (timed out) or you closed it.")
            self.is_launching = False
            self.after(0, lambda: self.play_btn.configure(state="normal", text="▶ Launch Emulator"))

    def _update_boot_dots(self, dots):
        self.log_textbox.configure(state="normal")
        content = self.log_textbox.get("1.0", "end-1c")
        lines = content.split('\n')
        
        base_text = "Waiting for emulator to boot"
        
        # Remove any trailing empty strings that split('\n') leaves from a trailing newline
        while lines and repr(lines[-1]) == "''":
            lines.pop()
            
        if lines and lines[-1].startswith(base_text):
            lines[-1] = base_text + ("." * dots)
            self.log_textbox.delete("1.0", "end")
            # Join lines and make sure there is a trailing newline
            self.log_textbox.insert("1.0", '\n'.join(lines) + '\n')
        else:
            self.log_textbox.insert("end", base_text + ("." * dots) + "\n")
            
        self.log_textbox.see("end")
        self.log_textbox.configure(state="disabled")

    def wipe_emulator(self):
        self.log_msg("-> Action: wipe_emulator()")
        if not os.path.exists(EMULATOR_EXE):
            return
        if messagebox.askyesno("Confirm", "Are you sure you want to factory reset this emulator? All saved data will be lost."):
            self.log_msg("Wiping data...")
            subprocess.Popen([EMULATOR_EXE, "-avd", "PortableAVD", "-wipe-data"], creationflags=subprocess.DETACHED_PROCESS | subprocess.CREATE_NEW_PROCESS_GROUP)

    def install_apk(self):
        self.log_msg("-> Action: install_apk()")
        if not os.path.exists(ADB_EXE):
            messagebox.showerror("Error", "ADB not found. Please create the device first.")
            return
            
        apk_path = filedialog.askopenfilename(title="Select APK File", filetypes=(("APK Files", "*.apk"), ("All Files", "*.*")))
        if apk_path:
            self.log_msg(f"Installing {os.path.basename(apk_path)}...")
            result = subprocess.run([ADB_EXE, "install", apk_path], capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
            self.log_msg(result.stdout)
            if "Success" in result.stdout:
                messagebox.showinfo("Success", "APK Installed Successfully!")
            else:
                self.log_msg(result.stderr)
                messagebox.showerror("Error", f"Failed to install APK:\n{result.stderr}")

if __name__ == "__main__":
    app = EmulatorApp()
    app.mainloop()
