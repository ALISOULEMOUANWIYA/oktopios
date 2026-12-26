"""
native_nn.py — Réseau de neurones / deep learning pour Oktopios (namespace `NN`).

Perceptron multicouche (MLP) entièrement écrit en Python standard : il fonctionne
SANS dépendance (idéal pour apprendre comment un réseau s'entraîne). Si `numpy`
est installé (extra `pip install oktopios[nn]`), il n'est pas requis ici — le
cœur reste volontairement lisible et pédagogique.

    inject NN
    var net = NN.new([2, 4, 1])          // 2 entrées, 1 couche cachée de 4, 1 sortie
    var X = [[0,0],[0,1],[1,0],[1,1]]
    var Y = [[0],[1],[1],[0]]            // XOR
    NN.train(net, X, Y, 4000, 0.5)
    print(NN.predict(net, [1, 0]))       // ~ [0.9...]
"""
import math as _math
import random as _random

from . ast_nodes import OktopiosList as _OktopiosList


def _sigmoid(x):
    # Bornage pour éviter l'overflow de exp sur de grandes valeurs.
    if x < -60:
        return 0.0
    if x > 60:
        return 1.0
    return 1.0 / (1.0 + _math.exp(-x))


class NeuralNet:
    """MLP à activation sigmoïde, entraîné par rétropropagation (perte MSE)."""

    def __init__(self, layers, seed=None):
        self.layers = [int(n) for n in layers]
        if len(self.layers) < 2:
            raise ValueError("NN.new attend au moins [n_entrees, n_sorties]")
        rng = _random.Random(seed)
        self.weights = []   # weights[l][j][k]
        self.biases = []    # biases[l][j]
        for i in range(len(self.layers) - 1):
            n_in, n_out = self.layers[i], self.layers[i + 1]
            # Initialisation façon Xavier.
            limite = _math.sqrt(6.0 / (n_in + n_out))
            self.weights.append(
                [[rng.uniform(-limite, limite) for _ in range(n_in)] for _ in range(n_out)]
            )
            self.biases.append([0.0 for _ in range(n_out)])

    def forward(self, x):
        """Renvoie la liste des activations couche par couche (dont l'entrée)."""
        a = [float(v) for v in x]
        activations = [a]
        for w, b in zip(self.weights, self.biases):
            z = [sum(w[j][k] * a[k] for k in range(len(a))) + b[j] for j in range(len(b))]
            a = [_sigmoid(v) for v in z]
            activations.append(a)
        return activations

    def predict(self, x):
        return self.forward(x)[-1]

    def train_sample(self, x, y, lr):
        acts = self.forward(x)
        y = [float(v) for v in y]
        L = len(self.weights) - 1
        deltas = [None] * len(self.weights)
        out = acts[-1]
        # delta sortie : (a - y) * a * (1 - a)
        deltas[L] = [(out[j] - y[j]) * out[j] * (1 - out[j]) for j in range(len(out))]
        # rétropropagation
        for l in range(L - 1, -1, -1):
            a = acts[l + 1]
            w_next = self.weights[l + 1]
            d_next = deltas[l + 1]
            delta = []
            for j in range(len(a)):
                err = sum(w_next[k][j] * d_next[k] for k in range(len(d_next)))
                delta.append(err * a[j] * (1 - a[j]))
            deltas[l] = delta
        # mise à jour des poids et biais
        for l in range(len(self.weights)):
            a_prev = acts[l]
            for j in range(len(self.weights[l])):
                dj = deltas[l][j]
                row = self.weights[l][j]
                for k in range(len(row)):
                    row[k] -= lr * dj * a_prev[k]
                self.biases[l][j] -= lr * dj

    def loss(self, inputs, targets):
        total = 0.0
        n = 0
        for x, y in zip(inputs, targets):
            out = self.predict(x)
            y = [float(v) for v in y]
            total += sum((out[j] - y[j]) ** 2 for j in range(len(out)))
            n += 1
        return total / n if n else 0.0

    def __repr__(self):
        return f"NeuralNet(couches={self.layers})"

    def __str__(self):
        return self.__repr__()


def _nn_train(net, inputs, targets, epochs=1000, lr=0.5):
    inputs = [list(x) for x in inputs]
    targets = [list(y) for y in targets]
    for _ in range(int(epochs)):
        for x, y in zip(inputs, targets):
            net.train_sample(x, y, float(lr))
    return net.loss(inputs, targets)


NativeNNFuncs = {
    "NN": {
        "new":     lambda layers, seed=None: NeuralNet(list(layers), seed),
        "train":   lambda net, inputs, targets, epochs=1000, lr=0.5:
                       _nn_train(net, inputs, targets, epochs, lr),
        "predict": lambda net, x: _OktopiosList(net.predict(list(x))),
        "loss":    lambda net, inputs, targets:
                       net.loss([list(x) for x in inputs], [list(y) for y in targets]),
        "layers":  lambda net: _OktopiosList(list(net.layers)),
    }
}
