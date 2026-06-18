"""
mock_data.py — Comprehensive Mock Amazon Product & Review Database
Provides realistic product and review data for dashboard demonstration.
All reviews have pre-computed sentiment labels and scores.
"""

from datetime import datetime, timedelta
import random

# ─────────────────────────────────────────────
# PRODUCT CATALOG
# ─────────────────────────────────────────────

PRODUCTS = [
    {
        "id": "B08L5TNJHG",
        "name": "AuraSound Pro X Wireless Headphones",
        "category": "Electronics",
        "brand": "AuraSound",
        "avg_rating": 4.2,
        "total_reviews": 2847,
        "seller": "TechMart Electronics",
        "price": 89.99,
        "image_placeholder": "headphones",
        "positive_pct": 73,
    },
    {
        "id": "B09K2MNBVR",
        "name": "NovaBrew Smart Coffee Maker 12-Cup",
        "category": "Kitchen",
        "brand": "NovaBrew",
        "avg_rating": 3.8,
        "total_reviews": 1523,
        "seller": "HomeGoods Direct",
        "price": 59.99,
        "image_placeholder": "coffee",
        "positive_pct": 62,
    },
    {
        "id": "B07X4RFPQW",
        "name": "FitTrack Pro 2.0 Smartwatch",
        "category": "Wearables",
        "brand": "FitTrack",
        "avg_rating": 4.0,
        "total_reviews": 5312,
        "seller": "GadgetWorld",
        "price": 149.99,
        "image_placeholder": "watch",
        "positive_pct": 68,
    },
    {
        "id": "B09PMKRZQT",
        "name": "CloudComfort Memory Foam Pillow Set",
        "category": "Bedding",
        "brand": "CloudComfort",
        "avg_rating": 4.5,
        "total_reviews": 987,
        "seller": "SleepWell Co.",
        "price": 34.99,
        "image_placeholder": "pillow",
        "positive_pct": 81,
    },
    {
        "id": "B08XMNQVPL",
        "name": "TurboBlend Pro 2000 High-Speed Blender",
        "category": "Kitchen",
        "brand": "TurboBlend",
        "avg_rating": 3.5,
        "total_reviews": 2104,
        "seller": "KitchenPlus",
        "price": 79.99,
        "image_placeholder": "blender",
        "positive_pct": 58,
    },
    {
        "id": "B09LMKFVZX",
        "name": "SwiftCharge 100W GaN USB-C Charger",
        "category": "Electronics",
        "brand": "SwiftCharge",
        "avg_rating": 4.3,
        "total_reviews": 3678,
        "seller": "PowerTech Store",
        "price": 29.99,
        "image_placeholder": "charger",
        "positive_pct": 76,
    },
]

# ─────────────────────────────────────────────
# REVIEWS DATABASE
# ─────────────────────────────────────────────

