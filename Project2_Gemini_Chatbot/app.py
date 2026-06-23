import os
import requests
from google import genai
from dotenv import load_dotenv

load_dotenv()

MODEL_NAME = "gemini-2.5-flash"
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))
chat_history = []


def get_bitcoin_price():
    try:
        url = "https://api.coindesk.com/v1/bpi/currentprice.json"
        response = requests.get(url, timeout=10)
        response.raise_for_status()
        data = response.json()
        return f"Current Bitcoin Price: ${data['bpi']['USD']['rate']}"
    except Exception:
        return "Unable to fetch Bitcoin price."


def build_prompt(user_input):
    conversation_context = ""
    for item in chat_history:
        conversation_context += f"User: {item['user']}\n"
        conversation_context += f"Bot: {item['bot']}\n"
    return conversation_context + f"User: {user_input}\nBot:"


print("Gemini Chatbot Started")
print("Type 'exit' to stop.\n")

try:
    while True:
        user_input = input("You: ")

        if user_input.strip().lower() == "exit":
            print("Goodbye!")
            break

        if "bitcoin price" in user_input.lower():
            answer = get_bitcoin_price()
            print("Bot:", answer)
            chat_history.append({"user": user_input, "bot": answer})
            continue

        prompt = build_prompt(user_input)
        try:
            response = client.models.generate_content(model=MODEL_NAME, contents=prompt)
            bot_reply = response.text.strip() if response.text else "Sorry, I couldn't generate a response."
        except Exception as error:
            bot_reply = "Sorry, I couldn't generate a response."
            print("Bot: Error communicating with Gemini.")
            print(str(error))

        print("Bot:", bot_reply)
        chat_history.append({"user": user_input, "bot": bot_reply})
finally:
    client.close()
