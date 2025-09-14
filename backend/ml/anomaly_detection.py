import torch
import torch.nn as nn
import numpy as np
from collections import deque

class LSTMmodel(nn.Module):
  def __init__(self, input_size = 3, hidden_size = 16):
    super().__init__()
    self.LSTM1 = nn.LSTM(input_size, hidden_size, batch_first=True)
    self.decoder = nn.Linear(hidden_size, input_size)

  def forward(self, x):
    lstm_out, _ = self.LSTM1(x)
    out = self.decoder(lstm_out)
    return out
  

class AnomalyDetector:
  def __init__(self):
    self.sessions = 0
    self.threshold = 0.5
    self.model = LSTMmodel()
    self.optimizer = torch.optim.Adam(self.model.parameters(), lr=0.001)
    self.is_trained = False
    self.baseline_sessions = deque(maxlen=25)
  
  def add_session(self, session_features):
    self.sessions += 1
    if self.sessions <= 10:
      self.baseline_sessions.append(session_features)
      
      if self.sessions == 10:
        print('training baseline with initial 10 sessions')
        self.train_baseline()

      return 0.0
    
    elif self.sessions <= 25:
      anomaly_score = self.detect_anomaly(session_features)

      if anomaly_score <= self.threshold:
        self.baseline_sessions.append(session_features)
        self.train_baseline()
      
      return anomaly_score
    
    else:
      anomaly_score = self.detect_anomaly(session_features)

      if anomaly_score <= self.threshold:
        self.baseline_sessions.append(session_features)
      
        if self.sessions % 5 == 0:
          self.train_baseline()

      return anomaly_score


  def train_baseline(self):
    if self.sessions < 5:
      print("not enough sessions to calculate baseline.")
      return 
    
    self.model.train()
    losses = []

    X = torch.FloatTensor(list(self.baseline_sessions))

    for epoch in range(100):
      output = self.model(X)
      loss = nn.MSELoss()(output, X)
      
      self.optimizer.zero_grad()
      loss.backward()
      self.optimizer.step()

      losses.append(loss.item())

      if epoch % 20 == 0:
        print(f'epoch: {epoch} | avg loss: {sum(losses) / len(losses)} ')


    self.model.eval()
    with torch.no_grad():
      errors = []
      for session in self.baseline_sessions:
        X_test = torch.FloatTensor(session).unsqueeze(0)
        output = self.model(X_test)
        error = nn.MSELoss()(output, X_test).item()
        errors.append(error)
    
    mean_error = np.mean(errors)
    std_error = np.std(errors)

    self.threshold = mean_error + 2 * std_error
    self.is_trained = True

  def detect_anomaly(self, session_features):
    if not self.is_trained:
      print("not trained")
      return 0.0
    
    anomaly_score = 0.0

    self.model.eval()
    X = torch.FloatTensor(session_features).unsqueeze(0)
    with torch.no_grad():
      output = self.model(X)
      error = nn.MSELoss()(output, X).item()
    
    if self.threshold > 0.0:
      anomaly_score = min(error / self.threshold, 1.0)
    
    return anomaly_score


