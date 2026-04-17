import torch
import torch.nn as nn

class ThermalTransformer(nn.Module):
    def __init__(self, input_size, hidden_size, num_layers, num_heads):
        super(ThermalTransformer, self).__init__()
        self.embedding = nn.Linear(input_size, hidden_size)
        
        encoder_layers = nn.TransformerEncoderLayer(
            d_model=hidden_size, 
            nhead=num_heads, 
            batch_first=True
        )
        self.transformer_encoder = nn.TransformerEncoder(
            encoder_layers, 
            num_layers=num_layers
        )
        
        self.fc = nn.Linear(hidden_size, 1)

    def forward(self, x):
        x = self.embedding(x)
        x = self.transformer_encoder(x)
        # We take the last time step for prediction
        x = x[:, -1, :] 
        return self.fc(x)