# shiprocket_api/views.py → FINAL CLEAN & WORKING

from rest_framework.decorators import api_view
from rest_framework.response import Response
import requests

# PASTE YOUR BRAND NEW TOKEN HERE (from step 1)
SHIPROCKET_TOKEN = ""


BASE_URL = "https://apiv2.shiprocket.in/v1/external"

@api_view(['POST'])
def check_rates(request):
    try:
        headers = {
            "Authorization": f"Bearer {SHIPROCKET_TOKEN}",
            "Content-Type": "application/json"
        }
        resp = requests.get(
            f"{BASE_URL}/courier/serviceability/",
            params=request.data,
            headers=headers,
            timeout=20
        )
        return Response(resp.json())
    except Exception as e:
        return Response({"error": str(e)}, status=500)


@api_view(['POST'])
def create_order(request):
    try:
        headers = {
            "Authorization": f"Bearer {SHIPROCKET_TOKEN}",
            "Content-Type": "application/json"
        }
        payload = request.data.copy()
        payload["pickup_location"] = "Delhi Warehouse"  # Change if your location is different

        resp = requests.post(
            f"{BASE_URL}/orders/create/adhoc",
            json=payload,
            headers=headers,
            timeout=30
        )
        return Response(resp.json())
    except Exception as e:
        return Response({"error": str(e)}, status=500)