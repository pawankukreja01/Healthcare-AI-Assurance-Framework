"""Optional CPU training adapter for the extended benchmark."""
import torch
from torch import nn


def torch_scores(train, labels, test, noisy):
    torch.manual_seed(42)
    torch.set_num_threads(1)
    net = nn.Sequential(nn.Linear(train.shape[1],32), nn.ReLU(), nn.Linear(32,12),
                        nn.ReLU(), nn.Linear(12,1))
    optimiser = torch.optim.Adam(net.parameters(), lr=.005, weight_decay=.001)
    loss = nn.BCEWithLogitsLoss()
    x = torch.tensor(train, dtype=torch.float32)
    y = torch.tensor(labels, dtype=torch.float32)
    for _ in range(100):
        optimiser.zero_grad()
        loss(net(x).flatten(), y).backward()
        optimiser.step()
    net.eval()
    with torch.no_grad():
        return [net(torch.tensor(v,dtype=torch.float32)).flatten().sigmoid().numpy()
                for v in (test,noisy)]
