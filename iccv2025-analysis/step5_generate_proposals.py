import google.generativeai as genai
import os

# -------------------------------------------------------------------
# 1. 설정: 본인의 Google AI Studio API 키
# -------------------------------------------------------------------
api_key = os.getenv("GOOGLE_API_KEY")  # 환경 변수에서 키 불러오기
genai.configure(api_key=api_key)
# 사용할 Gemini 모델 설정
model = genai.GenerativeModel('models/gemini-2.5-pro')
print(f"Gemini 모델({model.model_name}) 초기화 완료.\n")
# -------------------------------------------------------------------
# 2. 분석에 사용할 파일 정의
# -------------------------------------------------------------------
# (입력 파일: 4단계의 최종 리포트)
INPUT_REPORT_FILE = "step4_gap_analysis_report_v2.md"

# (최종 결과물 파일)
OUTPUT_PROPOSAL_FILE = "step5_future_research_proposals.md"

# -------------------------------------------------------------------
# 3. API 호출 프롬프트 생성 함수
# -------------------------------------------------------------------
def get_recommendation_prompt(report_content):
    """
    4단계의 분석 리포트 내용을 받아, 5단계(최종 제안) 프롬프트를 생성합니다.
    """
    
    prompt = f"""
    당신은 AI 연구실의 미래 전략을 기획하는 수석 연구원(Principal Researcher)입니다.
    다음은 ICCV 2025 트렌드와 'AIM Lab'의 현황을 비교 분석한 심층 리포트입니다.

    [4단계 심층 분석 리포트]
    ```markdown
    {report_content}
    ```

    [요청]
    이 리포트의 '2. 신규 주제 교차검증', '3. 전략적 기회 제안', '5. 독창적 포지셔닝' 섹션을 특히 주목하여, 
    AIM Lab이 **2026년 CVPR/ECCV/NeurIPS를 목표로** 시도해볼 만한 **'차세대 연구 주제(Next-generation Research Topics)' 3~4가지**를 구체적으로 제안해 주십시오.

    [제안 형식]
    각 제안은 다음 4가지 항목을 포함해야 합니다.

    ### 1. [연구 주제 제목]
    * **연구 배경 (Rationale):** ICCV 트렌드 [X]와 우리 랩 강점/신규관심사 [Y]의 결합 지점
    * **핵심 아이디어 (Core Idea):** 이 연구의 가장 독창적인 기술적 제안
    * **기대 효과 (Expected Impact):** 이 연구가 성공했을 때의 학문적/기술적 기여

    [출력 형식]
    연구실 세미나의 'Conclusion & Future Work' 슬라이드에 바로 사용할 수 있도록, 명확하고 설득력 있는 **Markdown 형식**으로 작성해 주십시오.
    """
    return prompt

# -------------------------------------------------------------------
# 4. 메인 실행 함수 (API 호출 부분)
# -------------------------------------------------------------------
def main():

    # 이미 결과 파일이 있으면 건너뛰기
    if os.path.exists(OUTPUT_PROPOSAL_FILE):
        print(f"'{OUTPUT_PROPOSAL_FILE}' 파일이 이미 존재합니다. 분석을 건너뜁니다.")
        return

    # 1. 입력 파일 (4단계 리포트) 읽기
    try:
        print(f"'{INPUT_REPORT_FILE}' 파일 읽는 중...")
        with open(INPUT_REPORT_FILE, 'r', encoding='utf-8') as f:
            report_content = f.read()
            
        if not report_content:
            print(f"[오류] '{INPUT_REPORT_FILE}' 파일의 내용이 비어있습니다.")
            return

    except FileNotFoundError:
        print(f"[오류] 입력 파일 '{INPUT_REPORT_FILE}'을(를) 찾을 수 없습니다.")
        print("4단계 스크립트(step4_analyze_gap_updated.py)를 먼저 실행해야 합니다.")
        return
    except Exception as e:
        print(f"파일 읽기 중 오류 발생: {e}")
        return

    # 2. 최종 프롬프트 생성
    final_prompt = get_recommendation_prompt(report_content)
    
    # 3. API 호출하여 최종 제안 생성
    print("\n--- 4단계 리포트를 기반으로 Gemini API에 '차세대 연구 주제' 제안 요청 ---")
    print(" (최종 분석 리포트를 요약하고 미래 전략을 도출하는 중... 시간이 다소 걸릴 수 있습니다.)")
    
    try:
        response = model.generate_content(final_prompt)
        final_proposals = response.text
    except Exception as e:
        print(f"  [오류] API 호출 실패: {e}")
        try:
            print(f"  [오류 세부 정보] {e.response.prompt_feedback}")
        except:
            pass
        final_proposals = f"분석 중 오류 발생: {e}"

    # 4. 최종 리포트 저장
    if "오류 발생" not in final_proposals:
        with open(OUTPUT_PROPOSAL_FILE, 'w', encoding='utf-8') as f:
            f.write(final_proposals)
        print(f"\n--- 최종 제안 리포트 '{OUTPUT_PROPOSAL_FILE}' 저장 완료! ---")
        print("\n모든 5단계 분석이 완료되었습니다. `step5_future_research_proposals.md` 파일을 확인하세요.")
    else:
        print("\n--- 분석 중 오류가 발생하여 리포트를 저장하지 않았습니다. ---")

# 스크립트 실행
if __name__ == "__main__":
    main()