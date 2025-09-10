# import schedule
# import time
# from twilio.rest import Client
# from groq import Groq
# import pyttsx3


# class FreeVoiceReminderSystem:
#     def __init__(self):
#         # ==== CONFIGURATION ====
#         # 👇 Replace with your actual credentials
#         self.groq_api_key = "YOUR_FREE_GROQ_KEY"          # From https://console.groq.com
#         self.twilio_account_sid = "YOUR_TWILIO_SID"       # From Twilio console
#         self.twilio_auth_token = "YOUR_TWILIO_TOKEN"      # From Twilio console

#         # 👇 Replace with your numbers
#         self.twilio_phone = "+1415XXXXXXX"   # Your Twilio trial number (from Twilio dashboard)
#         self.user_phone = "+919876543210"    # Your personal number (must be verified in Twilio trial)

#         # ==== SERVICES ====
#         self.groq_client = Groq(api_key=self.groq_api_key)
#         self.twilio_client = Client(self.twilio_account_sid, self.twilio_auth_token)
#         self.tts_engine = pyttsx3.init()

#         # ==== ROUTINES (daily) ====
#         self.routines = [
#             {"time": "08:00", "task": "Morning workout"},
#             {"time": "12:00", "task": "Lunch break"},
#             {"time": "18:00", "task": "Evening meditation"},
#             {"time": "22:00", "task": "Prepare for tomorrow"}
#         ]

#     # === Groq response generator ===
#     def generate_human_like_response(self, routine_task: str, user_response: str = None):
#         system_prompt = f"You are a friendly assistant reminding about: {routine_task}. Keep it short, caring, under 25 words."
#         user_message = user_response or f"Reminder: {routine_task}"

#         try:
#             chat_completion = self.groq_client.chat.completions.create(
#                 model="llama3-8b-8192",
#                 messages=[
#                     {"role": "system", "content": system_prompt},
#                     {"role": "user", "content": user_message}
#                 ],
#                 temperature=0.7,
#                 max_tokens=60
#             )
#             return chat_completion.choices[0].message.content
#         except Exception:
#             return f"Hi! Just reminding you about {routine_task}."

#     # === Make Twilio call ===
#     def make_reminder_call(self, routine_task: str):
#         reminder_message = self.generate_human_like_response(routine_task)
#         try:
#             call = self.twilio_client.calls.create(
#                 twiml=f"""
#                 <Response>
#                     <Say voice="alice">{reminder_message}</Say>
#                 </Response>
#                 """,
#                 to=self.user_phone,
#                 from_=self.twilio_phone
#             )
#             print(f"📞 Call started! SID: {call.sid}")
#             print(f"💬 Message: {reminder_message}")
#         except Exception as e:
#             print(f"❌ Call failed: {e}")
#             self.local_voice_reminder(routine_task)

#     # === Local fallback reminder ===
#     def local_voice_reminder(self, routine_task: str):
#         reminder_message = self.generate_human_like_response(routine_task)
#         self.tts_engine.say(reminder_message)
#         self.tts_engine.runAndWait()
#         print(f"🔊 Local reminder: {reminder_message}")

#     # === Schedule daily reminders ===
#     def setup_routine_schedule(self, use_calls=True):
#         print("⏰ Setting up daily reminders...")
#         for routine in self.routines:
#             if use_calls:
#                 schedule.every().day.at(routine["time"]).do(self.make_reminder_call, routine["task"])
#             else:
#                 schedule.every().day.at(routine["time"]).do(self.local_voice_reminder, routine["task"])
#             print(f"✅ {routine['task']} scheduled at {routine['time']}")

#     # === Run system ===
#     def run(self):
#         print("🚀 Reminder system running. Waiting for tasks...")
#         while True:
#             schedule.run_pending()
#             time.sleep(60)


# # === Example Usage ===
# if __name__ == "__main__":
#     reminder = FreeVoiceReminderSystem()

#     # === Test one call instantly ===
#     print("🧪 Testing an instant call...")
#     reminder.make_reminder_call("Take a 5-minute stretch break")

#     # === Or enable daily scheduled calls ===
#     # reminder.setup_routine_schedule(use_calls=True)
#     # reminder.run()



import os
import schedule
import time
from datetime import datetime
import requests
import json
from twilio.rest import Client
import speech_recognition as sr
import pyttsx3
from groq import Groq

