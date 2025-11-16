""""
PRODUCT INVENTORY VOICE ASSISTANT
--------------------------------------------------------------

Features:
- Offline voice assistant for store owners & customers
- Dual tone system (owner voice vs customer voice)
- Physics-inspired analytics (Momentum, Energy, Heatmap)
- Daily reports + item movement prediction
- Demo Mode (no microphone required for reviewers)
- Voice/Text commands:
    "add 5 sugar"
    "remove chips"
    "search rice"
    "restock biscuits"
    "report today"
    "logout"
- Clean UI using CustomTkinter

Physics Concepts Used (explained simply inside code):
----------------------------------------------------
1. Momentum = total quantity sold
   → used as a "movement speed" of a product (how fast it sells)

2. Energy = 0.5 * momentum * (relative_rate^2)
   → measures intensity of selling — helps identify "hot products"

3. Heatmap = momentum / max(momentum)
   → tells what products move fastest in store

These calculations form the “intelligent suggestion engine”.
"""

import customtkinter as ctk
import json, os, datetime, threading
import pyttsx3
import speech_recognition as sr

# ---------------------------------------------------------------
#                     DEMO MODE SWITCH
# ---------------------------------------------------------------
# If True → Text commands instead of microphone.
# If False → Real microphone voice commands.
DEMO_MODE = True
# it is helpful if microphone is not connected.

# ---------------------------------------------------------------
#                     FILE PATHS
# ---------------------------------------------------------------
PRODUCTS_FILE = "products.json"
SALES_FILE = "sales_history.json"
REPORT_FILE = "daily_report.json"


# ---------------------------------------------------------------
#                     GLOBAL DATA
# ---------------------------------------------------------------
products = []

# Demo credentials (safe for testing)
USERS = {
    "admin": {"password": "admin123", "role": "admin"}, # for shopkeeper (admin)
    "rahul": {"password": "user123", "role": "user"} # for customer (user)
}


# ---------------------------------------------------------------
#                JSON READ / DATA UTILS
# ---------------------------------------------------------------
def load_json(file):
    if os.path.exists(file):
        try:
            with open(file, "r") as f:
                return json.load(f)
        except json.JSONDecodeError:
            return []
    return []


def save_json(file, data):
    with open(file, "w") as f:
        json.dump(data, f, indent=4)


# ---------------------------------------------------------------
#                    PRODUCT FUNCTIONS
# ---------------------------------------------------------------
def load_products():
    global products
    products = load_json(PRODUCTS_FILE)

    # If no products exist → load safe demo defaults
    if not products:
        products = [
            {"name": "rice", "category": "grocery", "stock": 20, "price": 60},
            {"name": "sugar", "category": "grocery", "stock": 10, "price": 45},
            {"name": "biscuits", "category": "snacks", "stock": 30, "price": 20}
        ]
        save_products()



def save_products():
    save_json(PRODUCTS_FILE, products)


def add_product(name, category, stock, price):
    """
    Safer product add:
    - Validate empty name
    - Convert types safely
    - Avoid duplicates (increase stock instead)
    """
    name = str(name).strip()
    if not name:
        return False

    category = str(category).strip() or "misc"

    try:
        stock = int(stock)
        price = float(price)
    except ValueError:
        return False

    # Duplicate handling
    for p in products:
        if p["name"].lower() == name.lower():
            p["stock"] += stock
            p["price"] = price
            save_products()
            return True

    products.append({
        "name": name,
        "category": category,
        "stock": stock,
        "price": price
    })
    save_products()
    return True


def remove_product(name):
    global products
    name = name.lower().strip()
    products = [p for p in products if p["name"].lower() != name]
    save_products()


# ---------------------------------------------------------------
#                     VOICE-COMMAND
# ---------------------------------------------------------------
def speak(text, role="owner"):
    """
    Non-blocking TTS (plays in background thread).
    Owner → slower business tone
    Customer → faster friendly tone
    """
    def _s():
        engine = pyttsx3.init()
        engine.setProperty("rate", 160 if role == "owner" else 190)
        engine.say(text)
        engine.runAndWait()

    threading.Thread(target=_s, daemon=True).start()


