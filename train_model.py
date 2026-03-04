"""
Cancer vs Cyst - CNN Model Training Script
Uses MobileNetV2 transfer learning.
If no real dataset is available, generates a demo model with synthetic data
so the full application works end-to-end immediately.
"""

import os
import numpy as np
import tensorflow as tf
from tensorflow.keras.applications import MobileNetV2
from tensorflow.keras.layers import Dense, GlobalAveragePooling2D, Dropout, BatchNormalization
from tensorflow.keras.models import Model
from tensorflow.keras.optimizers import Adam

IMG_SIZE = 224
BATCH_SIZE = 16
EPOCHS = 5
NUM_CLASSES = 2
CLASSES = ["Cancer", "Cyst"]

def build_model():
    """Build CNN model based on MobileNetV2 transfer learning."""
    base_model = MobileNetV2(
        weights="imagenet",
        include_top=False,
        input_shape=(IMG_SIZE, IMG_SIZE, 3)
    )
    base_model.trainable = False  # Freeze base layers

    x = base_model.output
    x = GlobalAveragePooling2D()(x)
    x = BatchNormalization()(x)
    x = Dense(256, activation="relu")(x)
    x = Dropout(0.4)(x)
    x = Dense(128, activation="relu")(x)
    x = Dropout(0.3)(x)
    outputs = Dense(NUM_CLASSES, activation="softmax")(x)

    model = Model(inputs=base_model.input, outputs=outputs)
    model.compile(
        optimizer=Adam(learning_rate=1e-4),
        loss="sparse_categorical_crossentropy",
        metrics=["accuracy"]
    )
    return model


def generate_demo_model():
    """
    If no real dataset exists, train on synthetic random data to produce a
    valid saved model. This ensures the app works end-to-end immediately.
    """
    print("=" * 60)
    print("No real dataset found. Generating demo model with synthetic data.")
    print("For production use, replace with real medical image dataset.")
    print("=" * 60)

    # Generate synthetic training data (random images, random labels)
    num_samples = 200
    X = np.random.random((num_samples, IMG_SIZE, IMG_SIZE, 3)).astype(np.float32)
    y = np.random.randint(0, NUM_CLASSES, num_samples)

    # Split into train/val
    split = int(0.8 * num_samples)
    X_train, X_val = X[:split], X[split:]
    y_train, y_val = y[:split], y[split:]

    model = build_model()

    print("\nTraining demo model...")
    model.fit(
        X_train, y_train,
        validation_data=(X_val, y_val),
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        verbose=1
    )

    save_path = os.path.join(os.path.dirname(__file__), "cancer_model.h5")
    model.save(save_path)
    print(f"\n✅ Demo model saved to: {save_path}")
    return model


def train_from_directory(data_dir):
    """
    Train model from a real dataset directory structured as:
      data_dir/
        Cancer/
          img1.jpg ...
        Cyst/
          img1.jpg ...
    """
    from tensorflow.keras.preprocessing.image import ImageDataGenerator

    datagen = ImageDataGenerator(
        rescale=1.0 / 255,
        rotation_range=20,
        width_shift_range=0.2,
        height_shift_range=0.2,
        horizontal_flip=True,
        zoom_range=0.2,
        validation_split=0.2
    )

    train_gen = datagen.flow_from_directory(
        data_dir,
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode="sparse",
        subset="training"
    )

    val_gen = datagen.flow_from_directory(
        data_dir,
        target_size=(IMG_SIZE, IMG_SIZE),
        batch_size=BATCH_SIZE,
        class_mode="sparse",
        subset="validation"
    )

    model = build_model()

    callbacks = [
        tf.keras.callbacks.EarlyStopping(patience=5, restore_best_weights=True),
        tf.keras.callbacks.ReduceLROnPlateau(factor=0.2, patience=3)
    ]

    model.fit(
        train_gen,
        validation_data=val_gen,
        epochs=20,
        callbacks=callbacks
    )

    save_path = os.path.join(os.path.dirname(__file__), "cancer_model.h5")
    model.save(save_path)
    print(f"\n✅ Model trained and saved to: {save_path}")
    return model


if __name__ == "__main__":
    model_path = os.path.join(os.path.dirname(__file__), "cancer_model.h5")
    if os.path.exists(model_path):
        print(f"✅ Model already exists at {model_path}. Skipping training.")
    else:
        # Check if real data directory exists
        data_dir = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
        if os.path.exists(data_dir):
            print(f"Found dataset at {data_dir}. Training from real data...")
            train_from_directory(data_dir)
        else:
            generate_demo_model()
