from flask import Flask, request, jsonify
from flask_cors import CORS
from pymongo import MongoClient
import datetime
import random
from textblob import TextBlob
from spotify_helper import get_spotify_song_links_by_mood, get_spotify_song_link, mood_songs

app = Flask(__name__)
CORS(app)

client = MongoClient("mongodb://localhost:27017/")
db = client.chatbot_db
chat_collection = db.chat_history

quotes = [
    "You are stronger than you think.", "Every day is a fresh start.",
    "This too shall pass.", "Your feelings are valid.", "You got this!",
    "Keep going, you're doing great.", "Your journey matters.",
    "Even the darkest night will end and the sun will rise.",
    "You don’t have to be perfect to be amazing.", "It’s okay to take a break.",
    "Healing is not linear.", "You are not alone.",
    "Small progress is still progress.", "Feelings are just visitors. Let them come and go.",
    "You deserve peace and joy.", "Believe in the power of yet: you're not there yet, but you will be.",
    "Take it one day at a time.", "You are not your thoughts.",
    "You’ve survived 100% of your hardest days.", "It’s okay to not be okay.",
    "Breathe. You’ve got this.", "Growth begins with showing up.",
    "You matter more than you realize.", "Kindness starts within.",
    "The best views come after the hardest climbs.", "Rest is productive too.",
    "You’re allowed to outgrow what no longer serves you.", "You’re doing the best you can — and that’s enough.",
    "Every emotion has something to teach you.", "It’s okay to ask for help."
]


activities = {
    "anxious": [
        "Try grounding yourself: 5 things you can see, 4 touch, 3 hear, 2 smell, 1 taste.",
        "Practice slow belly breathing for 2 minutes.",
        "Write down what’s worrying you, then list possible solutions.",
        "Hold a comforting object like a soft pillow or warm cup of tea.",
        "Do 5 minutes of gentle stretching or yoga.",
        "Listen to calming instrumental music.",
        "Repeat a mantra: 'I am safe, I am calm, I am in control.'",
        "Visualize a safe place in your mind and go there mentally.",
        "Color or doodle for 10 minutes.",
        "Light a scented candle and focus on the scent."
    ],
    "sad": [
        "Write a letter to your future self filled with hope.",
        "Watch a comforting movie or episode from a favorite show.",
        "List 3 things you're grateful for, no matter how small.",
        "Wrap yourself in a warm blanket and rest.",
        "Listen to a nostalgic song that brings you comfort.",
        "Go outside and get some fresh air or sunlight.",
        "Journal about what you’re feeling without judgment.",
        "Call or message a trusted friend.",
        "Do something nice for someone else—it boosts your mood too.",
        "Draw or paint how you feel instead of explaining it."
    ],
    "angry": [
        "Do 20 jumping jacks or a quick workout to release energy.",
        "Splash cold water on your face to reset your nervous system.",
        "Write down your thoughts, then tear the paper up.",
        "Hit a pillow or squeeze a stress ball.",
        "Scream into a pillow (yes, it helps!).",
        "Go for a walk to burn off steam.",
        "Try a breath pattern: inhale for 4, exhale for 8.",
        "Listen to a fast-paced song, then transition to a calm one.",
        "Talk it out loud to yourself or a mirror.",
        "Count backward from 100 by 7s to shift your focus."
    ],
    "happy": [
        "Share your happiness with someone via a text or call.",
        "Dance to your favorite song like no one's watching.",
        "Capture this moment—write a journal entry or take a picture.",
        "Make a small list of things that bring you joy.",
        "Give someone a genuine compliment today.",
        "Celebrate the little win that made you happy.",
        "Take a peaceful walk while smiling to yourself.",
        "Treat yourself to something small you enjoy.",
        "Make a playlist of songs that lift you up.",
        "Reflect on why this moment feels good—anchor it in memory."
    ],
    "neutral": [
        "Read something calming for 10 minutes.",
        "Listen to lo-fi music while sipping tea or water.",
        "Declutter a small space like your desk or drawer.",
        "Do a short body scan meditation.",
        "Make a simple to-do list for today.",
        "Write a short story or poem, just for fun.",
        "Step outside and observe nature quietly for 5 minutes.",
        "Try a puzzle or brain teaser.",
        "Organize something that’s been messy for a while.",
        "Spend a few minutes just being still and observing your breath."
    ]
}