# ---------------------------------------------------------------
#              PHYSICS-INSPIRED SALES ANALYTICS
# ---------------------------------------------------------------
# Some new features added
def record_sale(product, qty=1):
    """
    Each search or sale increments momentum.
    Momentum = movement speed of items.
    """
    sale = {
        "product": product,
        "quantity": qty,
        "timestamp": datetime.datetime.now().isoformat()
    }
    data = load_json(SALES_FILE)
    data.append(sale)
    save_json(SALES_FILE, data)


def calculate_momentum_energy():
    """
    Core Physics Concept:
    ---------------------------------
    Momentum (p) = Sum of quantities sold
    Energy (E) = 0.5 * p * (relative_rate^2)

    Explanation:
    - momentum = "speed" of product movement
    - energy = "intensity" of demand
    -> just trying to put new logic in code
    """
    sales = load_json(SALES_FILE)
    momentum = {}
    energy = {}

    for sale in sales:
        product = sale["product"]
        qty = sale["quantity"]
        momentum[product] = momentum.get(product, 0) + qty

    total = sum(momentum.values()) or 1

    for product, m in momentum.items():
        rate = m / total        # relative rate among other products
        energy[product] = 0.5 * m * (rate ** 2)

    return momentum, energy


def generate_daily_report():
    """
    Creates:
    - Top selling product
    - Heatmap (how fast each item moves)
    - Physics summary
    """
    momentum, energy = calculate_momentum_energy()

    if not momentum:
        return None

    top_items = sorted(momentum.items(), key=lambda x: x[1], reverse=True)
    hottest = top_items[0][0]

    heatmap = {p: round(momentum[p] / max(momentum.values()), 2) for p in momentum}

    report = {
        "date": datetime.date.today().isoformat(),
        "top_selling": hottest,
        "heatmap": heatmap,
        "energy": {k: round(v, 3) for k, v in energy.items()},
        "summary": f"Top product: {hottest} with momentum={momentum[hottest]}"
    }

    save_json(REPORT_FILE, report)
    return report


# ---------------------------------------------------------------
#                    VOICE / TEXT COMMANDS
# ---------------------------------------------------------------
recognizer = sr.Recognizer()

def listen_command():
    """
    Handles both:
    - DEMO MODE → typed commands
    - VOICE MODE → microphone + Google SR
    Adds clear SR error messaging.
    """

    if DEMO_MODE:
        cmd = input("DEMO MODE > Enter command: ").strip().lower()
        return cmd

    with sr.Microphone() as src:
        print("🎤 Listening...")
        recognizer.adjust_for_ambient_noise(src, duration=0.6)
        try:
            audio = recognizer.listen(src, timeout=6, phrase_time_limit=5)
        except sr.WaitTimeoutError:
            speak("No voice detected.")
            return ""

    try:
        return recognizer.recognize_google(audio).lower()

    except sr.UnknownValueError:
        speak("Sorry, I didn't catch that.")
        return ""

    except sr.RequestError:
        speak("Speech recognition service unavailable. Switch to demo mode or check internet.")
        return ""


# -------------------------- COMMAND PARSER ----------------------

