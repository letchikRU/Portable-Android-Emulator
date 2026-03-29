# Portable Android Emulator Manager 📱🚀

![Project Banner](banner.PNG)

**Portable Android Emulator Manager** is a lightweight, all-in-one Python utility designed to simplify the process of setting up and running Android virtual devices on Windows — completely portably.

Unlike the standard Android Studio installation, which scatters data across your `C:\Users` folder, this manager keeps everything (SDK, AVDs, settings, and logs) inside a single, self-contained directory. Move your folder to another drive or PC, and your emulator stays exactly the same!

---

## ✨ Key Features

- **📂 100% Portable**: All SDK tools, system images, and virtual devices are stored in the `Android_Portable_System` sub-folder.
- **⚡ Automated Setup**: One-click download and configuration of Google's command-line tools, platform-tools, and emulator binaries.
- **📱 Device Variety**: Choose from multiple Android versions (API 27 up to API 34) and pre-configured screen resolutions (Phone, Tablet, TV, etc.).
- **📦 Built-in APK Installer**: Easily install your apps directly into the running emulator with a single button.
- **🛠️ Advanced Controls**: 
  - **Cold Boot**: Skip snapshots for a fresh start.
  - **Disable Audio**: Save system resources.
  - **Wipe Data**: Quick factory reset for your virtual device.
- **🚀 Performance Optimized**: Automatically configures 4GB RAM, 4 CPU cores, and GPU hardware acceleration for a smooth experience.

---

## 🚀 Getting Started

### Prerequisites

- **Windows 10/11**
- **Hardware Virtualization Enabled**: Ensure "Windows Hypervisor Platform" is enabled in Windows Features for best performance.
- **Python 3.11+** (if running from source).

### Installation (Source)

1. Clone the repository:
   ```bash
   git clone https://github.com/your-username/Portable-Android-Emulator.git
   cd Portable-Android-Emulator/AndroidEmulatorApp
   ```

2. Install dependencies:
   ```bash
   pip install customtkinter
   ```

3. Run the application:
   ```bash
   python main.py
   ```

### Using the Portable Executable

If you are using the pre-built version, simply run `Portable_Android_Emulator.exe` from the `Release` folder. No installation required!

---

## 🛠️ Usage Guide

1. **Step 1: Setup**: Select your desired Android version from the dropdown and click **"Automated Download & Build"**. The app will handle the heavy lifting of downloading Google's SDK.
2. **Step 2: Configure**: Choose your screen resolution and optional settings (Cold Boot, No Audio).
3. **Step 3: Launch**: Click **"Launch Emulator"**. The first boot might take a minute, but subsequent boots are much faster!
4. **Step 4: Debug/Install**: Use the **"Install APK"** button to load your own applications for testing.

---

## 🛡️ Security & Privacy

This application interacts directly with Google's official Android SDK servers to download system images and tools. No data is sent to external third-party servers. All emulator data remains local to your folder.

---

## 🤝 Contributing

Contributions are welcome! If you have ideas for new features or encounter any bugs, feel free to open an issue or submit a pull request.

---

## 📜 License

This project is open-source and released under the [MIT License](LICENSE). 

*(Note: The Android SDK tools and system images are subject to Google's own terms and conditions.)*

---

**Developed with ❤️ by Pinku** (or your name)
