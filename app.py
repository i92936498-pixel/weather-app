import streamlit as st
import requests
from streamlit_js_eval import get_geolocation

# 1. API 키 설정 (보안 규칙 준수)
API_KEY = st.secrets["WEATHER_API_KEY"]
BASE_URL = "http://api.weatherapi.com/v1/forecast.json"

st.set_page_config(page_title="Global Weather Dash", page_icon="🌤️")

# CSS 스타일링 (가시성 확보)
st.markdown("""
    <style>
    .status-box { font-size: 20px; font-weight: bold; padding: 25px; border-radius: 15px; text-align: center; margin-bottom: 20px; border: 1px solid #ddd; }
    .guide-box { padding: 15px; border-radius: 10px; margin-top: 10px; border-left: 5px solid #ff4b4b; background-color: #f0f2f6; min-height: 80px; color: #333; }
    /* 버튼 위치와 텍스트 강조 */
    .stButton>button { width: 100%; border-radius: 10px; height: 3em; background-color: #FF4B4B; color: white; }
    </style>
    """, unsafe_allow_html=True)

st.title("🌍 글로벌 날씨 & 피부 수호자")

# [위치 설정 로직]
col1, col2 = st.columns([2, 1])

with col1:
    # 텍스트 입력 시 엔터를 누르면 즉시 반영됩니다.
    city_input = st.text_input("도시 이름을 영어로 입력 (예: London)", key="city_q")

with col2:
    st.write("📍 실시간 위치 사용")
    # label 인자 오류 해결: 인자 없이 호출
    # 이 함수는 실행 시 브라우저에 "Get location" 버튼을 직접 생성합니다.
    loc_data = get_geolocation()

# [우선순위 로직]
# 1. 도시 입력값이 있으면 무조건 우선
# 2. 도시 입력이 없고 GPS 데이터가 있으면 GPS 사용
# 3. 둘 다 없으면 기본값 서울
final_query = "Seoul"
if city_input.strip():
    final_query = city_input
elif loc_data:
    final_query = f"{loc_data['coords']['latitude']},{loc_data['coords']['longitude']}"

# [API 데이터 호출]
params = {
    "key": API_KEY,
    "q": final_query,
    "days": 1,
    "aqi": "yes",
    "alerts": "no"
}

try:
    # API 요청
    res = requests.get(BASE_URL, params=params).json()
    
    if "error" in res:
        st.warning(f"'{final_query}' 지역 정보를 찾을 수 없습니다.")
    else:
        curr = res['current']
        loc = res['location']
        uv = curr['uv']
        pm10 = curr['air_quality'].get('pm10', 0)
        cond_text = curr['condition']['text']
        temp = curr['temp_c']

        # [이모지 및 색상 판별 로직]
        emoji = "🌡️"
        bg_color = "#F5F5F5"
        
        c_lower = cond_text.lower()
        if any(word in c_lower for word in ["sunny", "clear"]):
            emoji = "☀️"; bg_color = "#FFEB3B"
        elif any(word in c_lower for word in ["cloud", "overcast", "mist", "fog"]):
            emoji = "☁️"; bg_color = "#CFD8DC"
        elif any(word in c_lower for word in ["rain", "drizzle", "patchy", "shower"]):
            emoji = "☔"; bg_color = "#90CAF9"
        elif "snow" in c_lower:
            emoji = "☃️"; bg_color = "#E1F5FE"

        # 메인 날씨 카드
        st.markdown(f"""
            <div class="status-box" style="background-color: {bg_color}; color: #333;">
                <h2 style="margin:0;">{loc['name']}, {loc['country']}</h2>
                <h1 style="font-size: 70px; margin:10px 0;">{emoji} {temp}°C</h1>
                <p style="font-size: 22px; margin:0;">{cond_text}</p>
            </div>
            """, unsafe_allow_html=True)

        # 피부 수호자 가이드
        st.subheader("🧴 오늘의 피부 수호자 가이드")
        g1, g2 = st.columns(2)
        
        with g1:
            uv_msg = "✅ 낮음: 안심하세요" if uv < 3 else "🕶️ 보통: 선글라스 권장" if uv < 6 else "🧴 높음: 선크림 필수!"
            st.markdown(f'<div class="guide-box"><b>자외선 지수: {uv}</b><br>{uv_msg}</div>', unsafe_allow_html=True)
        with g2:
            aqi_msg = "🌿 좋음: 환기 추천" if pm10 < 30 else "👌 보통: 활동 가능" if pm10 < 80 else "😷 나쁨: 마스크 착용"
            st.markdown(f'<div class="guide-box"><b>미세먼지: {round(pm10, 1)}</b><br>{aqi_msg}</div>', unsafe_allow_html=True)

        # 상세 지표
        st.write("")
        m1, m2, m3 = st.columns(3)
        m1.metric("습도 💧", f"{curr['humidity']}%")
        m2.metric("체감 🌡️", f"{curr['feelslike_c']}°C")
        m3.metric("바람 💨", f"{curr['wind_kph']}km/h")

except Exception as e:
    st.error("기상 데이터를 불러오는 중 예상치 못한 오류가 발생했습니다.")