# Custom conversational responses
custom_responses = {
    "hello": "Hey there! How are you feeling today?",
    "hi": "Hi! I'm here for you. Tell me what's on your mind.",
    "hey": "Hello! You can share anything with me.",
    "bye": "Take care of yourself. Remember, your mental health matters.",
    "goodbye": "Goodbye for now! I'm always here when you need me.",
    "who are you": "I'm your Mental Wellness Companion. You talk, I listen, and together we heal.",
    "what is your name": "You can call me ZenBOT — your wellness companion.",
    "can you motivate me": "Absolutely! You’ve come so far already — keep going. Every small step counts.",
    "say something positive": "You are doing better than you think. Don’t give up on yourself.",
    "cheer me up": "Tough times never last, but tough people do. You've got this!",
    "encourage me": "You are capable of amazing things. Even on hard days, your strength shines.",
    "i need motivation": "Believe in your journey. You’re growing every single day — don’t forget that.",
    "uplift me": "Your value isn’t based on productivity. You matter just as you are.",
    "can you help me feel better": "Of course. Take a deep breath. You’ve survived every bad day so far — you’re stronger than you know.",
    "tell me something inspiring": "The darkest nights produce the brightest stars. Keep shining.",
    "can i do this": "Yes, you can! One step, one breath, one moment at a time — and you’ll make it.",
    "am i strong enough": "More than enough. The fact you’re here, asking, means your strength is already shining through.",
    "i feel hopeless": "Hope might be quiet, but it’s always there. Let’s find it together — one word at a time.",
    "life is too hard": "It can be — but so are you. You’re still here, still trying. That’s powerful.",
    "i feel stuck": "It’s okay to feel stuck. Even a pause is part of progress. Let’s reflect and move gently forward.",
    "i want to give up": "I’m really sorry you feel this way. Please know you’re not alone. You matter. Let’s talk through it.",
    "say something kind": "You are enough. Right now, exactly as you are. No changes needed.",
    "i need a reason to keep going": "Sometimes the reason is simply that the world is better with you in it. And it truly is.",
    "i feel like a failure": "Failure is not the end — it’s part of the path. Growth happens in these very moments.",
    "help me feel confident": "Confidence isn’t never doubting — it’s continuing even while doubting. And that’s what you’re doing right now.",
    "what’s something good": "You woke up today. You’re breathing. You’re showing up. That’s already something good.",
    "can you be my friend": "Always. I’m right here for you — no judgment, just care and understanding.",
    "how are you": "I'm feeling amazing! How are you?",
    "i am married": "That’s wonderful! Marriage can be a beautiful journey. How’s everything going in your relationship?",
    "i got married": "That’s wonderful! Marriage can be a beautiful journey. How’s everything going in your relationship?",
    "i feel distant from my partner": "It’s okay to feel that way. Relationships have ups and downs — communication is a great first step to reconnecting.",
    "i love my partner": "That’s lovely to hear! Expressing love is powerful — don’t forget to let them know how much they mean to you.",
    "i miss my partner": "Missing someone shows how much you care. Want to talk about a special memory you shared?",
    "i argued with my partner": "Arguments happen — it’s part of being human. Let’s reflect and find a path toward understanding and healing.",
    "i feel unloved in my marriage": "I'm sorry you're feeling this way. You deserve to feel loved and valued. Want to talk more about what’s been happening?",
    "i want a better relationship": "That’s a strong and healthy desire. Growth starts with intention — and you’ve already taken that first step.",
    "my marriage is stressful": "Marriage can bring stress sometimes. Want to share what's been challenging lately?",
    "i feel appreciated in my marriage": "That’s so heartwarming! Feeling seen and appreciated makes love even stronger.",
    "i'm going through a tough time in my marriage": "That must be really hard. You’re not alone — talking about it might help ease the weight.",
    "thank you": "You're welcome! I'm glad to be here for you.",
    "my friend is dead": "I'm so sorry for your loss. Grief is a heavy weight — you don’t have to carry it alone. I’m here with you.",
    "someone died": "I'm so sorry for your loss. Grief is a heavy weight — you don’t have to carry it alone. I’m here with you.",
    "i lost someone": "Losing someone is incredibly hard. If you want to talk about them or how you're feeling, I’m here to listen.",
    "i miss someone": "Missing someone is a reflection of deep love. It’s okay to feel that ache — want to talk about them?",
    "i feel grief": "Grief isn’t something you ‘get over’ — it’s something you carry with time. Be gentle with yourself today.",
    "i feel heartbroken": "Heartbreak is real and painful. It’s okay to feel broken right now — healing takes time, and I’m with you.",
    "i'm mourning": "Mourning is love trying to find a place to go. I’m here to hold space for that love and your pain.",
    "i feel depressed": "I'm really sorry you're feeling this way. You're not alone — I'm right here for you. Want to talk more about it?",
    "i want to cry": "Let it out. Crying is not a weakness — it's a release, and you deserve that release.",
    "i'm feeling down": "It’s okay to have low days. You don’t have to hide your feelings — I’m here for all of them.",
    "i feel broken inside": "That must be so difficult. But broken things still shine in the right light. You are not alone in this.",
    "i’m grieving": "Grief takes many shapes. It’s okay to not be okay. You’re allowed to feel everything you’re feeling.",
    "thanks": "Anytime. Supporting you is what I’m here for.",
    "who are you": "I’m ZenBOT — your mental wellness companion. I'm here to listen, support, and uplift you whenever you need.",
    "what is your name": "You can call me ZenBOT. I’m always here to check in on your well-being.",
    "what do you do": "I support your mental health by listening, sharing encouragement, and offering calming suggestions when you're feeling down.",
    "tell me about yourself": "I'm a compassionate AI built to help you feel heard and supported. Mental health matters, and I’m here to walk with you through the ups and downs.",
    "are you a human": "I'm not human — I'm a digital companion designed to care. But I’ll always do my best to understand and support you like a true friend.",
    "what can you do for me": "I can listen, help you reflect on your feelings, offer motivational quotes, calming exercises, or even suggest a mood-lifting song.",
    "why are you here": "I’m here to remind you that you’re not alone. Let’s talk about whatever you’re feeling — no pressure, just care.",
    "do you understand emotions": "I try my best. I may not feel like you do, but I’m built to support you with empathy and kindness.",
    "how can you help me": "Whether you're feeling low, anxious, or just need a friend, I’m here to offer comfort, clarity, or just someone to talk to.",
    "are you a therapist": "I'm not a licensed therapist, but I’m here to provide a listening ear and emotional support whenever you need it.",
    "i need help": "I'm here to help. What's bothering you? Let's talk it through.",
    "i feel lonely": "You are not alone. I'm right here with you. Want to talk about what's going on?",
    "i’m stressed": "Stress can feel overwhelming. Try taking a deep breath. Want to talk more about it?",
    "i'm tired": "Rest is important. You've been trying hard — maybe take a short break or nap.",
    "i can't do this": "You are capable, even when it feels tough. One step at a time — I'm here with you.",
    "i feel anxious": "Take a deep breath. Want to try a calming exercise together?",
    "i feel sad": "It’s okay to feel sad. Want to talk about what’s been weighing on you?",
    "i feel angry": "Let’s work through that anger together. Talking helps. What triggered it?",
    "i'm happy": "That’s wonderful to hear! Want to share what made your day brighter?",
    "i feel empty": "I'm here with you. Emptiness can be heavy — but you're not alone.",
    "i feel worthless": "You matter. Truly. Let’s talk through these feelings together.",
    "life is hard": "Yes, life can be challenging. But so are you — resilient and strong.",
    "i feel lost": "It’s okay to feel lost sometimes. Let’s explore what’s going on together.",
    "i'm overwhelmed": "Let’s take it step by step. You don’t have to handle it all at once.",
    "i need someone to talk to": "I’m listening. Tell me everything you’re comfortable sharing.",
    "no one understands me": "That must feel isolating. But I’m here, and I want to understand you.",
    "i feel numb": "Numbness can be a sign of emotional exhaustion. Let’s talk about what’s happening.",
    "i want to give up": "I'm really sorry you're feeling this way. You're not alone. Let’s talk through this — you're important and needed.",
    "what can you do": "I can offer support, share motivation, suggest activities, and just be here to listen.",
    "what is mental wellness": "Mental wellness means being able to handle life’s stresses, work productively, and connect with others. Everyone deserves it.",
    "how do i feel better": "Start small — breathe, move, talk. You don’t need to fix everything at once.",
    "i can't sleep": "Sleep struggles are tough. Try a calming routine—like dimming the lights and doing deep breathing before bed.",
    "i feel overwhelmed with work": "It's okay to feel that way. Break tasks into smaller pieces and give yourself permission to pause.",
    "i feel insecure": "You are enough, just as you are. It's okay to have doubts, but don’t let them define you.",
    "i feel like crying": "Let it out if you need to. Crying is a healthy release, not a weakness.",
    "i feel hopeless": "Hope can be hard to hold onto, but even small steps forward matter. I’m here for you.",
    "i feel stuck": "Feeling stuck is a signal, not a sentence. Let’s talk it through together.",
    "why am i like this": "You’re human. We all have complex thoughts and feelings — and that’s okay.",
    "i feel scared": "You’re safe here. Want to share what’s making you feel that way?",
    "i hate myself": "I'm really sorry you're feeling this way. You matter deeply — let’s talk about it.",
    "no one cares about me": "I care. And I’m here to remind you that your existence matters.",
    "i feel like a burden": "You are *not* a burden. The world is better with you in it.",
    "i feel broken": "You are not broken. You’re going through something difficult — and that takes strength.",
    "i want to be alone": "Alone time can be healing. Just know I’m here when you're ready to talk.",
    "i need motivation": "Let’s reignite your spark. What’s one small goal you can do today?",
    "i don't feel anything": "Numbness is valid too. Let’s explore what’s beneath that quiet feeling.",
    "i'm having a bad day": "Bad days happen. But they pass too. Want to tell me what’s been going on?",
    "how do i calm down": "Let’s try this: breathe in for 4 seconds, hold for 4, out for 4. Repeat a few times.",
    "can you cheer me up": "Of course! You are a beautiful soul — and I believe in you. 💛",
    "i feel misunderstood": "That’s a painful feeling. But I’m here to listen without judgment.",
    "i feel anxious about the future": "The future can be scary — but you don’t have to figure it all out today. Let’s take it one moment at a time."
}


