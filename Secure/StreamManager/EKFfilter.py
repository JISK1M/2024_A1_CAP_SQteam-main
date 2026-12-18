import numpy as np
# EKF 필터 초기상태 추정값은 value의 약 1/2 로 지정함.
class EKF:
    def __init__(self, Q, R):
        self.F = np.array([[1]])
        self.H = np.array([[1]])
        self.Q = Q
        self.R = R
        self.x = np.array([[125]])  # 초기 상태 추정값
        self.P = np.array([[1]])  # 초기 오차 공분산 행렬

    def predict(self):
        self.x = np.dot(self.F, self.x)
        self.P = np.dot(self.F, np.dot(self.P, self.F.T)) + self.Q

    def update(self, z):
        S = np.dot(self.H, np.dot(self.P, self.H.T)) + self.R
        K = np.dot(np.dot(self.P, self.H.T), np.linalg.inv(S))
        self.x = self.x + np.dot(K, (z - np.dot(self.H, self.x)))
        I = np.eye(self.H.shape[1])
        self.P = np.dot((I - np.dot(K, self.H)), self.P)
