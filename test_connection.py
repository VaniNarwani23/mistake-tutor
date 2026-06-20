# test_connection.py
# This is our very first script. Its only job is to prove that:
# 1. Our API key is being read correctly from the .env file
# 2. We can successfully send a message to Google's Gemini AI model
# 3. We can receive and print its response
#
# Nothing about "agents" yet — just the basic connection working.

import os
from dotenv import load_dotenv
from google import genai

# Step 1: Load the .env file so Python can see GOOGLE_API_KEY
load_dotenv()

# Step 2: Read the API key from the environment (it came from .env)
api_key = os.getenv("GOOGLE_API_KEY")

# A small safety check: if the key wasn't found, stop with a clear message
# instead of a confusing error later.
if not api_key:
    print("ERROR: Could not find GOOGLE_API_KEY. Check your .env file.")
else:
    # Step 3: Create a client - this is the object we use to talk to Gemini
    client = genai.Client(api_key=api_key)

    # Step 4: Send one simple message and ask for a response
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents="Say hello and tell me you are ready to help build an AI tutor agent."
    )

    # Step 5: Print what Gemini said back
    print("Gemini replied:")
    print(response.text)
