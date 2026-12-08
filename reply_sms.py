import os
from twilio.rest import Client

from dotenv import load_dotenv

from timertracker import update_user_status

from flask import Flask, request, Response
from twilio.twiml.messaging_response import MessagingResponse

load_dotenv()

from session_manager import app_name, session_service
from deployment.my_agent import app as adk_app
from backend.remote_chat_dashboard import send_message_get_response

import time

account_sid = os.getenv("TWILIO_ACCOUNT_SID")
auth_token = os.getenv("TWILIO_AUTH_TOKEN")
TWILIO_PHONE_NUM = os.getenv("TWILIO_PHONE_NUM")
client = Client(account_sid, auth_token)


# to track timestamps: { "user_id": [timestamp1, timestamp2] }
request_tracker = {}
RATE_LIMIT = 10
TIME_WINDOW_SEC = 60
STATIC_WARNING = "System Warning: You have sent too many messages. Please wait a minute and try again."

app = Flask(__name__)

@app.route("/reply_sms", methods=['POST'])

async def reply_sms():
    # Takes the user's input text.
    incoming_msg = request.values.get('Body', '')
    # Gets the user's phone number as the user_id and removes the '+' character at the start of the number.
    user_id = request.values.get('From', 'default_user').replace('+', '')

    # reply rate
    current_time = time.time()
    if user_id not in request_tracker:
        request_tracker[user_id] = []
    request_tracker[user_id] = [t for t in request_tracker[user_id] if current_time - t < TIME_WINDOW_SEC]
    
    # check if they hit the 10 request cap
    if len(request_tracker[user_id]) >= RATE_LIMIT:
        print(f"Throttled attempt logged from {user_id}")
        resp = MessagingResponse()
        resp.message(STATIC_WARNING)
        return Response(str(resp), mimetype='text/xml')
        
    # if under limit, record this request and proceed to LLM
    request_tracker[user_id].append(current_time)
    #Log activity and reset timer for the user.
    update_user_status(user_id, incoming_msg)


    # New reply_text variable.
    reply_text = ""

    try:
        #Log activity and reset timer for the user.
        update_user_status(user_id, incoming_msg)

        agents_response = await send_message_get_response(user_id, incoming_msg)
        reply_text = agents_response.get("contents")
    except Exception as e:
        reply_text = f"Runner Error: {str(e)}"

    # Create a Twilio client that retains agent reply and numbers sent from and to
    if reply_text and TWILIO_PHONE_NUM:
        client.messages.create(
            body=reply_text,
            from_=TWILIO_PHONE_NUM,
            to=user_id
        )


    # Create a new Twilio MessagingResponse.
    resp = MessagingResponse()
    # Return the TwiML (as XML) response.
    return Response(str(resp), mimetype='text/xml')

if __name__ == "__main__":
    app.run(port=3000)