"""
Script para crear y entrenar el modelo MNIST
Ejecuta este script UNA VEZ antes de usar el reconocedor
"""

import keras
from keras import layers
import numpy as np

print("Cargando dataset MNIST...")
(x_train, y_train), (x_test, y_test) = keras.datasets.mnist.load_data()

# Preprocesar datos
x_train = x_train.astype("float32") / 255.0
x_test = x_test.astype("float32") / 255.0

# Añadir dimensión de canal
x_train = np.expand_dims(x_train, -1)
x_test = np.expand_dims(x_test, -1)

print(f"Forma de entrenamiento: {x_train.shape}")
print(f"Forma de prueba: {x_test.shape}")

# Crear modelo
print("\nCreando modelo...")
model = keras.Sequential([
    layers.Input(shape=(28, 28, 1)),
    layers.Conv2D(32, kernel_size=(3, 3), activation="relu"),
    layers.MaxPooling2D(pool_size=(2, 2)),
    layers.Conv2D(64, kernel_size=(3, 3), activation="relu"),
    layers.MaxPooling2D(pool_size=(2, 2)),
    layers.Flatten(),
    layers.Dropout(0.5),
    layers.Dense(10, activation="softmax")
])

# Compilar modelo
model.compile(
    loss="sparse_categorical_crossentropy",
    optimizer="adam",
    metrics=["accuracy"]
)

print("\nResumen del modelo:")
model.summary()

# Entrenar modelo
print("\nEntrenando modelo (esto puede tomar unos minutos)...")
history = model.fit(
    x_train, y_train,
    batch_size=128,
    epochs=5,
    validation_split=0.1,
    verbose=1
)

# Evaluar modelo
print("\nEvaluando modelo...")
score = model.evaluate(x_test, y_test, verbose=0)
print(f"Pérdida en test: {score[0]:.4f}")
print(f"Precisión en test: {score[1]*100:.2f}%")

# Guardar modelo
print("\nGuardando modelo...")
model.save("mnist_model.h5")
print("✓ Modelo guardado como 'mnist_model.h5'")
print("\n¡Listo! Ahora puedes ejecutar el reconocedor de dígitos.")