REVIEWS = [
    # ── AuraSound Pro X Headphones ──────────────────────────
    {
        "id": "R001", "product_id": "B08L5TNJHG",
        "author": "TechEnthusiast_2023", "rating": 5,
        "title": "Best headphones I've ever owned!",
        "text": "The AuraSound Pro X completely blew me away. The noise cancellation is on par with headphones costing twice the price. Battery lasts over 30 hours, Bluetooth connects instantly, and the sound signature is rich and warm. Crystal-clear calls, super comfortable ear cushions. Absolutely worth every penny.",
        "sentiment": "positive", "confidence": 0.97, "sentiment_score": 0.91,
        "aspects": {"sound_quality": "positive", "battery": "positive", "comfort": "positive", "value": "positive"},
        "date": "2024-03-15", "helpful_votes": 134, "verified": True,
    },
    {
        "id": "R002", "product_id": "B08L5TNJHG",
        "author": "AudioPhileJane", "rating": 5,
        "title": "Incredible value for the price",
        "text": "As someone who works in audio production, I'm very picky about headphones. These surprised me. The mid-range clarity is exceptional, and the active noise cancellation handles open office noise beautifully. Foldable design is great for travel. Highly recommend to anyone who values audio quality.",
        "sentiment": "positive", "confidence": 0.95, "sentiment_score": 0.87,
        "aspects": {"sound_quality": "positive", "design": "positive", "value": "positive"},
        "date": "2024-02-28", "helpful_votes": 89, "verified": True,
    },
    {
        "id": "R003", "product_id": "B08L5TNJHG",
        "author": "DailyCommuter99", "rating": 4,
        "title": "Great headphones, minor Bluetooth hiccups",
        "text": "Sound quality is genuinely great and comfortable for long sessions. My only complaint is occasional Bluetooth dropouts when my phone is in my bag. Reconnects quickly, but it's annoying. The noise cancellation works well on the subway. Would still recommend but just be aware of this issue.",
        "sentiment": "positive", "confidence": 0.78, "sentiment_score": 0.52,
        "aspects": {"sound_quality": "positive", "bluetooth": "negative", "comfort": "positive"},
        "date": "2024-01-10", "helpful_votes": 67, "verified": True,
    },
    {
        "id": "R004", "product_id": "B08L5TNJHG",
        "author": "RemoteWorkerMike", "rating": 2,
        "title": "Mic quality ruined my work calls",
        "text": "I bought these primarily for video calls and was very disappointed. The microphone picks up a ton of background noise and my colleagues constantly complained they could hear everything around me. The ANC for listening is fine but as a headset for professional calls, it completely failed me. Returned after 2 weeks.",
        "sentiment": "negative", "confidence": 0.92, "sentiment_score": -0.71,
        "aspects": {"microphone": "negative", "anc": "positive", "call_quality": "negative"},
        "date": "2024-03-01", "helpful_votes": 203, "verified": True,
        "defect_cluster": "microphone_quality",
    },
    {
        "id": "R005", "product_id": "B08L5TNJHG",
        "author": "GiftBuyer_Sarah", "rating": 1,
        "title": "Ear cushions fell apart in 2 months",
        "text": "Seemed great at first but the ear cushion material started peeling and cracking after just 8 weeks of regular use. The fake leather is extremely cheap quality. Sound was okay but I can't wear headphones that are literally disintegrating. Customer support took 3 weeks to respond. Terrible experience.",
        "sentiment": "negative", "confidence": 0.96, "sentiment_score": -0.85,
        "aspects": {"build_quality": "negative", "durability": "negative", "customer_support": "negative"},
        "date": "2024-02-14", "helpful_votes": 312, "verified": True,
        "defect_cluster": "build_quality",
    },
    {
        "id": "R006", "product_id": "B08L5TNJHG",
        "author": "StudyBuddy_Priya", "rating": 5,
        "title": "Perfect for studying and focus work",
        "text": "These headphones transformed my study sessions. The ANC drowns out my noisy apartment completely. The 30-hour battery means I charge them maybe twice a week. Sound quality for music and podcasts is excellent. The controls are intuitive. Best $90 I've spent this year.",
        "sentiment": "positive", "confidence": 0.96, "sentiment_score": 0.89,
        "aspects": {"anc": "positive", "battery": "positive", "sound_quality": "positive", "value": "positive"},
        "date": "2024-03-20", "helpful_votes": 78, "verified": True,
    },
    {
        "id": "R007", "product_id": "B08L5TNJHG",
        "author": "FrustratedUser_Tom", "rating": 2,
        "title": "App constantly crashes, pairing is a nightmare",
        "text": "The companion app is absolutely broken. Crashes on launch every single time on Android 13. Without the app, you can't customize EQ or update firmware. Spent 3 hours trying to pair these with my laptop — it would connect for 2 minutes then disconnect. The hardware might be okay but the software is a disaster.",
        "sentiment": "negative", "confidence": 0.93, "sentiment_score": -0.78,
        "aspects": {"software_app": "negative", "connectivity": "negative", "bluetooth": "negative"},
        "date": "2024-01-25", "helpful_votes": 445, "verified": True,
        "defect_cluster": "software_connectivity",
    },

    # ── NovaBrew Smart Coffee Maker ──────────────────────────
    {
        "id": "R008", "product_id": "B09K2MNBVR",
        "author": "MorningPerson_Lisa", "rating": 5,
        "title": "Makes the perfect cup every single morning",
        "text": "I've tried 4 different coffee makers in 3 years and NovaBrew is the one I'm keeping. The brew is consistently hot and full-bodied. The programmable timer means my coffee is ready when I wake up. The smart features actually work — the app is stable and easy to use. Cleaning is simple with the self-clean cycle.",
        "sentiment": "positive", "confidence": 0.94, "sentiment_score": 0.83,
        "aspects": {"brew_quality": "positive", "smart_features": "positive", "ease_of_use": "positive"},
        "date": "2024-03-10", "helpful_votes": 91, "verified": True,
    },
    {
        "id": "R009", "product_id": "B09K2MNBVR",
        "author": "CoffeeSnob_Daniel", "rating": 3,
        "title": "Good machine, leaks after 4 months",
        "text": "The coffee tastes good and the smart scheduling features are genuinely useful. However, after about 4 months of daily use, the water reservoir started leaking from the bottom seal. I had to put a towel under it. The replacement part is hard to find and customer service just told me to buy a new unit. Disappointing for a $60 machine.",
        "sentiment": "negative", "confidence": 0.81, "sentiment_score": -0.48,
        "aspects": {"brew_quality": "positive", "durability": "negative", "customer_support": "negative"},
        "date": "2024-02-05", "helpful_votes": 167, "verified": True,
        "defect_cluster": "leaking_seal",
    },
    {
        "id": "R010", "product_id": "B09K2MNBVR",
        "author": "OfficeCoffeeLover", "rating": 1,
        "title": "Stopped working after 6 weeks — complete waste",
        "text": "This coffee maker died after exactly 6 weeks. One morning it just wouldn't turn on. No warning, no error light, just completely dead. I followed all the maintenance instructions. At $60 I expected it to last at least a year. Amazon's return window had closed so I was stuck. Absolute garbage quality control.",
        "sentiment": "negative", "confidence": 0.97, "sentiment_score": -0.92,
        "aspects": {"durability": "negative", "reliability": "negative", "value": "negative"},
        "date": "2024-01-18", "helpful_votes": 521, "verified": True,
        "defect_cluster": "premature_failure",
    },
    {
        "id": "R011", "product_id": "B09K2MNBVR",
        "author": "SimpleMomOf3", "rating": 4,
        "title": "Works well, just wish it was quieter",
        "text": "Really pleased with the coffee quality and the programmable features are a game changer for busy mornings. My one complaint is that it's LOUD when brewing — sounds like a jet engine in a quiet kitchen. Wakes up the whole house. If you can live with the noise, the coffee is fantastic and it's easy to clean.",
        "sentiment": "positive", "confidence": 0.72, "sentiment_score": 0.41,
        "aspects": {"brew_quality": "positive", "noise_level": "negative", "ease_of_use": "positive"},
        "date": "2024-03-08", "helpful_votes": 89, "verified": True,
    },
    {
        "id": "R012", "product_id": "B09K2MNBVR",
        "author": "CaffeineAddict_Ryan", "rating": 2,
        "title": "Carafe cracks way too easily",
        "text": "The coffee itself is decent but the glass carafe is dangerously thin. It cracked when I poured hot coffee into it that had been sitting for 5 minutes — thermal shock. Almost cut my hand. A replacement carafe costs $25, which is almost half the machine's price. The design is clearly a cost-cutting measure gone wrong.",
        "sentiment": "negative", "confidence": 0.89, "sentiment_score": -0.67,
        "aspects": {"build_quality": "negative", "safety": "negative", "value": "negative"},
        "date": "2024-02-22", "helpful_votes": 289, "verified": True,
        "defect_cluster": "carafe_quality",
    },

    # ── FitTrack Pro 2.0 Smartwatch ──────────────────────────
    {
        "id": "R013", "product_id": "B07X4RFPQW",
        "author": "MarathonRunner_Emma", "rating": 5,
        "title": "Best fitness tracker under $200",
        "text": "I've been using the FitTrack Pro for 6 months and it has genuinely improved my training. The GPS accuracy is excellent — matched my Garmin within 15 meters. Heart rate monitoring is consistent throughout workouts. The sleep tracking is detailed and accurate. Battery lasts 7 days easily. The app is well-designed and gives useful insights.",
        "sentiment": "positive", "confidence": 0.96, "sentiment_score": 0.90,
        "aspects": {"gps": "positive", "heart_rate": "positive", "battery": "positive", "app": "positive"},
        "date": "2024-03-22", "helpful_votes": 203, "verified": True,
    },
    {
        "id": "R014", "product_id": "B07X4RFPQW",
        "author": "CasualFitFan", "rating": 4,
        "title": "Great watch, screen scratches too easily",
        "text": "The fitness tracking features are excellent — step counting, heart rate, sleep monitoring all work reliably. Battery life is impressive. My issue is the screen scratches at the slightest contact. After 2 weeks in my pocket, it looked like I'd had it for years. Get a screen protector immediately. Otherwise a solid product.",
        "sentiment": "positive", "confidence": 0.76, "sentiment_score": 0.47,
        "aspects": {"fitness_tracking": "positive", "battery": "positive", "durability": "negative"},
        "date": "2024-02-17", "helpful_votes": 145, "verified": True,
    },
    {
        "id": "R015", "product_id": "B07X4RFPQW",
        "author": "AngryCustomer_Dev", "rating": 1,
        "title": "GPS completely inaccurate — useless for running",
        "text": "The GPS is absolutely terrible. It showed me running 6 miles when I ran 4.2 miles on a measured course. The heart rate monitor reads wildly different from my chest strap — sometimes 40bpm off. The sleep tracking has logged me as sleeping when I was clearly awake watching TV. Every single feature is inaccurate. Complete waste of money for fitness tracking.",
        "sentiment": "negative", "confidence": 0.97, "sentiment_score": -0.89,
        "aspects": {"gps": "negative", "heart_rate": "negative", "accuracy": "negative"},
        "date": "2024-01-30", "helpful_votes": 678, "verified": True,
        "defect_cluster": "sensor_inaccuracy",
    },
    {
        "id": "R016", "product_id": "B07X4RFPQW",
        "author": "SwimmerPete", "rating": 2,
        "title": "NOT actually waterproof despite the listing",
        "text": "The product listing says 50M water resistant. I wore it swimming laps — not diving, just recreational swimming — and it died after 20 minutes. The screen went blank and it never turned on again. Amazon's product description is misleading at best and fraudulent at worst. Be very careful if you plan to use this for water sports.",
        "sentiment": "negative", "confidence": 0.95, "sentiment_score": -0.83,
        "aspects": {"waterproofing": "negative", "durability": "negative", "description_accuracy": "negative"},
        "date": "2024-03-05", "helpful_votes": 891, "verified": True,
        "defect_cluster": "waterproof_failure",
    },
    {
        "id": "R017", "product_id": "B07X4RFPQW",
        "author": "FitnessMom_Anita", "rating": 5,
        "title": "Changed how I approach sleep and health",
        "text": "This watch has been transformative for my health awareness. The sleep stages breakdown (REM, deep, light) helped me realize I was getting terrible sleep quality. I adjusted my bedtime routine based on the data and genuinely feel better. The stress monitoring and breathing exercises are great bonus features. 100% recommend.",
        "sentiment": "positive", "confidence": 0.95, "sentiment_score": 0.88,
        "aspects": {"sleep_tracking": "positive", "health_features": "positive", "app": "positive"},
        "date": "2024-03-18", "helpful_votes": 156, "verified": True,
    },

    # ── CloudComfort Memory Foam Pillow ──────────────────────
    {
        "id": "R018", "product_id": "B09PMKRZQT",
        "author": "BackPainSufferer_Kim", "rating": 5,
        "title": "Finally sleeping without neck pain!",
        "text": "After years of waking up with neck and shoulder pain, these pillows have been life-changing. The memory foam contours perfectly to my sleeping position (side sleeper). The cooling gel layer actually works — I no longer flip the pillow to find the cool side. My chiropractor even noticed the improvement in my posture. Worth every penny.",
        "sentiment": "positive", "confidence": 0.97, "sentiment_score": 0.93,
        "aspects": {"comfort": "positive", "cooling": "positive", "health_benefit": "positive"},
        "date": "2024-03-12", "helpful_votes": 234, "verified": True,
    },
    {
        "id": "R019", "product_id": "B09PMKRZQT",
        "author": "HotSleeper_Marcus", "rating": 2,
        "title": "Retains heat terribly — woke up sweating",
        "text": "The pillow is comfortable initially but it heats up intensely overnight. Despite claiming a cooling gel top layer, I woke up sweating with a hot head every morning. The gel layer cools it for maybe the first 20 minutes, then it becomes a heat trap. If you sleep hot, avoid this product. The 'cooling' claim is very misleading.",
        "sentiment": "negative", "confidence": 0.88, "sentiment_score": -0.62,
        "aspects": {"cooling": "negative", "comfort": "mixed", "description_accuracy": "negative"},
        "date": "2024-02-08", "helpful_votes": 178, "verified": True,
        "defect_cluster": "heat_retention",
    },
    {
        "id": "R020", "product_id": "B09PMKRZQT",
        "author": "SleepEnthusiast_Grace", "rating": 5,
        "title": "Luxury feel at an affordable price",
        "text": "I was skeptical of the price but these pillows are genuinely premium quality. The memory foam density is perfect — not too firm, not too soft. The bamboo cover is silky soft and machine washable. My partner and I both switched our whole bed to CloudComfort. Sleep quality has improved noticeably. Highly recommend for stomach and back sleepers.",
        "sentiment": "positive", "confidence": 0.94, "sentiment_score": 0.86,
        "aspects": {"comfort": "positive", "value": "positive", "quality": "positive"},
        "date": "2024-03-25", "helpful_votes": 112, "verified": True,
    },
    {
        "id": "R021", "product_id": "B09PMKRZQT",
        "author": "Dissatisfied_Dad", "rating": 1,
        "title": "Strong chemical smell that never went away",
        "text": "These pillows arrived with an overwhelming chemical/off-gassing smell. I aired them out for 2 weeks as many reviews suggested. The smell never fully disappeared. After a month it was still noticeable. I started getting headaches sleeping on them. Had to throw them away. Possible VOC issue — be careful, especially for children's rooms.",
        "sentiment": "negative", "confidence": 0.94, "sentiment_score": -0.82,
        "aspects": {"smell": "negative", "safety": "negative", "quality": "negative"},
        "date": "2024-01-22", "helpful_votes": 445, "verified": True,
        "defect_cluster": "chemical_odor",
    },

    # ── TurboBlend Pro 2000 ──────────────────────────────────
    {
        "id": "R022", "product_id": "B08XMNQVPL",
        "author": "HealthyEater_Nisha", "rating": 5,
        "title": "Absolutely destroys smoothies and frozen fruit",
        "text": "This blender is a beast. Completely obliterates ice, frozen fruit, nuts — anything I throw at it. My morning smoothies went from chunky to silky smooth. The self-cleaning function is amazing — just add warm water and soap, blend for 30 seconds, done. Worth the slightly higher price over budget blenders.",
        "sentiment": "positive", "confidence": 0.95, "sentiment_score": 0.88,
        "aspects": {"power": "positive", "ease_of_cleaning": "positive", "blend_quality": "positive"},
        "date": "2024-03-14", "helpful_votes": 156, "verified": True,
    },
    {
        "id": "R023", "product_id": "B08XMNQVPL",
        "author": "LoudKitchen_Rob", "rating": 3,
        "title": "Powerful but embarrassingly loud",
        "text": "The blending power is fantastic — no complaints there. But the noise level is absolutely insane. I live in an apartment and I literally cannot use it before 9am without risking noise complaints. The sound is somewhere between a lawnmower and a jet engine. Powerful? Yes. Neighbor-friendly? Absolutely not.",
        "sentiment": "negative", "confidence": 0.76, "sentiment_score": -0.43,
        "aspects": {"power": "positive", "noise_level": "negative"},
        "date": "2024-02-20", "helpful_votes": 234, "verified": True,
        "defect_cluster": "excessive_noise",
    },
    {
        "id": "R024", "product_id": "B08XMNQVPL",
        "author": "BrokenBlender_Jen", "rating": 1,
        "title": "Motor burned out after 3 months — smell of burning plastic",
        "text": "The blender worked great for 3 months then I noticed a burning smell during a normal smoothie. The motor burned out completely. When I opened the base (after warranty expired — conveniently) the internal wiring showed signs of heat damage. This is a fire hazard. TurboBlend's support told me to 'use it for lighter tasks' — as if a 2000W motor can't handle a smoothie.",
        "sentiment": "negative", "confidence": 0.97, "sentiment_score": -0.91,
        "aspects": {"durability": "negative", "safety": "negative", "customer_support": "negative"},
        "date": "2024-01-28", "helpful_votes": 667, "verified": True,
        "defect_cluster": "motor_failure",
    },
    {
        "id": "R025", "product_id": "B08XMNQVPL",
        "author": "SmoothieKing_Alex", "rating": 4,
        "title": "Great blender, lid leaks occasionally",
        "text": "For 90% of tasks this blender is exceptional. The problem is the lid seal. When blending large volumes, the lid sometimes pops and sprays the ceiling. I've learned to hold it down but that defeats the purpose. The blending quality itself is top notch. If they fixed the lid design this would be a 5-star product.",
        "sentiment": "positive", "confidence": 0.71, "sentiment_score": 0.36,
        "aspects": {"blend_quality": "positive", "lid_design": "negative", "ease_of_use": "mixed"},
        "date": "2024-03-02", "helpful_votes": 189, "verified": True,
        "defect_cluster": "lid_leak",
    },

    # ── SwiftCharge 100W GaN Charger ─────────────────────────
    {
        "id": "R026", "product_id": "B09LMKFVZX",
        "author": "PowerUser_Kevin", "rating": 5,
        "title": "Charges my laptop in 45 minutes — incredible",
        "text": "This GaN charger is a miracle of engineering. 100W in a package the size of a deck of cards. Charges my MacBook Pro from 10% to 100% in under 45 minutes. The 3-port design lets me charge laptop, phone, and earbuds simultaneously without any speed throttling. Gets warm but never hot. Essential travel companion.",
        "sentiment": "positive", "confidence": 0.97, "sentiment_score": 0.92,
        "aspects": {"charging_speed": "positive", "size": "positive", "multi_device": "positive"},
        "date": "2024-03-19", "helpful_votes": 312, "verified": True,
    },
    {
        "id": "R027", "product_id": "B09LMKFVZX",
        "author": "TravelerGlobal_Mei", "rating": 5,
        "title": "Best travel charger ever — works worldwide",
        "text": "Travelling for work means I need a reliable charger. This one works in every country I've visited — 100-240V auto-switching. The GaN technology means it barely heats up even during extended use. I've charged a laptop, tablet, and phone simultaneously from a single outlet. Excellent build quality, feels premium.",
        "sentiment": "positive", "confidence": 0.96, "sentiment_score": 0.90,
        "aspects": {"international_use": "positive", "multi_device": "positive", "build_quality": "positive"},
        "date": "2024-02-25", "helpful_votes": 198, "verified": True,
    },
    {
        "id": "R028", "product_id": "B09LMKFVZX",
        "author": "FrustratedBuyer_Zach", "rating": 1,
        "title": "Fried my $1200 laptop — avoid at all costs",
        "text": "This charger delivered a power surge that damaged my laptop's charging circuit. The laptop now only charges to 80% and the genius bar confirmed hardware damage consistent with power irregularity. SwiftCharge denied any fault. I've seen other reviews mentioning similar issues. Do NOT trust this charger with expensive devices. The $30 you save is not worth a $1200 risk.",
        "sentiment": "negative", "confidence": 0.98, "sentiment_score": -0.95,
        "aspects": {"safety": "negative", "reliability": "negative", "customer_support": "negative"},
        "date": "2024-01-12", "helpful_votes": 1203, "verified": True,
        "defect_cluster": "power_surge_damage",
    },
    {
        "id": "R029", "product_id": "B09LMKFVZX",
        "author": "BudgetConsciousBob", "rating": 4,
        "title": "Great value, cable not included is annoying",
        "text": "The charger itself is excellent — fast, compact, runs cool. My complaint is that there's no USB-C cable included despite needing one to actually use the thing. At $30, including a cable feels like the bare minimum. Had to buy one separately. Once I had the cable, it's been flawless. 4 stars because of the value proposition minus the cable oversight.",
        "sentiment": "positive", "confidence": 0.74, "sentiment_score": 0.45,
        "aspects": {"charging_speed": "positive", "value": "mixed", "packaging": "negative"},
        "date": "2024-03-06", "helpful_votes": 145, "verified": True,
    },
    {
        "id": "R030", "product_id": "B09LMKFVZX",
        "author": "iPhone_Queen_Stella", "rating": 5,
        "title": "Finally replaced my 5 separate Apple chargers",
        "text": "I used to have 5 different Apple chargers around my house. Now I have 3 of these SwiftCharge units and they charge everything I own — iPhone, MacBook, AirPods, iPad — all at full speed. The compact size means they don't block adjacent outlets. Runs much cooler than my old Apple 96W brick. Excellent product.",
        "sentiment": "positive", "confidence": 0.95, "sentiment_score": 0.87,
        "aspects": {"compatibility": "positive", "charging_speed": "positive", "size": "positive"},
        "date": "2024-03-23", "helpful_votes": 267, "verified": True,
    },
]


