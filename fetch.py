import requests

API_KEY = "AIzaSyAcrtf25drqTJVTo1iskOa7yYl1WikcU3I"  
VIDEO_ID = "yE6tIle64tU" 
URL = "https://www.googleapis.com/youtube/v3/commentThreads"
params = {
    "part": "snippet",
    "videoId": VIDEO_ID,
    "key": API_KEY,
    "maxResults": 10  
}
response = requests.get(URL, params=params)
if response.status_code == 200:
    data = response.json()
    comments = [
        item["snippet"]["topLevelComment"]["snippet"]["textDisplay"]
        for item in data.get("items", [])
    ]
    print(f" Video {VIDEO_ID} -> {len(comments)} comments fetched:\n")
    for idx, c in enumerate(comments, start=1):
        print(f"{idx}. {c}")
else:
    print(" API Error:", response.status_code, response.text)
