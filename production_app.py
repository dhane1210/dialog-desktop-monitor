import customtkinter as ctk
import threading
import time
import re
import os
import sys
import datetime
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.common.by import By

# --- CONFIGURATION ---
AUTO_REFRESH_MINUTES = 60  # Pings server every hour to keep session alive
APP_TITLE = "Dialog Command Center"

# Path Setup (Works for both Python script and .exe)
if getattr(sys, 'frozen', False):
    application_path = os.path.dirname(sys.executable)
else:
    application_path = os.path.dirname(os.path.abspath(__file__))

CHROME_DATA_PATH = os.path.join(application_path, "browser_data")

class DialogWidget(ctk.CTk):
    def __init__(self):
        super().__init__()

        # 1. Window Configuration
        self.title(APP_TITLE)
        self.geometry("350x240")
        self.resizable(False, False)
        ctk.set_appearance_mode("Dark")
        
        # 2. Grid Layout Setup
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # 3. Build UI Components
        self.create_login_ui()
        self.create_dashboard_ui()
        
        # 4. Start Application
        # Default to showing "Connecting..." status
        self.show_frame("dash") 
        self.lbl_status.configure(text="Initializing...")
        
        # Trigger first update immediately
        self.start_refresh_thread(manual=False)
        
        # Start the "Keep Alive" timer
        self.schedule_auto_refresh()

    def create_login_ui(self):
        """Creates the 'Connect Account' screen"""
        self.frame_login = ctk.CTkFrame(self, fg_color="transparent")
        
        lbl_icon = ctk.CTkLabel(self.frame_login, text="🔒", font=("Arial", 40))
        lbl_icon.pack(pady=(30, 10))
        
        lbl_msg = ctk.CTkLabel(self.frame_login, text="Session Expired", font=("Roboto Medium", 16))
        lbl_msg.pack()
        
        lbl_sub = ctk.CTkLabel(self.frame_login, text="Please log in to sync your data.", font=("Arial", 12), text_color="gray")
        lbl_sub.pack(pady=(0, 20))

        self.btn_login = ctk.CTkButton(
            self.frame_login, 
            text="CONNECT ACCOUNT", 
            command=self.start_manual_login, 
            fg_color="#1565C0", 
            hover_color="#0D47A1",
            height=40,
            font=("Roboto Medium", 12)
        )
        self.btn_login.pack(pady=10, padx=40, fill="x")

    def create_dashboard_ui(self):
        """Creates the Main Data Display"""
        self.frame_dash = ctk.CTkFrame(self, fg_color="#1a1a1a") # Darker background
        
        # -- Card Container --
        self.card = ctk.CTkFrame(self.frame_dash, fg_color="#2b2b2b", corner_radius=15)
        self.card.pack(pady=20, padx=20, fill="both", expand=True)
        
        # Title
        self.lbl_card_title = ctk.CTkLabel(self.card, text="ANYTIME DATA", font=("Arial", 11, "bold"), text_color="#aaaaaa")
        self.lbl_card_title.pack(pady=(15, 0))

        # Data Value (The Hero)
        self.lbl_data = ctk.CTkLabel(self.card, text="-- GB", font=("Roboto", 42, "bold"), text_color="#00E676")
        self.lbl_data.pack(pady=(0, 0))

        # Balance Value
        self.lbl_money = ctk.CTkLabel(self.card, text="Rs. --", font=("Roboto Medium", 18), text_color="white")
        self.lbl_money.pack(pady=(5, 10))
        
        # Divider
        self.divider = ctk.CTkFrame(self.card, height=2, fg_color="#404040")
        self.divider.pack(fill="x", padx=20, pady=5)

        # Footer (Status + Refresh)
        self.footer_frame = ctk.CTkFrame(self.card, fg_color="transparent")
        self.footer_frame.pack(fill="x", padx=20, pady=(5, 15))

        self.lbl_status = ctk.CTkLabel(self.footer_frame, text="Last updated: Never", font=("Arial", 10), text_color="gray")
        self.lbl_status.pack(side="left")

        self.btn_refresh = ctk.CTkButton(
            self.footer_frame, 
            text="↻", 
            width=30, 
            height=30, 
            command=lambda: self.start_refresh_thread(manual=True),
            fg_color="#404040", 
            hover_color="#606060"
        )
        self.btn_refresh.pack(side="right")

    def show_frame(self, frame_name):
        self.frame_login.grid_forget()
        self.frame_dash.grid_forget()
        if frame_name == "login":
            self.frame_login.grid(row=0, column=0, sticky="nsew")
        elif frame_name == "dash":
            self.frame_dash.grid(row=0, column=0, sticky="nsew")

    def schedule_auto_refresh(self):
        """Automatically refreshes every X minutes to keep session alive"""
        self.after(AUTO_REFRESH_MINUTES * 60 * 1000, self.auto_refresh_job)

    def auto_refresh_job(self):
        print("[-] Auto-refresh triggered (Keep-Alive)")
        self.start_refresh_thread(manual=False)
        self.schedule_auto_refresh()

    # --- LOGIC: BROWSER HANDLING ---

    def start_manual_login(self):
        self.btn_login.configure(state="disabled", text="Opening Chrome...")
        threading.Thread(target=self.run_login_browser).start()

    def run_login_browser(self):
        try:
            options = webdriver.ChromeOptions()
            options.add_argument(f"user-data-dir={CHROME_DATA_PATH}")
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)
            driver.get("https://www.dialog.lk/mydialog-web")
            
            while True:
                try:
                    _ = driver.window_handles
                    time.sleep(1)
                except:
                    break 
            
            self.after(0, lambda: self.start_refresh_thread(manual=True))
        except Exception:
            self.after(0, lambda: self.btn_login.configure(state="normal", text="TRY AGAIN"))

    def start_refresh_thread(self, manual=True):
        if manual:
            self.lbl_status.configure(text="Updating...", text_color="#FFC107") # Amber color
            self.btn_refresh.configure(state="disabled")
        
        threading.Thread(target=self.fetch_data_logic).start()

    def fetch_data_logic(self):
        money_val = None
        data_val = None
        success = False

        try:
            options = webdriver.ChromeOptions()
            options.add_argument(f"user-data-dir={CHROME_DATA_PATH}")
            options.add_argument("--headless=new") # Optimized headless mode
            options.add_argument("--log-level=3")
            
            service = Service(ChromeDriverManager().install())
            driver = webdriver.Chrome(service=service, options=options)

            try:
                driver.get("https://www.dialog.lk/mydialog-web")
                time.sleep(5) 

                # 1. Grab Text
                full_text = driver.find_element("tag name", "body").get_attribute("innerText")
                
                # 2. Check Money
                money_match = re.search(r"Rs\.\s*([\d,]+\.\d{2})", full_text)
                if money_match:
                    money_val = money_match.group(0)
                    success = True

                    # 3. Check Data (Try to click tab if needed)
                    data_matches = re.findall(r"(\d+\.\d+\s*GB)", full_text)
                    if not data_matches:
                        try:
                            driver.find_element(By.XPATH, "//*[text()='DATA']").click()
                            time.sleep(2)
                            full_text_2 = driver.find_element("tag name", "body").get_attribute("innerText")
                            data_matches = re.findall(r"(\d+\.\d+\s*GB)", full_text_2)
                        except:
                            pass
                    
                    if data_matches:
                        data_val = data_matches[0]

            finally:
                driver.quit()

        except Exception as e:
            print(f"Fetch Error: {e}")

        self.after(0, lambda: self.update_ui(success, data_val, money_val))

    def update_ui(self, success, data, money):
        now_str = datetime.datetime.now().strftime("%I:%M %p")
        
        if success:
            # Format Data
            final_data = data if data else "0 GB"
            final_money = money if money else "Rs. 0.00"
            
            self.lbl_data.configure(text=final_data)
            self.lbl_money.configure(text=final_money)
            self.lbl_status.configure(text=f"Updated: {now_str}", text_color="gray")
            
            self.show_frame("dash")
            self.btn_refresh.configure(state="normal")
            self.btn_login.configure(state="normal", text="CONNECT ACCOUNT")
        else:
            self.show_frame("login")
            self.btn_login.configure(state="normal", text="CONNECT ACCOUNT")

if __name__ == "__main__":
    app = DialogWidget()
    app.mainloop()