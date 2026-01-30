import requests
from bs4 import BeautifulSoup
import os
import urllib
import time

def download_ship_images(query="rescure ships", num_images=20, save_folder="ship_images"):
    if not os.path.exists(save_folder):
        os.makedirs(save_folder)

    search_url = f"https://duckduckgo.com/?q={query}&t=h_&iar=images&iax=images&ia=images"
    headers = {"User-Agent": "Mozilla/5.0"}
    time.sleep(2)
    res = requests.get(search_url, headers=headers)

    # DuckDuckGo requires a token (vqd)
    soup = BeautifulSoup(res.text, "html.parser")
    vqd_token = None
    for script in soup.find_all("script"):
        if "vqd=" in script.text:
            vqd_token = script.text.split('vqd="')[1].split('"')[0]
            break

    if not vqd_token:
        print("Could not extract token.")
        return

    image_api_url = f"https://duckduckgo.com/i.js"
    params = {
        "l": "us-en",
        "o": "json",
        "q": query,
        "vqd": vqd_token,
        "f": "",
        "p": "1",
        "s": "0"
    }

    session = requests.Session()
    session.headers.update(headers)

    count = 0
    while count < num_images:
        try:
            time.sleep(2)  # To avoid throttling
            res = session.get(image_api_url, params=params)
            if "application/json" in res.headers.get("Content-Type", ""):
                data = res.json()
            else:
                print("Non-JSON response received. Stopping.")
                print(res.text[:500])
                break

            for result in data["results"]:
                image_url = result["image"]
                try:
                    img_name = os.path.join(save_folder, f"{count+1}.jpg")
                    urllib.request.urlretrieve(image_url, img_name)
                    print(f"Downloaded: {img_name}")
                    count += 1
                    if count >= num_images:
                        break
                except Exception as e:
                    print(f"Error downloading {image_url}: {e}")
            if "next" in data:
                params["s"] = str(int(params["s"]) + len(data["results"]))
            else:
                break
        except Exception as e:
            print(f"Error in API call: {e}")
            break

download_ship_images(query="rescue ship", num_images=30)
