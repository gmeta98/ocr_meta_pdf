"""Password-protect a PDF or remove its password."""
from __future__ import annotations

import fitz
import streamlit as st

from utils import page_header

page_header("Encrypt / Decrypt", icon="🔐")
st.write("Add or remove a password on a PDF.")

mode = st.radio("Mode", options=("Encrypt", "Decrypt"), horizontal=True)

uploaded = st.file_uploader("Upload a PDF", type=["pdf"])
if uploaded is None:
    st.info("Upload a PDF.")
    st.stop()

pdf_bytes = uploaded.read()

if mode == "Encrypt":
    c1, c2 = st.columns(2)
    with c1:
        user_pw = st.text_input("User password (required to open)", type="password")
    with c2:
        owner_pw = st.text_input(
            "Owner password (optional, full access)", type="password"
        )

    st.caption(
        "User password = required to open. Owner password = required to change "
        "permissions or remove the password. If you leave the owner password blank, "
        "the user password is used for both."
    )

    if st.button("🔐 Encrypt", type="primary", disabled=not user_pw):
        with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
            if doc.needs_pass:
                st.error("This PDF is already encrypted. Decrypt it first.")
                st.stop()
            data = doc.tobytes(
                encryption=fitz.PDF_ENCRYPT_AES_256,
                user_pw=user_pw,
                owner_pw=owner_pw or user_pw,
            )
        st.success("Encrypted.")
        st.download_button(
            "⬇️ Download encrypted PDF",
            data=data,
            file_name="encrypted.pdf",
            mime="application/pdf",
            type="primary",
        )

else:  # Decrypt
    password = st.text_input("Current password", type="password")
    if st.button("🔓 Decrypt", type="primary", disabled=not password):
        with fitz.open(stream=pdf_bytes, filetype="pdf") as doc:
            if not doc.needs_pass:
                st.warning("This PDF isn't encrypted — nothing to decrypt.")
                st.stop()
            if not doc.authenticate(password):
                st.error("Wrong password.")
                st.stop()
            data = doc.tobytes(encryption=fitz.PDF_ENCRYPT_NONE)
        st.success("Decrypted.")
        st.download_button(
            "⬇️ Download decrypted PDF",
            data=data,
            file_name="decrypted.pdf",
            mime="application/pdf",
            type="primary",
        )
