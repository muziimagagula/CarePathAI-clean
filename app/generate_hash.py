import streamlit_authenticator as stauth
import yaml

# Define your users with plaintext passwords
credentials = {
    "usernames": {
        "admin": {
            "name": "Admin User",
            "password": "admin123"
        },
        "user1": {
            "name": "User One",
            "password": "pass123"
        }
    }
}

# Hash passwords in the credentials dictionary
hashed_credentials = stauth.Hasher.hash_passwords(credentials)

# Save hashed credentials to a YAML file for your app to read
with open('hashed_credentials.yaml', 'w') as file:
    yaml.dump(hashed_credentials, file)

print("Hashed credentials saved to 'hashed_credentials.yaml'")