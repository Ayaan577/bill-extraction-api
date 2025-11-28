import requests
import json
import time

def test_api():
    url = "http://localhost:8000/extract-bill-data"
    # Use one of the sample URLs provided in the prompt or a public one
    # The prompt gave: https://hackrx.blob.core.windows.net/assets/datathon-IIT/sample_2.png...
    # Let's use a known sample from the prompt description
    sample_doc_url = "https://hackrx.blob.core.windows.net/assets/datathon-IIT/sample_2.png?sv=2025-07-05&spr=https&st=2025-11-28T07%3A21%3A28Z&se=2026-11-29T07%3A21%3A00Z&sr=b&sp=r&sig=GTu74m7MsMT1fXcSZ8v92ijcymmu55sRklMfkTPuobc%3D"
    
    payload = {
        "document": sample_doc_url
    }
    
    print(f"Testing API with URL: {sample_doc_url}")
    
    try:
        response = requests.post(url, json=payload)
        print(f"Status Code: {response.status_code}")
        
        if response.status_code == 200:
            data = response.json()
            print("Response JSON:")
            print(json.dumps(data, indent=2))
            
            if data.get("is_success"):
                print("SUCCESS: API returned success=true")
            else:
                print("FAILURE: API returned success=false")
        else:
            print(f"FAILURE: API returned status {response.status_code}")
            print(response.text)
            
    except Exception as e:
        print(f"Exception during test: {e}")

if __name__ == "__main__":
    # Wait a bit for server to start if running immediately after
    time.sleep(2)
    test_api()