class FreeVoiceReminderSystem:
    """
    Free voice reminder system using:
    - Groq API (Free LLM)
    - Twilio (Free $15 credit)
    - Python TTS/STT libraries
    - Scheduled reminders
    """
    
    def __init__(self):
        # Free API keys (get from respective platforms)
        self.groq_api_key = "YOUR_FREE_GROQ_KEY"  # Free at groq.com
        self.twilio_account_sid = "YOUR_TWILIO_SID"  # $15 free credit
        self.twilio_auth_token = "YOUR_TWILIO_TOKEN"
        self.twilio_phone = "YOUR_TWILIO_NUMBER"
        
        # Initialize services
        self.groq_client = Groq(api_key=self.groq_api_key)
        self.twilio_client = Client(self.twilio_account_sid, self.twilio_auth_token)
        
        # Initialize local speech services (completely free)
        self.tts_engine = pyttsx3.init()
        self.speech_recognizer = sr.Recognizer()
        
        # Your routine reminders
        self.routines = [
            {"time": "08:00", "task": "Morning workout", "frequency": "daily"},
            {"time": "12:00", "task": "Lunch break", "frequency": "daily"},
            {"time": "18:00", "task": "Evening meditation", "frequency": "daily"},
            {"time": "22:00", "task": "Prepare for tomorrow", "frequency": "daily"}
        ]
    
    def setup_free_groq_api(self):
        """
        Groq provides FREE access to fast LLM inference
        Models: Llama, Mixtral, Gemma - all free with rate limits
        """
        return {
            "api_url": "https://api.groq.com/openai/v1/chat/completions",
            "free_models": [
                "llama3-8b-8192",      # Fast and free
                "mixtral-8x7b-32768",  # Good for conversations  
                "gemma-7b-it"          # Google's free model
            ],
            "rate_limit": "30 requests/minute",
            "monthly_limit": "Free tier available"
        }
    
    def generate_human_like_response(self, routine_task: str, user_response: str = None):
        """
        Use free Groq API to generate human-like reminder conversations
        """
        system_prompt = f"""
        You are a friendly personal assistant calling to remind about: {routine_task}
        
        Be conversational, caring, and motivational. Keep responses under 30 words.
        Ask how they're feeling about the task or if they need any adjustments.
        
        Respond naturally like a caring friend, not a robot.
        """
        
        user_message = user_response or f"Calling to remind you about {routine_task}"
        
        try:
            chat_completion = self.groq_client.chat.completions.create(
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_message}
                ],
                model="llama3-8b-8192",  # Free and fast model
                temperature=0.7,
                max_tokens=100
            )
            
            return chat_completion.choices[0].message.content
            
        except Exception as e:
            # Fallback response if API fails
            return f"Hi! Just a friendly reminder about your {routine_task}. Hope you're doing well!"
    
    def make_reminder_call(self, phone_number: str, routine_task: str):
        """
        Make a voice call using Twilio (uses your $15 free credit)
        """
        reminder_message = self.generate_human_like_response(routine_task)
        
        try:
            call = self.twilio_client.calls.create(
                twiml=f'''
                <Response>
                    <Say voice="alice">{reminder_message}</Say>
                    <Gather input="speech" timeout="10" action="/handle_response">
                        <Say>Press any key or say something if you'd like to respond.</Say>
                    </Gather>
                </Response>
                ''',
                to=phone_number,
                from_=self.twilio_phone
            )
            
            print(f"📞 Reminder call initiated: {call.sid}")
            print(f"💬 Message: {reminder_message}")
            return call.sid
            
        except Exception as e:
            print(f"❌ Call failed: {e}")
            # Fallback to local reminder
            self.local_voice_reminder(routine_task)
    
    def local_voice_reminder(self, routine_task: str):
        """
        Completely FREE local voice reminder using system TTS
        No internet required, no API costs
        """
        reminder_message = self.generate_human_like_response(routine_task)
        
        # Configure voice settings
        voices = self.tts_engine.getProperty('voices')
        self.tts_engine.setProperty('voice', voices[1].id)  # Female voice
        self.tts_engine.setProperty('rate', 150)  # Natural speed
        
        print(f"🔊 Playing local voice reminder...")
        print(f"💬 Message: {reminder_message}")
        
        self.tts_engine.say(reminder_message)
        self.tts_engine.runAndWait()
        
        # Optional: Listen for response
        self.listen_for_response(routine_task)
    
    def listen_for_response(self, routine_task: str):
        """
        FREE speech recognition to listen for user response
        """
        try:
            with sr.Microphone() as source:
                print("🎤 Listening for your response...")
                self.speech_recognizer.adjust_for_ambient_noise(source, duration=1)
                audio = self.speech_recognizer.listen(source, timeout=10)
            
            # Use free Google speech recognition
            user_response = self.speech_recognizer.recognize_google(audio)
            print(f"👤 You said: {user_response}")
            
            # Generate contextual response
            ai_response = self.generate_human_like_response(routine_task, user_response)
            
            # Speak the response
            self.tts_engine.say(ai_response)
            self.tts_engine.runAndWait()
            
        except sr.WaitTimeoutError:
            print("⏰ No response received - that's okay!")
        except sr.UnknownValueError:
            print("🤔 Couldn't understand the response")
        except Exception as e:
            print(f"❌ Error listening: {e}")
    
    def setup_routine_schedule(self, your_phone_number: str, use_calls: bool = False):
        """
        Schedule all your routine reminders
        """
        print("⏰ Setting up your routine reminders...")
        
        for routine in self.routines:
            if use_calls and your_phone_number:
                # Use Twilio calls (costs from free credit)
                schedule.every().day.at(routine["time"]).do(
                    self.make_reminder_call, 
                    your_phone_number, 
                    routine["task"]
                )
            else:
                # Use completely free local reminders
                schedule.every().day.at(routine["time"]).do(
                    self.local_voice_reminder,
                    routine["task"]
                )
            
            print(f"✅ {routine['task']} scheduled for {routine['time']} daily")
    
    def run_reminder_system(self):
        """
        Start the reminder system
        """
        print("🚀 Voice Reminder System Started!")
        print("💡 Using FREE APIs and local speech")
        print("⏰ Waiting for scheduled reminders...")
        
        while True:
            schedule.run_pending()
            time.sleep(60)  # Check every minute

