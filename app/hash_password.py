import streamlit as st
import streamlit_authenticator as stauth

# Ask for password input
password = st.text_input("Enter password to hash:", type="password")

if password:
    hashed = stauth.Hasher().hash(password)
    st.write("Hashed password:")
    st.code(hashed)