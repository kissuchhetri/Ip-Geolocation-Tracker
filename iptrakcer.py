import tkinter as tk
from tkinter import messagebox, ttk
import requests
import webbrowser
import datetime
import os

API_IPINFO = "https://ipinfo.io/{ip}/json"
API_IPAPI = "http://ip-api.com/json/{ip}?fields=status,message,query,country,countryCode,region,regionName,city,zip,lat,lon,timezone,currency,isp,org,as,asname,mobile,proxy,hosting"
HISTORY_FILE = "ip_history.txt"


class IPTrackerApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("IP Tracker (Geolocation)")
        self.root.geometry("880x480")
        self.root.resizable(False, False)

        self.use_my_ip_var = tk.BooleanVar(value=False)
        self.status_var = tk.StringVar(value="Ready")
        self.ip_var = tk.StringVar()
        self.api_choice = tk.StringVar(value="ipinfo")

        self.create_menu()
        self.create_main_frame()
        self.create_input_section()
        self.create_buttons_section()
        self.create_result_section()
        self.create_history_section()
        self.create_status_bar()

        self.current_loc = None

        self.load_history()
        self.bind_shortcuts()

    def create_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Clear", command=self.clear_all, accelerator="Ctrl+N")
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=self.root.quit, accelerator="Ctrl+Q")
        menubar.add_cascade(label="File", menu=file_menu)

        tools_menu = tk.Menu(menubar, tearoff=0)
        tools_menu.add_command(label="Lookup My IP", command=self.lookup_my_ip, accelerator="Ctrl+L")
        tools_menu.add_command(label="Reload History", command=self.load_history)
        tools_menu.add_command(label="Clear History", command=self.clear_history)
        menubar.add_cascade(label="Tools", menu=tools_menu)

        api_menu = tk.Menu(menubar, tearoff=0)
        api_menu.add_radiobutton(label="Use ipinfo.io", variable=self.api_choice, value="ipinfo")
        api_menu.add_radiobutton(label="Use ip-api.com", variable=self.api_choice, value="ipapi")
        menubar.add_cascade(label="API", menu=api_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="About", command=self.show_about, accelerator="F1")
        menubar.add_cascade(label="Help", menu=help_menu)

        self.root.config(menu=menubar)

    def create_main_frame(self):
        self.main_frame = ttk.Frame(self.root, padding=10)
        self.main_frame.pack(fill="both", expand=True)

    def create_input_section(self):
        input_frame = ttk.LabelFrame(self.main_frame, text="IP Input", padding=10)
        input_frame.grid(row=0, column=0, columnspan=2, sticky="nwe")

        label_ip = ttk.Label(
            input_frame,
            text="Enter IP address (optional, leave blank or check 'Use my IP'):"
        )
        label_ip.grid(row=0, column=0, columnspan=3, sticky="w")

        self.entry_ip = ttk.Entry(input_frame, width=35, textvariable=self.ip_var)
        self.entry_ip.grid(row=1, column=0, pady=5, sticky="w")

        self.chk_my_ip = ttk.Checkbutton(
            input_frame,
            text="Use my IP",
            variable=self.use_my_ip_var,
            command=self.on_use_my_ip_toggled,
        )
        self.chk_my_ip.grid(row=1, column=1, padx=5, sticky="w")

        ttk.Label(input_frame, text="API:").grid(row=1, column=2, padx=(20, 2), sticky="e")
        combo = ttk.Combobox(
            input_frame,
            state="readonly",
            width=12,
            textvariable=self.api_choice,
            values=("ipinfo", "ipapi"),
        )
        combo.grid(row=1, column=3, padx=2, sticky="w")

    def create_buttons_section(self):
        btn_frame = ttk.Frame(self.main_frame)
        btn_frame.grid(row=1, column=0, sticky="w", pady=(5, 5))

        self.btn_lookup = ttk.Button(btn_frame, text="Lookup", command=self.on_lookup)
        self.btn_lookup.grid(row=0, column=0, padx=3)

        self.btn_clear = ttk.Button(btn_frame, text="Clear", command=self.clear_all)
        self.btn_clear.grid(row=0, column=1, padx=3)

        self.btn_copy = ttk.Button(btn_frame, text="Copy Result", command=self.copy_result_to_clipboard)
        self.btn_copy.grid(row=0, column=2, padx=3)

        self.btn_open_map = ttk.Button(btn_frame, text="Open in Maps", command=self.open_in_maps)
        self.btn_open_map.grid(row=0, column=3, padx=3)

        self.btn_whois = ttk.Button(btn_frame, text="Whois (browser)", command=self.open_whois)
        self.btn_whois.grid(row=0, column=4, padx=3)

    def create_result_section(self):
        result_frame = ttk.LabelFrame(self.main_frame, text="Location info", padding=10)
        result_frame.grid(row=2, column=0, sticky="nwe", pady=(5, 5))

        self.text_result = tk.Text(result_frame, width=70, height=16, state="disabled", wrap="word")
        self.text_result.grid(row=0, column=0, sticky="nwe")

        scroll_y = ttk.Scrollbar(result_frame, orient="vertical", command=self.text_result.yview)
        scroll_y.grid(row=0, column=1, sticky="ns")
        self.text_result.configure(yscrollcommand=scroll_y.set)

    def create_history_section(self):
        history_frame = ttk.LabelFrame(self.main_frame, text="History", padding=10)
        history_frame.grid(row=0, column=2, rowspan=3, sticky="ns", padx=(10, 0))

        self.list_history = tk.Listbox(history_frame, width=35, height=20)
        self.list_history.grid(row=0, column=0, sticky="ns")

        self.list_history.bind("<<ListboxSelect>>", self.on_history_select)

        scroll_y = ttk.Scrollbar(history_frame, orient="vertical", command=self.list_history.yview)
        scroll_y.grid(row=0, column=1, sticky="ns")
        self.list_history.configure(yscrollcommand=scroll_y.set)

    def create_status_bar(self):
        status_frame = ttk.Frame(self.root)
        status_frame.pack(fill="x", side="bottom")

        self.status_label = ttk.Label(status_frame, textvariable=self.status_var, relief="sunken", anchor="w")
        self.status_label.pack(fill="x")

    def bind_shortcuts(self):
        self.root.bind("<Control-l>", lambda e: self.lookup_my_ip())
        self.root.bind("<Control-L>", lambda e: self.lookup_my_ip())
        self.root.bind("<Control-n>", lambda e: self.clear_all())
        self.root.bind("<Control-N>", lambda e: self.clear_all())
        self.root.bind("<Control-q>", lambda e: self.root.quit())
        self.root.bind("<Control-Q>", lambda e: self.root.quit())
        self.root.bind("<Return>", lambda e: self.on_lookup())
        self.root.bind("<F1>", lambda e: self.show_about())

    def set_status(self, message: str):
        self.status_var.set(message)
        self.status_label.update_idletasks()

    def validate_ip(self, ip: str) -> bool:
        ip = ip.strip()
        if not ip:
            return True
        parts = ip.split(".")
        if len(parts) != 4:
            return False
        for part in parts:
            if not part.isdigit():
                return False
            v = int(part)
            if v < 0 or v > 255:
                return False
        return True
    

    def get_ipinfo_data(self, ip: str):
        ip = ip.strip()
        url = API_IPINFO.format(ip=ip) if ip else API_IPINFO.format(ip="")
        try:
            r = requests.get(url, timeout=5)
            if r.status_code != 200:
                raise Exception(f"HTTP error: {r.status_code}")
            data = r.json()
            if "error" in data:
                msg = data["error"].get("message", "Unknown API error")
                raise Exception(msg)
            return data
        except requests.exceptions.RequestException as exc:
            raise Exception(f"Network error: {exc}") from exc

    def get_ipapi_data(self, ip: str):
        ip = ip.strip()
        url = API_IPAPI.format(ip=ip if ip else "")
        try:
            r = requests.get(url, timeout=5)
            if r.status_code != 200:
                raise Exception(f"HTTP error: {r.status_code}")
            data = r.json()
            if data.get("status") != "success":
                msg = data.get("message", "Unknown API error")
                raise Exception(msg)
            return data
        except requests.exceptions.RequestException as exc:
            raise Exception(f"Network error: {exc}") from exc

    def format_ipinfo(self, data: dict) -> str:
        ip_addr = data.get("ip", "N/A")
        hostname = data.get("hostname", "N/A")
        city = data.get("city", "N/A")
        region = data.get("region", "N/A")
        country = data.get("country", "N/A")
        loc = data.get("loc", "N/A")
        org = data.get("org", "N/A")
        postal = data.get("postal", "N/A")
        timezone = data.get("timezone", "N/A")

        self.current_loc = loc if loc and "," in loc else None

        lines = [
            f"API: ipinfo.io",
            f"IP: {ip_addr}",
            f"Hostname: {hostname}",
            f"City: {city}",
            f"Region: {region}",
            f"Country: {country}",
            f"Coordinates: {loc}",
            f"Postal: {postal}",
            f"Timezone: {timezone}",
            f"Org: {org}",
        ]
        return "\n".join(lines)

    def format_ipapi(self, data: dict) -> str:
        ip_addr = data.get("query", "N/A")
        country = data.get("country", "N/A")
        country_code = data.get("countryCode", "N/A")
        region = data.get("region", "N/A")
        region_name = data.get("regionName", "N/A")
        city = data.get("city", "N/A")
        zip_code = data.get("zip", "N/A")
        lat = data.get("lat", "N/A")
        lon = data.get("lon", "N/A")
        tz = data.get("timezone", "N/A")
        currency = data.get("currency", "N/A")
        isp = data.get("isp", "N/A")
        org = data.get("org", "N/A")
        as_name = data.get("asname", data.get("as", "N/A"))
        mobile = data.get("mobile", "N/A")
        proxy = data.get("proxy", "N/A")
        hosting = data.get("hosting", "N/A")

        self.current_loc = f"{lat},{lon}" if lat != "N/A" and lon != "N/A" else None

        lines = [
            f"API: ip-api.com",
            f"IP: {ip_addr}",
            f"Country: {country} ({country_code})",
            f"Region: {region_name} ({region})",
            f"City: {city}",
            f"ZIP: {zip_code}",
            f"Latitude: {lat}",
            f"Longitude: {lon}",
            f"Timezone: {tz}",
            f"Currency: {currency}",
            f"ISP: {isp}",
            f"Org: {org}",
            f"AS: {as_name}",
            f"Mobile: {mobile}",
            f"Proxy: {proxy}",
            f"Hosting: {hosting}",
        ]
        return "\n".join(lines)

    def update_result_box(self, text: str):
        self.text_result.config(state="normal")
        self.text_result.delete("1.0", tk.END)
        self.text_result.insert(tk.END, text)
        self.text_result.config(state="disabled")

    def add_to_history(self, ip: str):
        ip_display = ip.strip() if ip.strip() else "(my IP)"
        ts = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        entry = f"{ts} - {ip_display}"
        self.list_history.insert(tk.END, entry)
        try:
            with open(HISTORY_FILE, "a", encoding="utf-8") as f:
                f.write(entry + "\n")
        except OSError:
            pass

    def load_history(self):
        self.list_history.delete(0, tk.END)
        if not os.path.exists(HISTORY_FILE):
            return
        try:
            with open(HISTORY_FILE, "r", encoding="utf-8") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        self.list_history.insert(tk.END, line)
            self.set_status("History loaded")
        except OSError:
            self.set_status("Unable to load history")

    def clear_history(self):
        self.list_history.delete(0, tk.END)
        try:
            if os.path.exists(HISTORY_FILE):
                os.remove(HISTORY_FILE)
            self.set_status("History cleared")
        except OSError:
            self.set_status("Unable to clear history file")

    def on_use_my_ip_toggled(self):
        if self.use_my_ip_var.get():
            self.entry_ip.configure(state="disabled")
        else:
            self.entry_ip.configure(state="normal")

    def on_lookup(self):
        ip = "" if self.use_my_ip_var.get() else self.ip_var.get()
        if not self.validate_ip(ip):
            messagebox.showerror("Invalid IP", "Please enter a valid IPv4 address.")
            return

        self.set_status("Looking up IP information...")
        self.root.update_idletasks()

        api = self.api_choice.get()
        try:
            if api == "ipinfo":
                data = self.get_ipinfo_data(ip)
                result_text = self.format_ipinfo(data)
            else:
                data = self.get_ipapi_data(ip)
                result_text = self.format_ipapi(data)
        except Exception as exc:
            messagebox.showerror("Error", str(exc))
            self.set_status("Error during lookup")
            return

        self.update_result_box(result_text)
        self.add_to_history(ip)
        self.set_status("Lookup completed")

    def clear_all(self):
        self.ip_var.set("")
        self.use_my_ip_var.set(False)
        self.entry_ip.configure(state="normal")
        self.current_loc = None
        self.update_result_box("")
        self.set_status("Cleared")

    def copy_result_to_clipboard(self):
        try:
            text = self.text_result.get("1.0", tk.END).strip()
            if not text:
                messagebox.showinfo("Copy Result", "There is no result to copy.")
                return
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.set_status("Result copied to clipboard")
        except tk.TclError:
            self.set_status("Unable to access clipboard")

    def open_in_maps(self):
        coords = self.current_loc
        if not coords or "," not in coords:
            text = self.text_result.get("1.0", tk.END)
            lines = text.splitlines()
            for line in lines:
                if "Coordinates:" in line:
                    c = line.split(":", 1)[1].strip()
                    coords = c
                    break
                if "Latitude:" in line and "Longitude:" in text:
                    lat = line.split(":", 1)[1].strip()
                    lon_line = [ln for ln in lines if ln.startswith("Longitude:")]
                    if lon_line:
                        lon = lon_line[0].split(":", 1)[1].strip()
                        coords = f"{lat},{lon}"
                    break

        if not coords or "," not in coords:
            messagebox.showinfo("Open in Maps", "No valid coordinates found.")
            return

        lat, lon = coords.split(",", 1)
        lat = lat.strip()
        lon = lon.strip()
        if not lat or not lon:
            messagebox.showinfo("Open in Maps", "No valid coordinates found.")
            return

        url = f"https://www.google.com/maps?q={lat},{lon}"
        webbrowser.open(url)
        self.set_status("Opening coordinates in browser")

    def open_whois(self):
        ip = "" if self.use_my_ip_var.get() else self.ip_var.get().strip()
        if not ip:
            messagebox.showinfo("Whois", "Enter an IP or uncheck 'Use my IP' and look it up first.")
            return
        url = f"https://who.is/whois-ip/ip-address/{ip}"
        webbrowser.open(url)
        self.set_status("Opening whois in browser")

    def on_history_select(self, event):
        sel = self.list_history.curselection()
        if not sel:
            return
        idx = sel[0]
        value = self.list_history.get(idx)
        if " - " in value:
            ip_part = value.split(" - ", 1)[1]
        else:
            ip_part = ""

        if ip_part == "(my IP)":
            self.use_my_ip_var.set(True)
            self.entry_ip.configure(state="disabled")
            self.ip_var.set("")
        else:
            self.use_my_ip_var.set(False)
            self.entry_ip.configure(state="normal")
            self.ip_var.set(ip_part)

    def lookup_my_ip(self):
        self.use_my_ip_var.set(True)
        self.entry_ip.configure(state="disabled")
        self.on_lookup()

    def show_about(self):
        message = (
            "IP Tracker (Geolocation)\n"
            "Uses ipinfo.io or ip-api.com to get location and ISP data\n"
            "Keyboard shortcuts: Ctrl+L (My IP), Ctrl+N (Clear), Ctrl+Q (Quit), Enter (Lookup)."
        )
        messagebox.showinfo("About", message)


def main():
    root = tk.Tk()
    app = IPTrackerApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()

