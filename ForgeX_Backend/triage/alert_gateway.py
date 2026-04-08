import os
from twilio.rest import Client
from dotenv import load_dotenv

# 1. LOAD THE SECRETS FROM YOUR .ENV FILE
load_dotenv()

TWILIO_ACCOUNT_SID = os.getenv('TWILIO_ACCOUNT_SID')
TWILIO_AUTH_TOKEN = os.getenv('TWILIO_AUTH_TOKEN')
TWILIO_PHONE_NUMBER = os.getenv('TWILIO_PHONE_NUMBER')

# 2. ROLE-BASED NUMBERS (The Perfect Demo Setup)
MONITOR_PHONE = '+919110451061'         # Your verified number (Gets the standard SMS)
POLICE_DISPATCH_PHONE = '+918088668232' # Replace with your friend's verified number (Gets the Voice Call)

# Initialize the Twilio client using the secure variables
client = Client(TWILIO_ACCOUNT_SID, TWILIO_AUTH_TOKEN)

# 3. THE GATEWAY FUNCTIONS
def send_sms_alert(threat_details):
    """Sends an SMS to the CCTV Monitor."""
    print("Gateway: Sending SMS to Monitor...")
    try:
        message = client.messages.create(
            body=f"Sentinel X Warning: {threat_details}",
            from_=TWILIO_PHONE_NUMBER,
            to=MONITOR_PHONE
        )
        print(f"Gateway: Success! SMS sent. ID: {message.sid}")
    except Exception as e:
        print(f"Gateway: FAILED to send SMS. Error: {e}")

def trigger_emergency_call(threat_details):
    """Initiates an automated voice call to the Police Dispatch."""
    print("Gateway: Initiating emergency call to Police...")
    twiml_instructions = f"<Response><Say>Attention! Critical threat detected by Sentinel X. {threat_details}</Say></Response>"
    
    try:
        call = client.calls.create(
            twiml=twiml_instructions,
            from_=TWILIO_PHONE_NUMBER,
            to=POLICE_DISPATCH_PHONE
        )
        print(f"Gateway: Success! Call initiated. ID: {call.sid}")
    except Exception as e:
        print(f"Gateway: FAILED to make call. Error: {e}")

# 4. YOUR LOCAL TESTING BLOCK
if __name__ == "__main__":
    print("--- Sentinel X Tiered Response Test ---")
    
    # This will send a text to YOUR phone
    send_sms_alert("Suspicious activity recorded in Sector 4.")
    
    # This will make a robotic voice call to YOUR FRIEND'S phone!
    trigger_emergency_call("Weapon detected in main lobby.")