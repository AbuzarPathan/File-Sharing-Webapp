import http.server
import socket
import socketserver
import webbrowser
import pyqrcode
import os
import threading
import tkinter as tk
from tkinter import messagebox
from PIL import Image, ImageTk
from termcolor import colored
import urllib.parse
import datetime

# --- Configuration ---
PORT = 8010
# Automatically get the path to Downloads folder
downloads_folder = os.path.join(os.path.expanduser("~"), "Downloads")
SERVER_NAME = "Local FileShare Server"
# ---------------------

# Check if the path exists before changing
if os.path.exists(downloads_folder):
    os.chdir(downloads_folder)
    print(colored(f"Serving files from: {downloads_folder}", "green"))
else:
    print(colored("Downloads folder not found. Using current directory instead.", "yellow"))

# Get local IP address
s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
s.connect(("8.8.8.8", 80))
local_ip = s.getsockname()[0]
s.close()
link = f"http://{local_ip}:{PORT}"

# Generate QR code and save as PNG
qr = pyqrcode.create(link)
qr.png("myqr_styled.png", scale=6)

# --- Custom Handler with Modern UI ---

class StyledHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    
    def list_directory(self, path):
        """Helper to generate the styled directory listing HTML."""
        
        # Get list of files and sort them (directories first)
        file_list = []
        for name in os.listdir(path):
            if name in ('myqr_styled.png', 'file_sharing_styled.py'):  # Exclude server files
                continue
            
            fullname = os.path.join(path, name)
            displayname = linkname = name
            
            is_dir = os.path.isdir(fullname)
            
            if is_dir:
                displayname = f'<i class="fas fa-folder"></i> {name}/'
                linkname = f'{name}/'
            else:
                try:
                    size_bytes = os.path.getsize(fullname)
                    # Convert to human-readable size
                    if size_bytes < 1024:
                        size_str = f"{size_bytes} B"
                    elif size_bytes < 1024 * 1024:
                        size_str = f"{size_bytes / 1024:.2f} KB"
                    elif size_bytes < 1024 * 1024 * 1024:
                        size_str = f"{size_bytes / (1024 * 1024):.2f} MB"
                    else:
                        size_str = f"{size_bytes / (1024 * 1024 * 1024):.2f} GB"

                    modified_time = datetime.datetime.fromtimestamp(os.path.getmtime(fullname)).strftime('%Y-%m-%d %H:%M:%S')
                    displayname = f'<i class="fas fa-file"></i> {name}'
                except OSError:
                    size_str = '-'
                    modified_time = '-'

            file_list.append({
                'name': displayname,
                'link': urllib.parse.quote(linkname),
                'size': size_str if not is_dir else '<i class="fas fa-layer-group"></i> Directory',
                'modified': modified_time if not is_dir else '-'
            })
        
        # --- HTML Template with inline CSS ---
        encoded_path = urllib.parse.quote(self.path)
        if encoded_path == '/':
            up_dir_link = ''
        else:
            up_dir = os.path.join(path, os.pardir)
            up_dir_link = f'<li><a href="{urllib.parse.quote(os.pardir)}/"><i class="fas fa-level-up-alt"></i> Parent Directory</a></li>'

        html_content = f"""
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>{SERVER_NAME} - {self.path}</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/font-awesome/5.15.4/css/all.min.css">
    <style>
        :root {{
            --primary-color: #3498db;
            --background-color: #f4f7f6;
            --card-background: #ffffff;
            --text-color: #2c3e50;
            --link-color: #2980b9;
            --shadow: 0 4px 12px rgba(0, 0, 0, 0.08);
            --border-radius: 8px;
        }}
        body {{
            font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif;
            margin: 0;
            padding: 20px;
            background-color: var(--background-color);
            color: var(--text-color);
        }}
        .container {{
            max-width: 900px;
            margin: 0 auto;
            background: var(--card-background);
            padding: 25px;
            border-radius: var(--border-radius);
            box-shadow: var(--shadow);
        }}
        h1 {{
            color: var(--primary-color);
            border-bottom: 2px solid #ecf0f1;
            padding-bottom: 10px;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
        }}
        h1 i {{
            margin-right: 10px;
            font-size: 1.2em;
        }}
        .current-path {{
            margin-bottom: 15px;
            font-size: 1.1em;
            color: #7f8c8d;
        }}
        table {{
            width: 100%;
            border-collapse: collapse;
            text-align: left;
            margin-top: 20px;
        }}
        th, td {{
            padding: 12px 15px;
            border-bottom: 1px solid #ecf0f1;
        }}
        th {{
            background-color: #f8f9fa;
            color: #34495e;
            font-weight: 600;
            text-transform: uppercase;
            font-size: 0.9em;
        }}
        tr:hover {{
            background-color: #f9f9f9;
        }}
        a {{
            color: var(--link-color);
            text-decoration: none;
            transition: color 0.2s;
        }}
        a:hover {{
            color: var(--primary-color);
            text-decoration: underline;
        }}
        .fa-folder, .fa-file {{
            margin-right: 5px;
            color: #f1c40f; /* Folder color */
        }}
        .fa-file {{
            color: #95a5a6; /* File color */
        }}
        .fa-level-up-alt {{
            color: #e74c3c;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1><i class="fas fa-server"></i> {SERVER_NAME}</h1>
        <div class="current-path">Current Directory: <strong>{self.path}</strong></div>
        
        <table>
            <thead>
                <tr>
                    <th>Name</th>
                    <th style="width: 150px;">Size</th>
                    <th style="width: 200px;">Last Modified</th>
                </tr>
            </thead>
            <tbody>
                {up_dir_link if self.path != '/' else ''}
        """

        # Add file entries
        for file_info in file_list:
            html_content += f"""
                <tr>
                    <td><a href="{file_info['link']}">{file_info['name']}</a></td>
                    <td>{file_info['size']}</td>
                    <td>{file_info['modified']}</td>
                </tr>
            """

        # Close HTML
        html_content += """
            </tbody>
        </table>
        
        <p style="margin-top: 30px; text-align: center; color: #999;">
            Serving from Downloads folder at {link}
        </p>
    </div>
</body>
</html>
"""
        # Send response
        encoded = html_content.encode('utf-8')
        f = self.send_response(200)
        self.send_header("Content-type", "text/html; charset=%s" % 'utf-8')
        self.send_header("Content-Length", str(len(encoded)))
        self.end_headers()
        
        if self.command != 'HEAD':
            self.wfile.write(encoded)
        
        return None

    def translate_path(self, path):
        """Translates the URL path to a local filesystem path."""
        # Use the base class's translation but ensure it stays within the current directory
        # (which is the Downloads folder because of os.chdir)
        return http.server.SimpleHTTPRequestHandler.translate_path(self, path)

    def do_GET(self):
        """Handle GET request. If it's a directory, generate the custom UI."""
        # Check if the requested path is a directory
        local_path = self.translate_path(self.path)
        
        if os.path.isdir(local_path):
            if not self.path.endswith('/'):
                # Redirect to add trailing slash for directory
                self.send_response(301)
                self.send_header("Location", self.path + "/")
                self.end_headers()
                return
            
            # Serve custom directory listing
            return self.list_directory(local_path)
        else:
            # Serve the file directly
            return http.server.SimpleHTTPRequestHandler.do_GET(self)

