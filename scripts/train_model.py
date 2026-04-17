import pandas as pd
import numpy as np
import torch
import torch.nn as nn
from sklearn.preprocessing import MinMaxScaler
from torch.utils.data import DataLoader, Dataset

# 1. Load the data you collected in Phase 1
df = pd.read_csv('../data/hardware_data.csv')

# 2. Select the columns the AI will learn from
features = ['cpu_temp', 'cpu_usage_pct', 'ram_usage_pct', 'is_charging']
data = df[features].values

# 3. Scale data between 0 and 1 (Normalization)
scaler = MinMaxScaler()
scaled_data = scaler.fit_transform(data)

print(f"Data loaded! Total rows: {len(scaled_data)}")

def create_sequences(data, seq_length):
    xs, ys = [], []
    for i in range(len(data) - seq_length):
        x = data[i:(i + seq_length)] # The "Past" (30 rows)
        y = data[i + seq_length, 0]  # The "Future" (Target: cpu_temp)
        xs.append(x)
        ys.append(y)
    return np.array(xs), np.array(ys)

SEQ_LENGTH = 30 # Looking at last 30 seconds
X, y = create_sequences(scaled_data, SEQ_LENGTH)

# Convert to PyTorch Tensors (The format the AI brain understands)
X = torch.tensor(X, dtype=torch.float32)
y = torch.tensor(y, dtype=torch.float32).unsqueeze(1)

class ThermalTransformer(nn.Module):
    def __init__(self, input_size, hidden_size, num_layers, num_heads):
        super(ThermalTransformer, self).__init__()
        # 1. Linear layer to expand our features
        self.embedding = nn.Linear(input_size, hidden_size)
        
        # 2. The Transformer "Attention" layers
        encoder_layers = nn.TransformerEncoderLayer(d_model=hidden_size, nhead=num_heads, batch_first=True)
        self.transformer_encoder = nn.TransformerEncoder(encoder_layers, num_layers=num_layers)
        
        # 3. Final layer to output the predicted temperature
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x):
        x = self.embedding(x)
        x = self.transformer_encoder(x)
        x = x[:, -1, :] # Only take the prediction from the last time step
        return self.fc(x)

# Initialize the model
model = ThermalTransformer(input_size=4, hidden_size=64, num_layers=2, num_heads=4)

criterion = nn.MSELoss() # Measures how "wrong" the AI is
optimizer = torch.optim.Adam(model.parameters(), lr=0.001) # The "Corrector"

print("Starting Training...")
for epoch in range(50): # Run through the data 50 times
    model.train()
    optimizer.zero_grad()
    
    prediction = model(X)
    loss = criterion(prediction, y)
    
    loss.backward()
    optimizer.step()
    
    if (epoch+1) % 10 == 0:
        print(f'Epoch [{epoch+1}/50], Loss: {loss.item():.4f}')

# Save the brain so we can use it on the website later
torch.save(model.state_dict(), '../backend/models/thermal_model.pth')
print("Model saved to backend/models/thermal_model.pth")