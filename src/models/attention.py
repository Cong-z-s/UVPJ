import torch
import torch.nn as nn
import torch.nn.functional as F


class SpatialAttention(nn.Module):
    """空间注意力机制"""

    def __init__(self, d_model):
        super().__init__()
        self.d_model = d_model
        self.W_q = nn.Linear(d_model, d_model)
        self.W_k = nn.Linear(d_model, d_model)
        self.W_v = nn.Linear(d_model, d_model)

    def forward(self, query, key, value, spatial_mask=None):
        Q = self.W_q(query)
        K = self.W_k(key)
        V = self.W_v(value)

        scores = torch.matmul(Q, K.transpose(-2, -1)) / (self.d_model ** 0.5)

        if spatial_mask is not None:
            scores = scores.masked_fill(spatial_mask == 0, -1e9)

        attn_weights = F.softmax(scores, dim=-1)
        output = torch.matmul(attn_weights, V)

        return output, attn_weights


class TemporalAttention(nn.Module):
    """时间注意力机制"""

    def __init__(self, d_model):
        super().__init__()
        self.d_model = d_model
        self.attention = nn.MultiheadAttention(d_model, num_heads=4, batch_first=True)

    def forward(self, sequence, time_mask=None):
        output, attn_weights = self.attention(
            sequence, sequence, sequence,
            key_padding_mask=time_mask
        )
        return output, attn_weights