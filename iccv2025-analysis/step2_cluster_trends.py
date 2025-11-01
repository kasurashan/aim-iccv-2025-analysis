import google.generativeai as genai
import json
import os
import time

# -------------------------------------------------------------------
# 1. 설정: 본인의 Google AI Studio API 키를 입력하세요.
# -------------------------------------------------------------------
api_key = os.getenv("GOOGLE_API_KEY")  # 환경 변수에서 키 불러오기
genai.configure(api_key=api_key)
# 사용할 Gemini 모델 설정
model = genai.GenerativeModel('models/gemini-2.5-pro')
print(f"Gemini 모델({model.model_name}) 초기화 완료.\n")
# -------------------------------------------------------------------
# 2. 분석 파라미터
# -------------------------------------------------------------------
# 트렌드 분석에 사용할 상위 N개 키워드 (1200개 모두 사용은 비효율적이므로)
# (oral은 284개라 250개 이상이면 모든 키워드를 사용합니다)
TOP_N_KEYWORDS = 2000

# 분석할 파일 목록 (입력 JSON -> 출력 Markdown)
FILES_TO_PROCESS = [
    {
        "input": "iccv_oral_keywords.json", 
        "output": "step2_oral_analysis.md",
        "group_name": "Oral Papers"
    },
    {
        "input": "iccv_highlight_keywords.json", 
        "output": "step2_highlight_analysis.md",
        "group_name": "Highlight Papers"
    },
]

# -------------------------------------------------------------------
# 3. Gemini API 호출 함수 (프롬프트 포함)
# -------------------------------------------------------------------
def get_trend_analysis(keyword_data, group_name, model):
    """
    키워드 빈도수 목록을 받아 Gemini API로 트렌드 분석을 요청합니다.
    """
    
    # 1. 프롬프트 생성
    prompt = f"""
    당신은 CV 학회 트렌드 분석 전문가입니다.
    다음은 ICCV 2025 **{group_name}** 그룹에서 추출한 **상위 {len(keyword_data)}개 핵심 키워드**와 빈도수 목록입니다.

    [핵심 키워드 및 빈도수 목록]
    ```json
    {json.dumps(keyword_data, indent=2, ensure_ascii=False)}
    ```

    [요청]
    이 데이터를 기반으로 ICCV 2025 **{group_name}**의 주요 연구 트렌드를 분석해 주십시오.

    [분석 가이드라인]
    1.  **주요 주제 클러스터링:** 이 키워드들을 의미론적으로 연관된 **5~7개의 '대주제(Thematic Cluster)'**로 그룹화해 주십시오.
    2.  **클러스터별 분석:** 각 대주제별로 다음을 포함하여 설명해 주십시오.
        * **주제명:** (예: "3D/4D 비전 및 동적 장면 재구성")
        * **핵심 키워드:** (위 목록에서 이 주제에 속하는 주요 키워드 3~5개 나열)
        * **트렌드 분석:** (이 주제가 왜 중요한지, 어떤 방향으로 발전하고 있는지 1-2 문장으로 요약)
    3.  **종합 의견 (Observation):** **{group_name}** 그룹에서만 특별히 두드러지거나 새롭게 부상하는(emerging) 특징이 있다면 짚어주십시오.

    [출력 형식]
    연구실 세미나에서 바로 발표할 수 있도록 **깔끔한 Markdown 형식**으로 정리하여 응답해 주십시오.
    (설명 없이, Markdown 분석 내용만 바로 응답해 주십시오.)
    """
    
    # 2. API 호출
    try:
        response = model.generate_content(prompt)
        # Gemini가 생성한 Markdown 텍스트를 그대로 반환
        return response.text 
    except Exception as e:
        print(f"  [오류] API 호출 실패: {e}")
        # 오류 발생 시 응답에서 오류 메시지 추출 시도
        try:
            print(f"  [오류] API 응답: {response.prompt_feedback}")
        except:
            pass
        return None

# -------------------------------------------------------------------
# 4. 메인 실행 함수
# -------------------------------------------------------------------
def main():

    # 설정된 파일들을 순차적으로 처리
    for file_info in FILES_TO_PROCESS:
        input_json = file_info["input"]
        output_md = file_info["output"]
        group_name = file_info["group_name"]
        
        print(f"--- '{group_name}' ({input_json}) 분석 시작 ---")

        # 이미 결과 파일이 있으면 건너뛰기
        if os.path.exists(output_md):
            print(f"'{output_md}' 파일이 이미 존재합니다. 분석을 건너뜁니다.")
            continue

        # 1. JSON 파일 읽기
        try:
            with open(input_json, 'r', encoding='utf-8') as f:
                all_keywords_list = json.load(f) # [{"keyword": k, "count": v}, ...]
        except FileNotFoundError:
            print(f"[오류] '{input_json}' 파일을 찾을 수 없습니다.")
            continue
        except Exception as e:
            print(f"[오류] '{input_json}' 파일 읽기 실패: {e}")
            continue
            
        # 2. 빈도수 높은 순으로 정렬 (이미 되어있지만 확인) 및 Top-N 필터링
        all_keywords_list.sort(key=lambda x: x['count'], reverse=True)
        top_keywords_list = all_keywords_list[:TOP_N_KEYWORDS]
        
        print(f"  총 {len(all_keywords_list)}개 고유 키워드 중 상위 {len(top_keywords_list)}개를 사용하여 분석합니다.")

        # 3. Gemini API 호출
        analysis_result = get_trend_analysis(top_keywords_list, group_name, model)
        
        if analysis_result:
            # 4. 결과 파일 (Markdown) 저장
            with open(output_md, 'w', encoding='utf-8') as f:
                f.write(analysis_result)
            print(f"--- '{output_md}' 파일에 분석 결과 저장 완료 --- \n")
        else:
            print(f"--- '{group_name}' 분석 실패 --- \n")
        
        # API 속도 제한을 피하기 위한 대기
        time.sleep(1)

# 스크립트 실행
if __name__ == "__main__":
    main()