def process_command(cmd, role, admin_page=None, user_page=None):
    if not cmd:
        return

    words = cmd.split()

    # LOGOUT --------------------------
    if "logout" in cmd:
        speak("Logging you out.", "owner")
        admin_page.master.switch_frame(LoginPage)
        return

    # SEARCH (customer) ----------------
    if "search" in cmd and user_page:
        term = cmd.replace("search", "").strip()
        user_page.search_entry.delete(0, "end")
        user_page.search_entry.insert(0, term)
        user_page.search_products()
        speak(f"Searching for {term}", "customer")
        return

    # REPORT ---------------------------
    if "report" in cmd or "today" in cmd:
        report = generate_daily_report()
        if report:
            speak(f"Top selling item is {report['top_selling']}", "owner")
        else:
            speak("No sales today.", "owner")
        return

    # ADD PRODUCT (admin) -------------
    if "add" in words and admin_page:
        qty = 1
        for w in words:
            if w.isdigit():
                qty = int(w)

        try:
            idx = words.index("add")
            name = words[idx + 1]
        except Exception:
            speak("Add command unclear.", "owner")
            return

        category = "misc"
        if "in" in words:
            category = words[words.index("in") + 1]

        add_product(name, category, qty, 50)
        admin_page.refresh_products()
        speak(f"Added {qty} units of {name}", "owner")
        return

    # REMOVE ---------------------------
    if "remove" in cmd and admin_page:
        term = cmd.replace("remove", "").strip()
        remove_product(term)
        admin_page.refresh_products()
        speak(f"Removed {term}", "owner")
        return

    # RESTOCK --------------------------
    if "restock" in cmd and admin_page:
        item = cmd.replace("restock", "").strip()
        for p in products:
            if item in p["name"].lower():
                p["stock"] += 10
        save_products()
        admin_page.refresh_products()
        speak(f"{item} restocked successfully.", "owner")
        return

    speak("Command not recognized.", "owner")


# ---------------------------------------------------------------
#                     GUI PAGES
# ---------------------------------------------------------------

class LoginPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)

        ctk.CTkLabel(self, text="Inventory Login", font=("Arial Rounded MT Bold", 28)).pack(pady=40)

        self.username_entry = ctk.CTkEntry(self, placeholder_text="Username", width=300)
        self.password_entry = ctk.CTkEntry(self, placeholder_text="Password", show="*", width=300)

        self.username_entry.pack(pady=10)
        self.password_entry.pack(pady=10)

        ctk.CTkButton(self, text="Login", command=self.login).pack(pady=20)
        self.msg = ctk.CTkLabel(self, text="", font=("Arial", 14))
        self.msg.pack()

    def login(self):
        u = self.username_entry.get()
        p = self.password_entry.get()

        user = USERS.get(u)
        if user and user["password"] == p:
            if user["role"] == "admin":
                speak("Welcome admin. Voice assistant ready.", "owner")
                self.master.switch_frame(AdminPage)
            else:
                speak("Hello! How can I help?", "customer")
                self.master.switch_frame(UserPage)
        else:
            self.msg.configure(text="Invalid login", text_color="red")


class UserPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        load_products()

        ctk.CTkLabel(self, text="Customer Assistant", font=("Arial Rounded MT Bold", 26)).pack(pady=20)

        search_frame = ctk.CTkFrame(self)
        search_frame.pack()

        self.search_entry = ctk.CTkEntry(search_frame, placeholder_text="Search...")
        self.search_entry.pack(side="left", padx=5)

        ctk.CTkButton(search_frame, text="Search", command=self.search_products).pack(side="left", padx=5)
        ctk.CTkButton(search_frame, text="🎤 Speak", command=self.listen_voice).pack(side="left", padx=5)

        self.box = ctk.CTkTextbox(self, width=450, height=300)
        self.box.pack(pady=20)

        self.refresh_products()

        ctk.CTkButton(self, text="Logout", command=lambda: master.switch_frame(LoginPage)).pack(pady=20)

    def refresh_products(self):
        self.box.delete("1.0", "end")
        for p in products:
            self.box.insert("end", f"{p['name']} | ₹{p['price']} | Stock {p['stock']} | {p['category']}\n")

    def search_products(self):
        term = self.search_entry.get().lower()
        self.box.delete("1.0", "end")
        found = False

        for p in products:
            if term in p["name"].lower() or term in p["category"].lower():
                record_sale(p["name"], 1)
                found = True
                self.box.insert("end", f"{p['name']} | ₹{p['price']} | Stock {p['stock']} | {p['category']}\n")

        speak("Here are the results." if found else "Nothing found.", "customer")

    def listen_voice(self):
        threading.Thread(target=self._listen, daemon=True).start()

    def _listen(self):
        cmd = listen_command()
        process_command(cmd, "user", user_page=self)