# ─────────────────────────────────────────────
# PROBLEM CLUSTER DEFINITIONS
# ─────────────────────────────────────────────

DEFECT_CLUSTERS = [
    {
        "id": "DC001",
        "label": "Build Quality & Durability",
        "description": "Products breaking, cracking, peeling, or deteriorating prematurely",
        "icon": "🔨",
        "count": 847,
        "percentage": 24.3,
        "severity": "high",
        "products_affected": ["B08L5TNJHG", "B09K2MNBVR", "B08XMNQVPL"],
        "sample_keywords": ["broke", "cracked", "peeling", "cheap", "flimsy", "fell apart"],
        "trend": "increasing",
        "trend_pct": 12.4,
    },
    {
        "id": "DC002",
        "label": "Premature Failure",
        "description": "Devices stopping working within weeks to months of purchase",
        "icon": "⚡",
        "count": 623,
        "percentage": 17.9,
        "severity": "critical",
        "products_affected": ["B09K2MNBVR", "B08XMNQVPL", "B07X4RFPQW"],
        "sample_keywords": ["stopped working", "died", "dead", "won't turn on", "failed"],
        "trend": "increasing",
        "trend_pct": 8.7,
    },
    {
        "id": "DC003",
        "label": "Software & Connectivity",
        "description": "App crashes, Bluetooth disconnects, WiFi pairing issues",
        "icon": "📡",
        "count": 512,
        "percentage": 14.7,
        "severity": "medium",
        "products_affected": ["B08L5TNJHG", "B07X4RFPQW"],
        "sample_keywords": ["app crash", "disconnects", "won't connect", "bluetooth", "software bug"],
        "trend": "stable",
        "trend_pct": 1.2,
    },
    {
        "id": "DC004",
        "label": "Inaccurate Descriptions",
        "description": "Product doesn't match listing (waterproofing, specs, features)",
        "icon": "📋",
        "count": 489,
        "percentage": 14.0,
        "severity": "high",
        "products_affected": ["B07X4RFPQW", "B09PMKRZQT"],
        "sample_keywords": ["misleading", "not as described", "false advertising", "lying", "misrepresented"],
        "trend": "stable",
        "trend_pct": 0.3,
    },
    {
        "id": "DC005",
        "label": "Safety Concerns",
        "description": "Reports of overheating, burning smell, power surges, chemical odors",
        "icon": "⚠️",
        "count": 334,
        "percentage": 9.6,
        "severity": "critical",
        "products_affected": ["B09LMKFVZX", "B08XMNQVPL", "B09PMKRZQT"],
        "sample_keywords": ["burning smell", "overheating", "fire hazard", "chemical", "surge", "dangerous"],
        "trend": "increasing",
        "trend_pct": 21.3,
    },
    {
        "id": "DC006",
        "label": "Poor Customer Support",
        "description": "Slow response times, unhelpful support, warranty claim denials",
        "icon": "🎧",
        "count": 268,
        "percentage": 7.7,
        "severity": "medium",
        "products_affected": ["B08L5TNJHG", "B09K2MNBVR", "B09LMKFVZX"],
        "sample_keywords": ["no response", "refused refund", "ignored", "terrible support", "3 weeks"],
        "trend": "decreasing",
        "trend_pct": -5.1,
    },
    {
        "id": "DC007",
        "label": "Noise & Performance Issues",
        "description": "Excessive noise, underperformance vs advertised specs",
        "icon": "🔊",
        "count": 211,
        "percentage": 6.1,
        "severity": "low",
        "products_affected": ["B08XMNQVPL", "B09K2MNBVR"],
        "sample_keywords": ["too loud", "noisy", "underperforms", "slower than advertised"],
        "trend": "stable",
        "trend_pct": -0.8,
    },
    {
        "id": "DC008",
        "label": "Sensor Accuracy Problems",
        "description": "Inaccurate readings from GPS, heart rate, or other sensors",
        "icon": "📊",
        "count": 189,
        "percentage": 5.4,
        "severity": "high",
        "products_affected": ["B07X4RFPQW"],
        "sample_keywords": ["inaccurate", "wrong reading", "off by", "inconsistent", "unreliable"],
        "trend": "decreasing",
        "trend_pct": -3.2,
    },
]