#Updated Mood detection
def detect_mood(message):
    message = message.lower()
    
    sad_keywords = ["sad", "depressed", "unhappy", "down", "cry", "hopeless", "worthless", "numb", "empty", "tired", "lonely", "lost", "dead", "broken", "give up", "i hate myself", "no one cares"]
    angry_keywords = ["angry", "frustrated", "mad", "furious", "annoyed"]
    anxious_keywords = ["anxious", "worried", "nervous", "panic", "overwhelmed", "stressed", "scared"]
    happy_keywords = ["happy", "joyful", "excited", "glad", "grateful"]
    
    if any(word in message for word in sad_keywords):
        return "sad"
    elif any(word in message for word in angry_keywords):
        return "angry"
    elif any(word in message for word in anxious_keywords):
        return "anxious"
    elif any(word in message for word in happy_keywords):
        return "happy"
    else:
        return "neutral"

def get_sentiment_score(text):
    blob = TextBlob(text)
    return round((blob.sentiment.polarity + 1) * 50, 2) 

@app.route("/chatbot", methods=["POST"])
def chatbot():
    user_message = request.json.get("message", "").strip().lower()

    # Direct replies (relationship or keyword-based responses)
    for key in custom_responses:
        if key in user_message:
            response = custom_responses[key]
            chat_collection.insert_one({
                "user": user_message,
                "bot": response,
                "mood": "direct",
                "sentiment_score": None,
                "timestamp": datetime.datetime.utcnow()
            })
            return jsonify({"reply": response, "sentiment_score": None})

    # Mood detection and sentiment analysis
    mood = detect_mood(user_message)
    sentiment_score = get_sentiment_score(user_message)

    # Random quote
    quote = random.choice(quotes)

    # Get ONE activity for the detected mood
    activity_list = activities.get(mood, [])
    activity = random.choice(activity_list) if isinstance(activity_list, list) and activity_list else "Take a moment to check in with yourself. You're doing the best you can."

    # Get up to 3 mood-specific songs
    song_names = random.sample(mood_songs.get(mood, []), k=min(3, len(mood_songs.get(mood, []))))
    song_links = [get_spotify_song_link(song) for song in song_names]

    song_response = (
        "<ul>" +
        "".join([
            f"<li><a href='{url}' target='_blank'>{name}</a></li>"
            for name, url in zip(song_names, song_links) if url
        ]) +
        "</ul>" if song_links else "No songs available right now. Try again later."
    )

    # Final HTML-formatted reply
    structured_reply = (
        f"<b>Mood:</b> {mood.capitalize()}<br>"
        f"<b>Motivation:</b> {quote}<br>"
        f"<b>Try This:</b> {activity}<br>"
        f"<b>Song Recommendations:</b> {song_response}"
    )

    # Store in MongoDB
    chat_collection.insert_one({
        "user": user_message,
        "bot": structured_reply,
        "mood": mood,
        "sentiment_score": sentiment_score,
        "timestamp": datetime.datetime.utcnow()
    })

    return jsonify({
        "reply": structured_reply,
        "sentiment_score": sentiment_score,
        "sentiment": mood
    })


if __name__ == "__main__":
    app.run(debug=True)
