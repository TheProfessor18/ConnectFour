import os
import torch
from torch import nn
import numpy as np
from torch.utils.data import DataLoader
from torchvision import datasets
from torchvision.transforms import v2

class NeuralNetwork(nn.Module):
    def __init__(self):
        super().__init__()
        self.flatten = nn.Flatten()
        self.linear_tanh_stack = nn.Sequential(
            nn.Linear(42, 24),
            nn.Tanh(),
            nn.Linear(24, 24),
            nn.Tanh(),
            nn.Linear(24, 24),
            nn.Tanh(),
            nn.Linear(24, 1)
        )

    def forward(self, x):
        x = np.reshape(x, 42)
        try:
            x = torch.from_numpy(x)
        except:
            pass
        x = x.float()
        #x = self.flatten(x)
        logits = self.linear_tanh_stack(x)
        return logits

class Model:
    def __init__(self):
        #device = torch.accelerator.current_accelerator().type if torch.accelerator.is_available() else "cpu"
        self.device = 'cpu'

        print(f"Using {self.device} device")

        try:
            self.internalmodel = torch.load('model.pth', weights_only=False)
        except:
            self.internalmodel = NeuralNetwork().to(self.device)

        self.loss = nn.MSELoss()
        self.optimizer = torch.optim.SGD(self.internalmodel.parameters(), lr=0.01)

    def train(self, input, target):
        input = np.reshape(input, 42)
        input = torch.from_numpy(input)
        target = torch.tensor([target], dtype=torch.int8)
        self.internalmodel.train()
        input, target = input.to(self.device), target.to(self.device)

        pred = self.internalmodel(input)
        loss = self.loss(pred, target)

        loss.backward()
        self.optimizer.step()
        self.optimizer.zero_grad()

    def get(self, input):
        self.internalmodel.eval()
        with torch.no_grad():
            return self.internalmodel.forward(input)

    def save(self):
        torch.save(self.internalmodel, 'model.pth')


