import os

# --- DLL & BACKEND FIXES FOR WINDOWS/PYTHON 3.12 ---
# Manually adding the torch lib folder to DLL search path to resolve WinError 1114
torch_lib_path = r"C:\blaze\ .venv\Lib\site-packages\torch\lib"
if os.path.exists(torch_lib_path):
    os.add_dll_directory(torch_lib_path)

# Set backend to torch as requested
os.environ["KERAS_BACKEND"] = "torch"

import numpy as np
import keras
from keras import layers

# In Keras 3, ImageDataGenerator is deprecated. 
# We use image_dataset_from_directory for better performance and Python 3.12 compatibility.

print(f"Keras version: {keras.__version__}")
print(f"Backend: {keras.backend.backend()}")

# Path configuration
base_dir = r"archive\split_ttv_dataset_type_of_plants"
train_dir = os.path.join(base_dir, "Train_Set_Folder")
validation_dir = os.path.join(base_dir, "Validation_Set_Folder")

IMG_SIZE = (224, 224)
BATCH_SIZE = 32

# Load datasets using the modern Keras 3 utility
train_ds = keras.utils.image_dataset_from_directory(
    train_dir,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="categorical",
    shuffle=True
)

val_ds = keras.utils.image_dataset_from_directory(
    validation_dir,
    image_size=IMG_SIZE,
    batch_size=BATCH_SIZE,
    label_mode="categorical",
    shuffle=False
)

# Get class names
class_names = train_ds.class_names
num_classes = len(class_names)
print(f"Detected Classes: {class_names}")

# Data Augmentation Layer (Modern replacement for ImageDataGenerator)
data_augmentation = keras.Sequential([
    layers.RandomFlip("horizontal"),
    layers.RandomRotation(0.2),
    layers.RandomZoom(0.2),
    layers.RandomTranslation(0.2, 0.2),
])

# Building the Model
base_model = keras.applications.MobileNetV2(
    input_shape=(224, 224, 3),
    include_top=False,
    weights="imagenet",
)
base_model.trainable = False

model = keras.Sequential([
    layers.Input(shape=(224, 224, 3)),
    layers.Rescaling(1./255), # Normalize pixels to [0, 1]
    data_augmentation,
    base_model,
    layers.GlobalAveragePooling2D(),
    layers.Dense(512, activation="relu"),
    layers.Dropout(0.5),
    layers.Dense(num_classes, activation="softmax"),
])

model.compile(
    optimizer=keras.optimizers.Adam(learning_rate=0.001),
    loss="categorical_crossentropy",
    metrics=["accuracy"],
)

model.summary()

# Training
print("Starting training...")
model.fit(
    train_ds,
    epochs=10,
    validation_data=val_ds,
)

# Save the model
model.save("plant_disease_model.keras")
print("Model training complete and saved as 'plant_disease_model.keras'")
