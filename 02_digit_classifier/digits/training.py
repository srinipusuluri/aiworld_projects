"""One training routine shared by every Keras model."""
import time

import keras


def fit(build, data, epochs=12, batch=128, seed=42, verbose=0):
    """Build and train a model. Returns (model, history, seconds)."""
    keras.utils.set_random_seed(seed)  # same start every run
    model = build()
    stop = keras.callbacks.EarlyStopping(
        monitor="val_loss", patience=3, restore_best_weights=True)
    began = time.time()
    run = model.fit(*data["train"], validation_data=data["val"],
                    epochs=epochs, batch_size=batch, callbacks=[stop],
                    verbose=verbose)
    return model, run.history, time.time() - began


def score(model, pair):
    """Accuracy on a pair (images, labels)."""
    loss, accuracy = model.evaluate(*pair, batch_size=512, verbose=0)
    return float(accuracy)