# ─────────────────────────────────────────────
# SELLER RISK DATA
# ─────────────────────────────────────────────

SELLER_RISK = [
    {
        "seller": "TechMart Electronics",
        "products": 12,
        "avg_rating": 3.9,
        "negative_pct": 31,
        "defect_reports": 423,
        "risk_score": 62,
        "risk_level": "medium",
        "top_issue": "Software & Connectivity",
    },
    {
        "seller": "HomeGoods Direct",
        "products": 8,
        "avg_rating": 3.5,
        "negative_pct": 44,
        "defect_reports": 721,
        "risk_score": 78,
        "risk_level": "high",
        "top_issue": "Premature Failure",
    },
    {
        "seller": "GadgetWorld",
        "products": 23,
        "avg_rating": 3.8,
        "negative_pct": 38,
        "defect_reports": 1203,
        "risk_score": 71,
        "risk_level": "high",
        "top_issue": "Inaccurate Descriptions",
    },
    {
        "seller": "SleepWell Co.",
        "products": 5,
        "avg_rating": 4.3,
        "negative_pct": 22,
        "defect_reports": 167,
        "risk_score": 34,
        "risk_level": "low",
        "top_issue": "Heat Retention",
    },
    {
        "seller": "KitchenPlus",
        "products": 14,
        "avg_rating": 3.3,
        "negative_pct": 52,
        "defect_reports": 892,
        "risk_score": 85,
        "risk_level": "critical",
        "top_issue": "Safety Concerns",
    },
    {
        "seller": "PowerTech Store",
        "products": 9,
        "avg_rating": 4.1,
        "negative_pct": 29,
        "defect_reports": 378,
        "risk_score": 58,
        "risk_level": "medium",
        "top_issue": "Safety Concerns",
    },
]


