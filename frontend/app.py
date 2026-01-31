from __future__ import annotations

import os
import requests
import streamlit as st

API_BASE_URL = os.getenv("API_BASE_URL", "http://localhost:8000")

st.set_page_config(page_title="Stushare (Python)", layout="centered")

def api_headers():
    token = st.session_state.get("token")
    return {"Authorization": f"Bearer {token}"} if token else {}

def login():
    st.subheader("Login (demo)")
    with st.form("login_form"):
        email = st.text_input("Email", placeholder="you@brown.edu")
        name = st.text_input("Name (optional)")
        submit = st.form_submit_button("Login")

    if submit:
        r = requests.post(f"{API_BASE_URL}/auth/login", json={"email": email, "name": name}, timeout=15)
        r.raise_for_status()
        st.session_state.token = r.json()["access_token"]
        st.success("Logged in.")
        st.rerun()

def feed():
    st.subheader("Feed")
    col1, col2 = st.columns([2, 1])
    with col1:
        q = st.text_input("Search", placeholder="desk, lamp, textbook…")
    with col2:
        category = st.selectbox("Category", ["", "Furniture", "Electronics", "Clothing", "Books", "Other"])

    params = {"limit": 50}
    if q:
        params["q"] = q
    if category:
        params["category"] = category

    r = requests.get(f"{API_BASE_URL}/listings", params=params, timeout=15)
    r.raise_for_status()
    listings = r.json()

    if not listings:
        st.info("No listings yet.")
        return

    for item in listings:
        with st.container(border=True):
            st.markdown(f"### {item['title']}")
            st.caption(f"${item['price_cents']/100:.2f} • {item['category']} • {item['condition']}")
            if item.get("image_url"):
                st.image(item["image_url"])
            if item.get("description"):
                st.write(item["description"])

            if st.button("⭐ Favorite / Unfavorite", key=f"fav_{item['id']}"):
                rr = requests.post(f"{API_BASE_URL}/listings/{item['id']}/favorite", headers=api_headers(), timeout=15)
                if rr.status_code == 200:
                    st.toast("Toggled favorite")
                else:
                    st.error(rr.text)

def post_listing():
    st.subheader("Post a listing")
    with st.form("post"):
        title = st.text_input("Title")
        desc = st.text_area("Description")
        price = st.number_input("Price (USD)", min_value=0.0, step=1.0, format="%.2f")
        category = st.selectbox("Category", ["Furniture", "Electronics", "Clothing", "Books", "Other"])
        condition = st.selectbox("Condition", ["new", "like new", "good", "fair"])
        image_url = st.text_input("Image URL (optional)", placeholder="Paste an S3 public URL or any image URL")
        submit = st.form_submit_button("Publish")

    if submit:
        payload = {
            "title": title,
            "description": desc,
            "price_cents": int(round(price * 100)),
            "category": category,
            "condition": condition,
            "image_url": image_url or None,
        }
        r = requests.post(f"{API_BASE_URL}/listings", json=payload, headers=api_headers(), timeout=15)
        if r.status_code == 200:
            st.success("Posted.")
            st.rerun()
        else:
            st.error(r.text)

def messages():
    st.subheader("Messages (scaffold)")
    st.info("The API endpoints exist, but the UI is intentionally minimal for hackathon speed.")

def main():
    st.title("Stushare (Python)")
    st.caption(f"API: {API_BASE_URL}")

    if "token" not in st.session_state:
        st.session_state.token = None

    with st.sidebar:
        page = st.radio("Navigate", ["Feed", "Post", "Messages", "Login/Logout"])
        st.divider()
        if st.session_state.token:
            st.success("Logged in")
            if st.button("Logout"):
                st.session_state.token = None
                st.rerun()
        else:
            st.warning("Not logged in")

    if page == "Feed":
        feed()
    elif page == "Post":
        if not st.session_state.token:
            st.info("Login first to post.")
            login()
        else:
            post_listing()
    elif page == "Messages":
        if not st.session_state.token:
            st.info("Login first.")
            login()
        else:
            messages()
    else:
        if st.session_state.token:
            st.write("You’re logged in. Use Logout in the sidebar.")
        else:
            login()

if __name__ == "__main__":
    main()
