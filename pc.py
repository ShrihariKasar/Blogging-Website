from werkzeug.security import generate_password_hash

new_password = "avniblog#321"
hashed_password = generate_password_hash(new_password)
print(hashed_password)

# username-- Avniblog17