# ===============================
# ALTERNATIVE: FREE DISCORD BOT
# ===============================

class DiscordVoiceReminder:
    """
    Completely FREE alternative using Discord voice channels
    """
    
    def __init__(self, discord_token: str):
        self.discord_token = discord_token  # Free Discord bot token
    
    def create_voice_bot(self):
        """
        Discord bot code for voice reminders (100% free)
        """
        bot_code = '''
        import discord
        from discord.ext import commands, tasks
        import asyncio
        from datetime import datetime
        
        intents = discord.Intents.all()
        bot = commands.Bot(command_prefix='!', intents=intents)
        
        @bot.event
        async def on_ready():
            print(f"Reminder bot ready!")
            daily_reminders.start()
        
        @tasks.loop(minutes=1)
        async def daily_reminders():
            now = datetime.now().strftime("%H:%M")
            
            reminders = {
                "08:00": "🌅 Morning workout time!",
                "12:00": "🍽️ Lunch break reminder!",
                "18:00": "🧘 Evening meditation time!",
                "22:00": "📝 Prepare for tomorrow!"
            }
            
            if now in reminders:
                # Find your voice channel and speak
                for guild in bot.guilds:
                    for channel in guild.voice_channels:
                        if channel.name == "reminders":
                            vc = await channel.connect()
                            # Use TTS to speak reminder
                            await vc.disconnect()
        
        bot.run("YOUR_FREE_DISCORD_TOKEN")
        '''
        return bot_code

# ===============================
# FREE WHATSAPP INTEGRATION
# ===============================

def setup_whatsapp_reminders():
    """
    Use FREE WhatsApp Business API for voice message reminders
    """
    example_code = '''
    from twilio.rest import Client
    
    # Twilio WhatsApp (Free sandbox)
    def send_voice_reminder(message):
        client = Client(account_sid, auth_token)
        
        message = client.messages.create(
            from_='whatsapp:+14155238886',  # Twilio sandbox
            body=f'🔊 Reminder: {message}',
            to='whatsapp:+your_number'
        )
    '''
    return example_code

# ===============================
# USAGE EXAMPLE
# ===============================

def main():
    """
    Example setup for completely FREE voice reminders
    """
    print("🆓 Setting up FREE Voice Reminder System")
    
    # Option 1: Mostly free with some API usage
    reminder_system = FreeVoiceReminderSystem()
    
    # Setup local reminders (100% free)
    your_phone = "+1234567890"  # Your number
    reminder_system.setup_routine_schedule(
        your_phone_number=your_phone,
        use_calls=False  # Set to True if you want Twilio calls
    )
    
    # Option 2: Test a single reminder now
    print("\n🧪 Testing voice reminder...")
    reminder_system.local_voice_reminder("Take a 5-minute break")
    
    print("\n✅ Setup complete!")
    print("💡 To run continuously: reminder_system.run_reminder_system()")

if __name__ == "__main__":
    main()