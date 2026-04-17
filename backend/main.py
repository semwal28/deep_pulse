import torch
import numpy as np
import json
import pandas as pd
from fastapi import FastAPI, WebSocket
from sklearn.preprocessing import MinMaxScaler
from models.thermal_model import ThermalTransformer

app = FastAPI()

# --- 1. CONFIGURATION ---
INPUT_SIZE = 4 
HIDDEN_SIZE = 64
NUM_LAYERS = 2
NUM_HEADS = 4

# --- 2. SETUP SCALER (The Translator) ---
# We use the same scale as your training phase to "un-squish" the AI results
scaler = MinMaxScaler()
# Min/Max values based on typical laptop hardware ranges
scaler.fit([
    [30.0, 0.0, 0.0, 0.0],   # [temp, cpu, ram, charging]
    [100.0, 100.0, 100.0, 1.0] 
])

# --- 3. LOAD THE BRAIN ---
model = ThermalTransformer(INPUT_SIZE, HIDDEN_SIZE, NUM_LAYERS, NUM_HEADS)
model.load_state_dict(torch.load("models/thermal_model.pth", map_location=torch.device('cpu')))
model.eval()

print("✅ Deep-Pulse AI Brain: LOADED")

# --- 4. THE LIVE TUNNEL (WebSocket) ---
@app.websocket("/ws")
async def websocket_endpoint(websocket: WebSocket):
    await websocket.accept()
    print("💻 Connection Established with Client")
    
    try:
        while True:
            # A. Receive data from Postman or your Laptop
            raw_data = await websocket.receive_text()
            data = json.loads(raw_data)
            
            # B. Pre-process (Scale the data for the AI)
            features = [[
                data['cpu_temp'], 
                data['cpu_usage_pct'], 
                data['ram_usage_pct'], 
                data['is_charging']
            ]]
            scaled_features = scaler.transform(features)
            
            # C. Convert to Tensor (Sequence Length = 1 for real-time)
            input_tensor = torch.tensor([scaled_features], dtype=torch.float32)

            # D. AI Prediction
            with torch.no_grad():
                prediction_scaled = model(input_tensor).item()

            # E. Post-process (Inverse Scale back to Celsius)
            # We create a dummy 1x4 row to reverse the temperature column (index 0)
            dummy_row = np.zeros((1, 4))
            dummy_row[0, 0] = prediction_scaled
            unscaled_prediction = scaler.inverse_transform(dummy_row)[0, 0]

            # F. Send the corrected response
            response = {
                "current_temp": data['cpu_temp'],
                "predicted_temp": round(float(unscaled_prediction), 2),
                "timestamp": data['timestamp'],
                "status": "stable" if unscaled_prediction < 80 else "critical"
            }
            await websocket.send_text(json.dumps(response))
            
    except Exception as e:
        print(f"❌ Connection Closed: {e}")