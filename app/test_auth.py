import streamlit as st
import yaml
import streamlit_authenticator as stauth

with open('config.yaml') as file:
    config = yaml.safe_load(file)

authenticator = stauth.Authenticate(
    config['credentials'],
    config['cookie']['name'],
    config['cookie']['key'],
    config['cookie']['expiry_days']
)

is_authenticated = authenticator.login(location="main")

if is_authenticated:
    st.success(f"Welcome {authenticator.username}!")
    authenticator.logout("Logout", "sidebar")
else:
    st.warning("Please enter your username and password")