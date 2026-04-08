"""
Midtrans Payment Helper
"""
import midtransclient
from midtrans_config import MIDTRANS_SERVER_KEY, MIDTRANS_CLIENT_KEY, MIDTRANS_IS_PRODUCTION
import uuid

# Initialize Snap API
snap = midtransclient.Snap(
    is_production=MIDTRANS_IS_PRODUCTION,
    server_key=MIDTRANS_SERVER_KEY,
    client_key=MIDTRANS_CLIENT_KEY
)

def create_transaction(order_id, gross_amount, customer_details, item_details):
    """
    Create Midtrans transaction
    
    Args:
        order_id: Unique order ID (string)
        gross_amount: Total amount (integer)
        customer_details: Dict with customer info
        item_details: List of items
    
    Returns:
        Dict with token and redirect_url
    """
    
    transaction_details = {
        'order_id': order_id,
        'gross_amount': gross_amount
    }
    
    param = {
        'transaction_details': transaction_details,
        'customer_details': customer_details,
        'item_details': item_details,
        'enabled_payments': [
            'credit_card', 
            'bca_va', 
            'bni_va', 
            'bri_va', 
            'permata_va',
            'other_va',
            'gopay', 
            'shopeepay',
            'qris'
        ]
    }
    
    try:
        transaction = snap.create_transaction(param)
        return {
            'success': True,
            'token': transaction['token'],
            'redirect_url': transaction['redirect_url']
        }
    except Exception as e:
        print(f"Midtrans Error: {e}")
        return {
            'success': False,
            'error': str(e)
        }

def check_transaction_status(order_id):
    """
    Check transaction status
    
    Args:
        order_id: Order ID to check
    
    Returns:
        Dict with transaction status
    """
    try:
        status = snap.transactions.status(order_id)
        return {
            'success': True,
            'status': status
        }
    except Exception as e:
        print(f"Status Check Error: {e}")
        return {
            'success': False,
            'error': str(e)
        }

def generate_order_id(id_parkir):
    """
    Generate unique order ID
    
    Args:
        id_parkir: Parking transaction ID
    
    Returns:
        Unique order ID string
    """
    import time
    timestamp = int(time.time())
    return f"PARKIR-{id_parkir}-{timestamp}"
