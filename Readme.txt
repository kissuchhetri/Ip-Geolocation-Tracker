IP Geolocation Tracker
A feature-rich desktop application built with Python, Tkinter, and Requests. This tool enables users to perform deep lookups on IP addresses to retrieve geolocation data, ISP details, and network ownership information.

✨ Key Features
Dual API Support: Toggle between ipinfo.io and ip-api.com for diverse data points (ISP, ASN, Currency, Proxy detection, etc.).

One-Click Local Lookup: Quickly identify your own public IP and location details.

Interactive Maps: Automatically parses coordinates and provides a direct link to view the location in Google Maps.

Persistent History: Automatically saves a timestamped log of your lookups to a local file (ip_history.txt).

Clipboard Integration: Easily copy formatted results for use in reports or documentation.

Browser Shortcuts: Built-in links for Whois lookups to verify domain and IP ownership.

🏗️ Architecture & Logic
The application follows a modular Object-Oriented structure. Below is the high-level runtime flow:

Input Layer: Validates IPv4 format and manages API selection state.

Request Layer: Asynchronously fetches JSON data from REST APIs with error handling for network timeouts.

Formatting Engine: Parses disparate JSON structures from different providers into a unified, human-readable text block.

Storage Layer: Manages I/O operations for the history sidebar and local text file.

⌨️ Keyboard Shortcuts
To improve workflow speed for power users, the following shortcuts are available:

Shortcut	Action
Enter	Trigger Lookup
Ctrl + L	Lookup My IP
Ctrl + N	Clear All Fields
Ctrl + Q	Exit Application
F1	About & Help
🛠️ Installation
1. Prerequisites

Ensure you have Python 3.x installed. You will also need the requests library.

Bash
pip install requests
2. Running the App

Download the script and run it via terminal:

Bash
python ip_tracker.py
📝 Configuration & APIs
ipinfo.io: Excellent for quick geolocation and organization data.

ip-api.com: Provides advanced fields like Proxy/VPN detection, Currency, and Mobile network status.

History Management: The application creates ip_history.txt in the root directory. You can reload or clear this history directly from the Tools menu.