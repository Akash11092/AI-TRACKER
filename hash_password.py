import hashlib

password = "q4Ts82Y-7tKTrX-"
hashed = hashlib.sha256(password.encode()).hexdigest()
print("Hashed password:", hashed)
