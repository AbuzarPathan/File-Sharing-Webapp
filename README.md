# Local FileShare Server 🌐

A simple, cross-platform Python script that launches a local web server with a graphical user interface (GUI) and a QR code for easy file sharing within a local network.

This utility is designed for quick, hassle-free file sharing with other devices (like smartphones or other computers) connected to the same Wi-Fi or local network. It automatically serves files from your **Downloads** folder.

## ✨ Features

* **GUI Interface:** A user-friendly Tkinter GUI displays all necessary information and provides an "Open Server" button.
* **QR Code Generation:** Generates a scannable QR code for the server link, allowing mobile devices to connect instantly.
* **Auto IP Detection:** Automatically detects the host machine's local IP address.
* **Default Downloads Folder:** Serves files directly from the host machine's **Downloads** folder for convenience.
* **Cross-Platform:** Works on Windows, macOS, and Linux, as long as Python and the necessary dependencies are installed.

## 🚀 Getting Started

### Prerequisites

You need **Python 3.x** installed on your system.
This project uses several external Python libraries. You can install them all at once using `pip`:

```bash
pip install pyqrcode pypng Pillow termcolor