# ─────────────────────────────────────────────
# SENTIMENT TREND DATA (last 12 months)
# ─────────────────────────────────────────────

def get_sentiment_trend():
    """Generate monthly sentiment trend data for the past 12 months."""
    months = []
    base_date = datetime(2024, 3, 1)
    for i in range(11, -1, -1):
        month_date = base_date - timedelta(days=30 * i)
        months.append({
            "month": month_date.strftime("%b %Y"),
            "positive": random.randint(58, 78),
            "negative": random.randint(18, 38),
            "neutral": random.randint(4, 8),
            "total_reviews": random.randint(800, 1500),
        })
    return months


# Helper: get product by ID
def get_product(product_id: str):
    return next((p for p in PRODUCTS if p["id"] == product_id), None)


# Helper: get reviews for a product
def get_reviews_for_product(product_id: str):
    return [r for r in REVIEWS if r["product_id"] == product_id]


# Helper: get negative reviews
def get_negative_reviews():
    return [r for r in REVIEWS if r["sentiment"] == "negative"]


# Helper: get positive reviews
def get_positive_reviews():
    return [r for r in REVIEWS if r["sentiment"] == "positive"]


# Overall stats
OVERALL_STATS = {
    "total_reviews": 16451,
    "total_products": 6,
    "total_sellers": 6,
    "positive_pct": 69.2,
    "negative_pct": 24.8,
    "neutral_pct": 6.0,
    "avg_rating": 4.05,
    "critical_defect_reports": 334,
    "at_risk_sellers": 2,
}
