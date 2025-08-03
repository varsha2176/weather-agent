import os
import requests
from flask import Flask, request, jsonify, render_template

app = Flask(__name__)

# Use your Visual Crossing API key directly here
VISUAL_CROSSING_API_KEY = "Z26GFPBWVGQTV3ESDF7NAXXE9"

def get_weather(city, date_str):
    url = f"https://weather.visualcrossing.com/VisualCrossingWebServices/rest/services/timeline/{city}/{date_str}"
    params = {
        "unitGroup": "metric",
        "key": VISUAL_CROSSING_API_KEY,
        "include": "days",
        "contentType": "json"
    }
    resp = requests.get(url, params=params)
    if not resp.ok:
        return {"error": f"No data found for this date/city (status {resp.status_code})"}
    data = resp.json()
    if "days" not in data or not data["days"]:
        return {"error": "No data found for this date/city"}
    day = data["days"][0]
    return {
        "city": data.get("address", city),
        "date": date_str,
        "tempmax": day.get("tempmax"),
        "tempmin": day.get("tempmin"),
        "temp": day.get("temp"),
        "description": day.get("description", day.get("conditions")),
        "humidity": day.get("humidity"),
        "windspeed": day.get("windspeed"),
        "pressure": day.get("pressure"),
        "precip": day.get("precip"),
        "cloudcover": day.get("cloudcover"),
        "visibility": day.get("visibility"),
        "uvindex": day.get("uvindex"),
        "sunrise": day.get("sunrise"),
        "sunset": day.get("sunset")
    }

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/weather", methods=["GET"])
def weather():
    city = request.args.get("city")
    date = request.args.get("date")
    if not city or not date:
        return jsonify({"error": "Please provide city and date in YYYY-MM-DD format"}), 400
    data = get_weather(city, date)
    if "error" in data:
        return jsonify({"error": data["error"]}), 404
    return jsonify(data)

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5000))
    app.run(host="0.0.0.0", port=port)
