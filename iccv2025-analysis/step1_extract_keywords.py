import pandas as pd
import google.generativeai as genai
import json
import time
import os
from collections import Counter

# -------------------------------------------------------------------
# 1. 설정: 본인의 Google AI Studio API 키를 입력하세요.
# -------------------------------------------------------------------
# (https://aistudio.google.com/app/apikey 에서 API 키를 발급받을 수 있습니다)
# 본인의 API 키로 교체하세요.
api_key = os.getenv("GOOGLE_API_KEY")  # 환경 변수에서 키 불러오기
genai.configure(api_key=api_key)
# 사용할 Gemini 모델 설정
model = genai.GenerativeModel('models/gemini-2.5-flash')
print(f"Gemini 모델({model.model_name}) 초기화 완료.\n")


# -------------------------------------------------------------------
# 2. 분석 파라미터
# -------------------------------------------------------------------
# 한 번에 API로 보낼 논문의 수 (초록 길이에 따라 토큰 제한 발생 시 10~15로 줄이세요)
BATCH_SIZE = 15 

# 분석할 파일 목록 (입력 CSV -> 출력 JSON)
FILES_TO_PROCESS = [
    {"input": "oral.csv", "output": "iccv_oral_keywords.json"},
    {"input": "highlight.csv", "output": "iccv_highlight_keywords.json"},
]

# -------------------------------------------------------------------
# 3. Gemini API 호출 함수
# -------------------------------------------------------------------
def get_keywords_from_batch(batch_df, model):
    """
    논문 DataFrame 배치(15개)를 받아 Gemini API로 키워드를 추출합니다.
    """
    
    # 1. API에 전달할 프롬프트 생성
    prompt_header = f"""
    당신은 컴퓨터 비전(CV) 분야의 전문 연구원입니다.
    다음은 ICCV 2025 논문 {len(batch_df)}편의 제목과 초록입니다.

    [논문 목록]
    """
    
    paper_texts = []
    # DataFrame을 순회하며 텍스트 생성
    for index, row in batch_df.iterrows():
        paper_texts.append(f"논문 {index+1} (제목: {row['title']}):\n{row['abstract']}\n")
    
    prompt_footer = """
    [요청]
    위 논문 목록 전체에서 언급된 **모든** 핵심 키워드를 **하나의 리스트**로 통합하여 추출해 주십시오.

    [추출 대상]
    1. 핵심 방법론 (예: "Diffusion Model", "3D Gaussian Splatting", "Test-Time Adaptation")
    2. 주요 태스크 (예: "Semantic Segmentation", "Video Generation", "Human Motion Generation")
    3. 기타 중요 키워드 (예: "Multimodal", "LMM", "Robotics")

    [출력 형식]
    반드시 다음 예시와 같은 **단일 JSON 리스트** 형식으로만 응답해 주십시오.
    (설명이나 추가 텍스트 없이, 순수한 JSON 코드 블록만 응답해야 합니다.)

    예시:
    ```json
    [
      "Diffusion Model",
      "3D Gaussian Splatting",
      "Test-Time Adaptation",
      "Semantic Segmentation",
      "Video Generation",
      "Multimodal",
      "LMM",
      "Robotics"
    ]
    ```
    """
    
    full_prompt = prompt_header + "\n".join(paper_texts) + prompt_footer
    
    # 2. API 호출 및 오류 처리
    try:
        response = model.generate_content(full_prompt)
        raw_text = response.text
        
        # 3. 응답 파싱 (Markdown 코드 블록에서 JSON 추출)
        if "```json" in raw_text:
            json_str = raw_text.split("```json")[1].split("```")[0].strip()
        elif "```" in raw_text:
            json_str = raw_text.split("```")[1].split("```")[0].strip()
        else:
            # 코드 블록 없이 순수 JSON으로 응답한 경우
            json_str = raw_text.strip()
            
        keywords = json.loads(json_str)
        # 키워드는 문자열 리스트여야 함
        if isinstance(keywords, list) and all(isinstance(k, str) for k in keywords):
            return keywords
        else:
            print("  [경고] API가 JSON 리스트 형식이 아닌 값을 반환했습니다.")
            return []

    except Exception as e:
        print(f"  [오류] API 호출 또는 JSON 파싱 실패: {e}")
        print(f"  [오류] 응답 내용 (일부): {raw_text[:200]}...")
        return []

# -------------------------------------------------------------------
# 4. 메인 실행 함수
# -------------------------------------------------------------------
def main():


    # 설정된 파일들을 순차적으로 처리
    for file_info in FILES_TO_PROCESS:
        input_csv = file_info["input"]
        output_json = file_info["output"]
        
        print(f"--- '{input_csv}' 파일 분석 시작 ---")

        # 이미 결과 파일이 있으면 건너뛰기
        if os.path.exists(output_json):
            print(f"'{output_json}' 파일이 이미 존재합니다. 분석을 건너뜁니다.")
            continue

        # CSV 파일 읽기
        try:
            df = pd.read_csv(input_csv, encoding='latin-1')
            if 'title' not in df.columns or 'abstract' not in df.columns:
                print(f"[오류] '{input_csv}'에 'title' 또는 'abstract' 컬럼이 없습니다.")
                continue
        except FileNotFoundError:
            print(f"[오류] '{input_csv}' 파일을 찾을 수 없습니다.")
            continue
        
        all_keywords = []
        total_papers = len(df)
        print(f"총 {total_papers}개 논문 발견. {BATCH_SIZE}개씩 배치 처리 시작...")

        # 5. 배치 처리 루프
        for start_idx in range(0, total_papers, BATCH_SIZE):
            end_idx = min(start_idx + BATCH_SIZE, total_papers)
            batch_df = df.iloc[start_idx:end_idx]
            
            print(f"  - 배치 처리 중: {start_idx+1} ~ {end_idx} / {total_papers} 논문")
            
            # API 호출
            batch_keywords = get_keywords_from_batch(batch_df, model)
            
            if batch_keywords:
                all_keywords.extend(batch_keywords)
                print(f"    > {len(batch_keywords)}개 키워드 추출 완료.")
            
            # API 속도 제한을 피하기 위한 간단한 대기
            time.sleep(1) 

        print(f"\n  총 {len(all_keywords)}개의 원시 키워드 수집 완료. 빈도수 계산 중...")

        # 6. 키워드 빈도수 계산 및 정제 (2단계 입력용)
        # (선택: 키워드 정규화를 위해 소문자로 변환 및 공백 제거)
        normalized_keywords = [k.lower().strip() for k in all_keywords if k] # 빈 문자열 제외
        
        keyword_counts = Counter(normalized_keywords)
        
        # 2단계에서 사용하기 좋은 JSON 형식 (빈도수 높은 순)
        step_2_input = [{"keyword": k, "count": v} for k, v in keyword_counts.items()]
        step_2_input.sort(key=lambda x: x['count'], reverse=True)

        # 7. 결과 파일 저장
        with open(output_json, 'w', encoding='utf-8') as f:
            json.dump(step_2_input, f, ensure_ascii=False, indent=2)
        
        print(f"--- '{output_json}' 파일에 키워드 빈도수 저장 완료. (총 {len(step_2_input)}개 고유 키워드) --- \n")

# 스크립트 실행
if __name__ == "__main__":
    main()