import streamlit as st
from pathlib import Path

st.title("Media")

st.header("Image")

# 서버의 이미지 
# - 실행 위치와 상관없이 앱 파일 옆의 cat.jpg 찾기
st.image(Path(__file__).parent / "cat.jpg", caption="냥냥냥냥냥")

# 웹 이미지
if st.checkbox("외부 URL 이미지 표시"):
    st.image("https://mblogthumb-phinf.pstatic.net/MjAyMDA4MTZfMjU2/MDAxNTk3NTUwMzE0MDAx.7hrXWUQ4IdWKN8LXtF2cG1_nTiBIXvHGlSovbF4PTN0g.GZH6D2yelRlu2L6Yt7VGcA1UtGJshZ9txO8llp682SUg.JPEG.amoayhwh/capybara01.jpg?type=w800")


if st.checkbox("외부 URL 이미지 표시"):
    st.image("https://share.google/qaTs3JwYzq4ayt6eg")



    