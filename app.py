import streamlit as st
import pandas as pd
import plotly.express as px

# 페이지 설정
st.set_page_config(page_title="Single-cell QC Viewer", layout="wide")

# 제목
st.title("🧬 Single-cell QC 데이터 시각화")
st.markdown("""
**사용법:**
1. 엑셀 파일(.xlsx)을 업로드하세요.
2. 아래 선택창에서 보고 싶은 QC 항목(Metric)을 고르세요.
""")

# 1. 파일 업로드
uploaded_file = st.file_uploader("여기에 엑셀 파일을 드래그하세요", type=['xlsx', 'csv'])

if uploaded_file is not None:
    # 2. 데이터 읽기
    try:
        if uploaded_file.name.endswith('.csv'):
            df = pd.read_csv(uploaded_file)
        else:
            df = pd.read_excel(uploaded_file)

        with st.expander("데이터 원본 표 확인하기"):
            st.dataframe(df)

        # 3. 데이터 전처리
        df.set_index(df.columns[0], inplace=True)
        metrics_list = df.index.tolist()

        st.divider()

        # 4. 사용자 선택
        selected_metric = st.selectbox(
            "📊 분석할 항목을 선택하세요", 
            options=metrics_list
        )

        # 5. 데이터 추출 및 변환
        row_data = df.loc[selected_metric]
        plot_df = pd.DataFrame({
            'Sample': row_data.index,
            'Value': row_data.values
        })

        def clean_number(x):
            if isinstance(x, str):
                x = x.replace(',', '')
                if '%' in x:
                    return float(x.replace('%', ''))
            return float(x)

        plot_df['Value'] = plot_df['Value'].apply(clean_number)

        # 6. 그래프 그리기
        fig = px.bar(
            plot_df, 
            x='Sample', y='Value', 
            color='Value', text='Value',
            title=f"📈 {selected_metric} 비교",
            color_continuous_scale='Bluered'
        )
        fig.update_traces(texttemplate='%{text:.3s}', textposition='outside')
        fig.update_layout(height=600)

        st.plotly_chart(fig, use_container_width=True)

    except Exception as e:
        st.error(f"오류가 발생했습니다: {e}")
