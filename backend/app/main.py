import os
import time

# === Dhaka Timezone Fix (সবার আগে সেট করতে হবে) ===
# Render সার্ভার UTC-তে চলে, তাই প্রসেসের টাইমজোন Asia/Dhaka সেট করা হচ্ছে
os.environ["TZ"] = "Asia/Dhaka"
try:
    time.tzset()
except AttributeError:
    # Windows-এ tzset() থাকে না, লোকাল টেস্টের জন্য безопасно
    pass

import threading
import schedule
import sys
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

# reminder.py ফাইলটি app ফোল্ডারের বাইরে (backend ফোল্ডারে) আছে
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from reminder import check_and_send_reminders
from app.routers import ai, reports

app = FastAPI(title="CareerVerse AI Backend")

# CORS: Allow all origins for production
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(ai.router, prefix="/api/ai", tags=["AI"])
app.include_router(reports.router, prefix="/api/reports", tags=["Reports"])


@app.api_route("/", methods=["GET", "HEAD"])
def root():
    return {"message": "CareerVerse AI Backend is running 🚀"}


# === Background Scheduler Setup ===
scheduler_started = False


def run_scheduler():
    # এখন প্রসেস টাইমজোন Asia/Dhaka, তাই 18:00 মানে বাংলাদেশ সময় রাত ৬টা
    schedule.every().day.at("18:00").do(check_and_send_reminders)

    now_str = time.strftime("%Y-%m-%d %H:%M:%S %Z")
    print(f"🚀 Background Reminder Scheduler Started! Current time: {now_str}")
    print("⏰ It will run daily at 18:00 (Asia/Dhaka).")

    while True:
        schedule.run_pending()
        time.sleep(60)


@app.on_event("startup")
def start_scheduler():
    global scheduler_started
    if scheduler_started:
        return
    scheduler_started = True

    thread = threading.Thread(target=run_scheduler, daemon=True)
    thread.start()