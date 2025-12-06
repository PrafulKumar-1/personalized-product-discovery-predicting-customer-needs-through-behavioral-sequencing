import pandas as pd
import numpy as np
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder
from tensorflow.keras.models import Sequential
from tensorflow.keras.layers import Embedding, LSTM, Dense
from tensorflow.keras.preprocessing.sequence import pad_sequences

# Generate synthetic data
data = {
    'customer_id': [1, 1, 1, 2, 2, 3, 3, 3, 3, 4, 4, 4],
    'product_id': ['A', 'B', 'C', 'B', 'D', 'E', 'F', 'G', 'E', 'H', 'I', 'J'],
    'event_type': ['browse', 'browse', 'purchase', 'browse', 'purchase', 'browse', 'browse', 'browse', 'purchase', 'browse', 'browse', 'purchase']
}
df = pd.DataFrame(data)

# Preprocessing
# 1. Encode categorical features
le_customer = LabelEncoder()
df['customer_id'] = le_customer.fit_transform(df['customer_id'])
le_product = LabelEncoder()
df['product_id'] = le_product.fit_transform(df['product_id'])
le_event = LabelEncoder()
df['event_type'] = le_event.fit_transform(df['event_type']) # browse=0, purchase=1

# 2. Create sequences of product interactions for each customer
sequences = df.groupby('customer_id')['product_id'].apply(list).tolist()

# 3. Pad sequences to have the same length
max_length = max(len(seq) for seq in sequences)
padded_sequences = pad_sequences(sequences, maxlen=max_length, padding='post')

# 4. Prepare training data: Input sequences and target products (next product in sequence)
X = padded_sequences[:, :-1]
y = padded_sequences[:, 1:]

# 5. Split data into training and testing sets
X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42)

# Model Building (LSTM)
embedding_dim = 5
lstm_units = 10
vocab_size = len(le_product.classes_)

model = Sequential()
model.add(Embedding(input_dim=vocab_size, output_dim=embedding_dim, input_length=max_length-1))
model.add(LSTM(lstm_units))
model.add(Dense(vocab_size, activation='softmax')) # Predict probability for each product

model.compile(optimizer='adam', loss='sparse_categorical_crossentropy', metrics=['accuracy'])

# Train the model
model.fit(X_train, y_train, epochs=10, verbose=0)

# Prediction (for a single customer)
customer_id = 0 # Example customer
customer_sequence = padded_sequences[customer_id, :-1].reshape(1, -1) # Reshape for single sample

predictions = model.predict(customer_sequence)
predicted_product_index = np.argmax(predictions, axis=-1) # Get the index of the most probable product

# Convert back to original product ID
predicted_product = le_product.inverse_transform(predicted_product_index.flatten())

# Print the recommendation
print(f"Recommended product for customer {le_customer.inverse_transform([customer_id])[0]}: {predicted_product[0]}")