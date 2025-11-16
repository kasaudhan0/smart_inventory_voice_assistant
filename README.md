# ⚛️ Product Inventory Voice Assistant
*An offline, physics-inspired assistant built for small shops*

This project began with a simple problem at my family’s shop: **managing inventory manually was slow**, and most digital tools were either too expensive or too complex.

So I built a small voice assistant that could help both the shopkeeper and the customer — **fully offline, simple, and able to run on any basic borrowed laptop.**

I made this as part of my learning journey because it reflects what excites me most: **using ideas from physics and AI to solve everyday problems in simple, human ways.**

---

## 🌱 What This Project Is

A lightweight Python-based system that allows:

- Store owners to manage inventory using **voice or text commands**  
- Customers to search for items naturally  
- Daily sales to be analyzed using **physics-inspired metrics**  
- Reviewers to test everything **without a microphone** (Demo Mode)

It combines voice automation, a CustomTkinter GUI, local JSON storage, and physics concepts mapped onto real data. Everything works completely **offline** — so local shops can actually use it.

---

## 🌌 Physics Ideas in a Small Store System

I naturally think in physics metaphors, so I mapped a few intuitive ideas onto store analytics:

| Physics Idea | Meaning in System | Why It Helps |
|---|---:|---|
| **Momentum** | Quantity sold over time | Shows how fast a product “moves” |
| **Energy** | 0.5 × momentum × rate² | Highlights high-intensity demand |
| **Heatmap** | momentum / max(momentum) | Identifies fastest-selling items |
| **Dynamics** | Continuous updates | UI + voice system respond instantly |

These aren't scientific simulations — just simple ways to make store data feel intuitive and alive.

---

## 🎤 Features

- 🗣️ **Voice Assistant** — Add, remove, restock, search items with voice or text  
- 🔐 **Admin & User Modes** — Different UI + voice tone for owner vs customer  
- 💾 **Offline-first** — No internet required  
- 📊 **Physics-inspired analytics** — Momentum, Energy, Heatmap, Top Sellers  
- 📅 **Daily Report** — JSON summary + on-screen view  
- 🧪 **Demo Mode** — Test using typed commands (no mic needed)  
- 🧼 **Safe Defaults** — Loads sample inventory if none exists

---

## 🧩 How It Works

1. Login as **Admin** or **Customer**  
2. Search or update inventory  
3. Each action updates product “momentum”  
4. Daily report highlights fast-moving items using physics logic

**Example commands:**
search rice
add 5 sugar in grocery
remove biscuits
restock rice
report today
logout

yaml
Copy code

---

## 🛠 Tech Stack

- Python  
- CustomTkinter  
- Pyttsx3 (offline TTS)  
- SpeechRecognition + PyAudio  
- JSON data storage

---

## 🚀 Getting Started

1. Install dependencies:

pip install -r requirements.txt
Enable Demo Mode :

python
Copy code
DEMO_MODE = True
Run the app:

python main.py
Try sample commands (no microphone required).
---
# 🌱 Reflection
This project is small, but it means a lot to me. I built it on a basic laptop, learning GUI, voice automation, and simple analytics one step at a time. It taught me that progress doesn’t require perfect tools — curiosity and persistence matter more.

I want to keep building simple, human-centered tools that bring AI closer to everyday life.

# 📜 License
MIT License — free to learn from, use, and modify.

# 📎 Note for Reviewers (Stanford)
This project is part of my interview-replacement update. It reflects how I think and build — combining curiosity, physics intuition, and practical design to solve real-world problems. The system runs fully offline and includes a Demo Mode for easy testing