# --- Tkinter GUI Setup (Remains similar) ---

root = tk.Tk()
root.title(SERVER_NAME)
root.geometry("400x450")
root.resizable(False, False) # Prevent resizing

# Define modern colors
COLOR_TITLE = "#2c3e50"
COLOR_LINK = "#3498db"
COLOR_BUTTON_BG = "#2ecc71"
COLOR_FOOTER = "#7f8c8d"

title_label = tk.Label(root, text=f"Welcome to {SERVER_NAME}!", font=("Helvetica", 16, "bold"), fg=COLOR_TITLE)
title_label.pack(pady=15)

link_label = tk.Label(root, text=f"Server Link:", font=("Helvetica", 12), fg=COLOR_LINK)
link_label.pack(pady=5)

link_display = tk.Label(root, text=link, font=("Helvetica", 10, "underline"), fg=COLOR_TITLE, cursor="hand2")
link_display.pack(pady=0)

def open_browser():
    webbrowser.open(link)

link_display.bind("<Button-1>", lambda e: open_browser()) # Make the link itself clickable

open_button = tk.Button(root, text="Open Server in Browser", font=("Helvetica", 12), command=open_browser, fg="#fff", bg=COLOR_BUTTON_BG, activebackground="#27ae60", relief="flat")
open_button.pack(pady=10)

img = Image.open("myqr_styled.png")
img = ImageTk.PhotoImage(img)
qr_label = tk.Label(root, image=img)
qr_label.pack(pady=5)

footer_label = tk.Label(root, text="Scan the QR code or click the link to open!", font=("Helvetica", 10), fg=COLOR_FOOTER)
footer_label.pack(side="bottom", pady=10)

# --- Server Start ---

def start_server():
    try:
        with socketserver.TCPServer(("", PORT), StyledHTTPRequestHandler) as httpd:
            print(colored(f"{SERVER_NAME} is running at port {PORT}!", "green"))
            print(colored(f"Access it in your browser: {link}", "magenta"))
            print(colored("Or scan the QR code to open it on your device!", "blue"))
            httpd.serve_forever()
    except OSError as e:
        # Handle "Address already in use" error
        if "Address already in use" in str(e):
            messagebox.showerror("Error", f"Port {PORT} is already in use. Please close the other application or change the PORT variable in the script.")
            root.quit()
        else:
            messagebox.showerror("Error", f"An error occurred: {e}")
            root.quit()
    except Exception as e:
        messagebox.showerror("Error", f"An unexpected error occurred: {e}")
        root.quit()

server_thread = threading.Thread(target=start_server, daemon=True)
server_thread.start()

# Start the Tkinter main loop
root.mainloop()

# Clean up QR code file
if os.path.exists("myqr_styled.png"):
    os.remove("myqr_styled.png")