"""
Midtrans Configuration
"""
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Midtrans Credentials
MIDTRANS_CLIENT_KEY = os.getenv("MIDTRANS_CLIENT_KEY", "")
MIDTRANS_SERVER_KEY = os.getenv("MIDTRANS_SERVER_KEY", "")

# Environment: sandbox atau production
MIDTRANS_IS_PRODUCTION = os.getenv("MIDTRANS_IS_PRODUCTION", "False") == "True"

# API URLs
if MIDTRANS_IS_PRODUCTION:
    MIDTRANS_API_URL = "https://app.midtrans.com"
    MIDTRANS_SNAP_URL = "https://app.midtrans.com/snap/v1/transactions"
else:
    MIDTRANS_API_URL = "https://app.sandbox.midtrans.com"
    MIDTRANS_SNAP_URL = "https://app.sandbox.midtrans.com/snap/v1/transactions"