class AdminPage(ctk.CTkFrame):
    def __init__(self, master):
        super().__init__(master)
        load_products()

        ctk.CTkLabel(self, text="Admin Dashboard", font=("Arial Rounded MT Bold", 26)).pack(pady=20)

        # Add Product Section
        box = ctk.CTkFrame(self)
        box.pack(pady=10)

        self.name = ctk.CTkEntry(box, placeholder_text="Name")
        self.category = ctk.CTkEntry(box, placeholder_text="Category")
        self.stock = ctk.CTkEntry(box, placeholder_text="Stock")
        self.price = ctk.CTkEntry(box, placeholder_text="Price")

        self.name.grid(row=0, column=0, padx=5)
        self.category.grid(row=0, column=1, padx=5)
        self.stock.grid(row=1, column=0, padx=5)
        self.price.grid(row=1, column=1, padx=5)

        ctk.CTkButton(box, text="Add", command=self.add_prod).grid(row=2, column=0, columnspan=2, pady=10)

        # Product List
        self.box = ctk.CTkTextbox(self, width=500, height=250)
        self.box.pack(pady=15)
        self.refresh_products()

        # Remove Section
        rem = ctk.CTkFrame(self)
        rem.pack()

        self.remove_entry = ctk.CTkEntry(rem, placeholder_text="Name to remove")
        self.remove_entry.pack(side="left", padx=5)

        ctk.CTkButton(rem, text="Remove", command=self.remove_prod).pack(side="left", padx=5)

        # Voice + Report
        ctk.CTkButton(self, text="🎤 Voice Command", command=self.listen_voice).pack(pady=10)
        ctk.CTkButton(self, text="Generate Report", command=self.show_report).pack(pady=10)

        ctk.CTkButton(self, text="Logout", command=lambda: master.switch_frame(LoginPage)).pack(pady=10)

    def refresh_products(self):
        self.box.delete("1.0", "end")
        for p in products:
            self.box.insert("end", f"{p['name']} | ₹{p['price']} | Stock {p['stock']} | {p['category']}\n")

    def add_prod(self):
        if add_product(self.name.get(), self.category.get(), self.stock.get(), self.price.get()):
            speak("Product added.", "owner")
        else:
            speak("Invalid product details.", "owner")
        self.refresh_products()

    def remove_prod(self):
        remove_product(self.remove_entry.get())
        speak("Product removed.", "owner")
        self.refresh_products()

    def show_report(self):
        report = generate_daily_report()
        if not report:
            speak("No sales data.", "owner")
            return

        speak(f"Top selling item: {report['top_selling']}", "owner")

        popup = ctk.CTkToplevel(self)
        popup.title("Daily Report")
        popup.geometry("400x400")

        box = ctk.CTkTextbox(popup, width=380, height=350)
        box.pack(pady=10)
        box.insert("end", json.dumps(report, indent=4))

    def listen_voice(self):
        threading.Thread(target=self._listen, daemon=True).start()

    def _listen(self):
        cmd = listen_command()
        process_command(cmd, "admin", admin_page=self)


# ---------------------------------------------------------------
#                     MAIN APP LAUNCHER
# ---------------------------------------------------------------
class InventoryApp(ctk.CTk):
    def __init__(self):
        super().__init__()
        self.title("Smart Inventory Voice Assistant — A2 Version")
        self.geometry("1000x700")
        self.current_frame = None
        self.switch_frame(LoginPage)

    def switch_frame(self, frame):
        if self.current_frame is not None:
            self.current_frame.destroy()
        self.current_frame = frame(self)
        self.current_frame.pack(fill="both", expand=True)


# ---------------------------------------------------------------
#                     START APPLICATION
# ---------------------------------------------------------------
if __name__ == "__main__":
    load_products()

    if DEMO_MODE:
        print("=====================================================")
        print("   DEMO MODE ENABLED — No microphone required.")
        print("   Type commands directly, e.g.:")
        print("      search rice")
        print("      add 3 sugar in grocery")
        print("      restock biscuits")
        print("      report today")
        print("=====================================================")

    app = InventoryApp()
    app.mainloop()