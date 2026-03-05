import os
import numpy as np
import cv2
import keras
from keras.models import load_model, Sequential
from keras import layers

# ── Configuración ──────────────────────────────────────────
base_dir    = os.path.dirname(os.path.abspath(__file__))
MODEL_PATH  = os.path.join(base_dir, "mnist_model.h5")
BUFFER_SIZE = 20       # muestras antes de reentrenar
AUGMENT_FACTOR = 40    # variaciones por cada muestra tuya
EPOCHS      = 15       # épocas de fine-tuning
BATCH_SIZE  = 32       # batch pequeño para pocos datos
MNIST_PER_DIGIT = 800  # muestras de MNIST para balancear

# ── Cargar modelo ──────────────────────────────────────────
try:
    print(f"Cargando modelo desde: {MODEL_PATH}")
    model = load_model(MODEL_PATH)
    print("✅ Modelo cargado correctamente")
except Exception as e:
    print(f"⚠ No se pudo cargar el modelo: {e}")
    print("Creando modelo nuevo...")
    model = Sequential([
        layers.Input(shape=(28, 28, 1)),
        layers.Conv2D(32, kernel_size=(3, 3), activation="relu"),
        layers.MaxPooling2D(pool_size=(2, 2)),
        layers.Conv2D(64, kernel_size=(3, 3), activation="relu"),
        layers.MaxPooling2D(pool_size=(2, 2)),
        layers.Flatten(),
        layers.Dropout(0.5),
        layers.Dense(10, activation="softmax")
    ])
    print("✅ Modelo nuevo creado")

# ── IMPORTANTE: NO congelar capas ─────────────────────────
# Congelar capas impedía aprender. Dejamos todo entrenable
# pero con learning rate muy bajo para no olvidar los otros dígitos
for layer in model.layers:
    layer.trainable = True

model.compile(
    loss="sparse_categorical_crossentropy",
    optimizer=keras.optimizers.Adam(learning_rate=0.0002),
    metrics=["accuracy"]
)

buffer_images = []
buffer_labels = []


