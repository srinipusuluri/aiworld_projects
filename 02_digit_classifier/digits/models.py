"""Four Keras models, from the simplest to the strongest."""
import keras
from keras import layers


def _finish(model, rate):
    model.compile(optimizer=keras.optimizers.Adam(rate),
                  loss="sparse_categorical_crossentropy",
                  metrics=["accuracy"])
    return model


def linear(rate=0.001):
    """No hidden layer: one weight picture per digit."""
    return _finish(keras.Sequential([
        keras.Input((28, 28)),
        layers.Flatten(),
        layers.Dense(10, activation="softmax")], name="linear"), rate)


def mlp(hidden=128, dropout=0.2, rate=0.001):
    """Multi-layer perceptron: one hidden layer."""
    return _finish(keras.Sequential([
        keras.Input((28, 28)),
        layers.Flatten(),
        layers.Dense(hidden, activation="relu"),
        layers.Dropout(dropout),
        layers.Dense(10, activation="softmax")], name="mlp"), rate)


def augmentation():
    """Randomly nudge, turn and resize digits while training."""
    return [layers.RandomTranslation(0.1, 0.1, fill_mode="constant"),
            layers.RandomRotation(0.04, fill_mode="constant"),  # +-14 degrees
            layers.RandomZoom(0.1, fill_mode="constant")]


def cnn(augment=False, rate=0.001):
    """Convolutional network: looks for small shapes anywhere."""
    return _finish(keras.Sequential([
        keras.Input((28, 28)),
        layers.Reshape((28, 28, 1)),
        *(augmentation() if augment else []),
        layers.Conv2D(32, 3, activation="relu"),
        layers.MaxPooling2D(),
        layers.Conv2D(64, 3, activation="relu"),
        layers.MaxPooling2D(),
        layers.Flatten(),
        layers.Dropout(0.4),
        layers.Dense(64, activation="relu"),
        layers.Dense(10, activation="softmax")],
        name="cnn_augmented" if augment else "cnn"), rate)