# ── Augmentación ───────────────────────────────────────────
def augment(img_28x28: np.ndarray) -> list:
    """Genera AUGMENT_FACTOR variaciones de una imagen 28x28 gris."""
    variants = []
    h, w = img_28x28.shape

    for _ in range(AUGMENT_FACTOR):
        aug = img_28x28.copy()

        # Rotación ±18°
        angle = np.random.uniform(-18, 18)
        M     = cv2.getRotationMatrix2D((w/2, h/2), angle, 1.0)
        aug   = cv2.warpAffine(aug, M, (w, h))

        # Traslación ±3px
        tx, ty = np.random.randint(-3, 4), np.random.randint(-3, 4)
        T      = np.float32([[1, 0, tx], [0, 1, ty]])
        aug    = cv2.warpAffine(aug, T, (w, h))

        # Escala aleatoria 0.85–1.1
        scale  = np.random.uniform(0.85, 1.1)
        nw, nh = int(w * scale), int(h * scale)
        scaled = cv2.resize(aug, (nw, nh))
        result = np.zeros((h, w), dtype=np.uint8)
        ox = max(0, (nw - w) // 2); oy = max(0, (nh - h) // 2)
        cx = max(0, (w - nw) // 2); cy = max(0, (h - nh) // 2)
        sw = min(nw - ox, w - cx);  sh = min(nh - oy, h - cy)
        result[cy:cy+sh, cx:cx+sw] = scaled[oy:oy+sh, ox:ox+sw]
        aug = result

        # Ruido gaussiano leve
        noise = np.random.normal(0, 10, aug.shape).astype("float32")
        aug   = np.clip(aug.astype("float32") + noise, 0, 255).astype("uint8")

        variants.append(aug)

    return variants


def preprocess(img_bgr: np.ndarray) -> np.ndarray:
    """Convierte imagen BGR del canvas a tensor (28,28) normalizado."""
    gray = cv2.cvtColor(img_bgr, cv2.COLOR_BGR2GRAY)

    # Recortar al bounding box del dígito
    _, binary   = cv2.threshold(gray, 50, 255, cv2.THRESH_BINARY)
    contours, _ = cv2.findContours(binary, cv2.RETR_EXTERNAL,
                                   cv2.CHAIN_APPROX_SIMPLE)
    contours = [c for c in contours if cv2.contourArea(c) > 30]

    if contours:
        x, y, w, h = cv2.boundingRect(np.vstack(contours))
        pad = int(max(w, h) * 0.25)
        x   = max(0, x - pad);  y = max(0, y - pad)
        w   = min(gray.shape[1] - x, w + 2*pad)
        h   = min(gray.shape[0] - y, h + 2*pad)
        gray = gray[y:y+h, x:x+w]

        # Centrar en cuadrado
        side   = max(w, h)
        square = np.zeros((side, side), dtype=np.uint8)
        ox, oy = (side - w) // 2, (side - h) // 2
        square[oy:oy+h, ox:ox+w] = gray
        gray = square

    resized = cv2.resize(gray, (28, 28), interpolation=cv2.INTER_AREA)
    return resized  # uint8, shape (28,28)


def add_sample(canvas_image: np.ndarray, label: int):
    """Agrega una muestra al buffer y reentrena cuando se llena."""
    global buffer_images, buffer_labels

    img = preprocess(canvas_image)
    buffer_images.append(img)
    buffer_labels.append(label)

    print(f"✔ Muestra guardada para dígito '{label}'  "
          f"({len(buffer_images)}/{BUFFER_SIZE})")

    if len(buffer_images) >= BUFFER_SIZE:
        retrain()


def retrain():
    """Fine-tuning combinando buffer propio + augmentación + MNIST."""
    global buffer_images, buffer_labels

    print("\n🔄 Preparando datos de entrenamiento...")

    # 1. Aumentar muestras propias
    X_aug, y_aug = [], []
    for img, lbl in zip(buffer_images, buffer_labels):
        variants = augment(img)
        X_aug.extend(variants)
        y_aug.extend([lbl] * len(variants))

    # Incluir originales también
    X_aug.extend(buffer_images)
    y_aug.extend(buffer_labels)

    X_aug = np.array(X_aug, dtype="float32") / 255.0
    y_aug = np.array(y_aug, dtype="int32")
    print(f"   Muestras propias (con aumento): {len(X_aug)}")

    # 2. Añadir muestras de MNIST para no olvidar otros dígitos
    print("   Cargando MNIST para balancear...")
    (x_mnist, y_mnist), _ = keras.datasets.mnist.load_data()
    x_mnist = x_mnist.astype("float32") / 255.0

    digits_in_buffer = list(set(buffer_labels))
    X_m, y_m = [], []
    for d in range(10):
        mask = y_mnist == d
        # Más muestras MNIST para los dígitos que estamos entrenando
        n = MNIST_PER_DIGIT * 2 if d in digits_in_buffer else MNIST_PER_DIGIT
        X_m.append(x_mnist[mask][:n])
        y_m.append(y_mnist[mask][:n])

    X_m = np.concatenate(X_m)
    y_m = np.concatenate(y_m).astype("int32")
    print(f"   Muestras de MNIST: {len(X_m)}")

    # 3. Combinar y mezclar
    X_combined = np.concatenate([X_aug.reshape(-1, 28, 28), X_m])
    y_combined = np.concatenate([y_aug, y_m])
    X_combined = np.expand_dims(X_combined, -1)

    idx        = np.random.permutation(len(X_combined))
    X_combined = X_combined[idx]
    y_combined = y_combined[idx]

    print(f"   Dataset total: {len(X_combined)} muestras")
    print(f"\n🔄 Reentrenando ({EPOCHS} épocas)...\n")

    model.fit(
        X_combined, y_combined,
        epochs=EPOCHS,
        batch_size=BATCH_SIZE,
        validation_split=0.1,
        verbose=1,
    )

    # 4. Evaluar en dígitos objetivo
    print("\n📊 Precisión en dígitos entrenados:")
    _, (x_test, y_test) = keras.datasets.mnist.load_data()
    x_test = x_test.astype("float32") / 255.0
    x_test = np.expand_dims(x_test, -1)

    for d in digits_in_buffer:
        mask  = y_test == d
        preds = np.argmax(model.predict(x_test[mask], verbose=0), axis=1)
        acc   = np.mean(preds == y_test[mask]) * 100
        emoji = "✅" if acc >= 90 else "⚠️"
        print(f"   {emoji} Dígito '{d}': {acc:.1f}%")

    # 5. Guardar
    model.save(MODEL_PATH)
    print(f"\n✅ Modelo actualizado guardado en: {MODEL_PATH}\n")

    # Limpiar buffer
    buffer_images.clear()
    buffer_labels.clear()