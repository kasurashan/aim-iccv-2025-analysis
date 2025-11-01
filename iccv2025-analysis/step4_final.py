import google.generativeai as genai
import json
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
# (입력 파일 2개)
ORAL_ANALYSIS_FILE = "step2_oral_analysis.md"
HIGHLIGHT_ANALYSIS_FILE = "step2_highlight_analysis.md"

# (최종 결과물 파일)
OUTPUT_REPORT_FILE = "step4_gap_analysis_report_v2.md"

# -------------------------------------------------------------------
# 3. [업데이트됨] AIM Lab 프로필 (사용자가 제공한 최신 정보)
# -------------------------------------------------------------------
UPDATED_LAB_PROFILE_TEXT = """
[데이터 3: AIM Lab 연구 프로필 (최신)]

## A. 연구실 기존 관심 주제 (Established Topics)
* **Multimodal Learning**: combines image, text, audio, touch and etc. (e.g.,"Vision-Language Model", "Audio-Vision-Language", "Tactile Perception", "Sensor Fusion", "RGB-D", "Retrieval-Augmented Methods")
* **Efficient Model Learning**: optimizes an AI model using a small subset of its parameters. (e.g., "Model Merging", "Quantization", "Prompt Tuning", "Training-Free", "Backpropagation-Free", "Memory-Efficient Attention")
* **Domain Adaptation**: adapts an AI model from one domain to another. (e.g., "Test-Time Adaptation", "Domain Shift", "Prompt Tuning", "Backpropagation-Free")
* **Video Understanding**: aims to interpret a video scene.
* **(optional) 3D Vision**: process of extracting spatial information. (아직 연구실 내 연구는 이루어지지 않음)

## B. 연구실 신규 관심 주제 (Emerging Topics)
* Robotics AI: enables robots to understand visual data (e.g.,"Robot Manipulation", "Sensor Fusion", "Vision-Language-Action")
* Multimodal Learning: Omnimodal model, Vision Language Action 
* Video Understanding: Dense Video Captioning
* Efficient Model Learning: GRPO Quantization, Token Compression, Token Pruning, Recursive Transformer

## C. 연구실 최근 논문 (Recent Publications)
1.  **Backpropagation-Free Test-Time Adaptation... (NeurIPS 2025)**
    * Keywords: Test-Time Adaptation, Domain Shift, Backpropagation-Free
2.  **PRIMT: Preference-based Reinforcement Learning... (NeurIPS 2025 Oral)**
    * Keywords: Multimodal Learning, Robot Manipulation, Preference-based RL
    * **Note: 이 논문은 공저자(co-author)로 참여, 랩의 메인 주제는 아님.**
3.  **RA-Touch: Retrieval-Augmented Touch Understanding... (MM 2025)**
    * Keywords: Multimodal Learning, Tactile Perception, Retrieval-Augmented Methods
4.  **Task Vector Quantization for Memory-Efficient Model Merging (ICCV 2025)**
    * Keywords: Model Merging, Multi-task Learning, Task Vector Quantization
5.  **Training-Free Token Pruning... (ICLR 2026 submitted)**
    * Keywords: Token Pruning, Training-Free, Zeroth Order Optimization, Vision-Language Model
6.  **Question-Aware Gaussian Experts for Audio-Visual... (CVPR 2025 Highlight)**
    * Keywords: Multimodal Learning, Audio-Vision-Language, Question Answering
7.  **IAM: Enhancing RGB-D Instance Segmentation... (Arxiv 2025)**
    * Keywords: RGB-D, Instance Segmentation, Dataset Construction
8.  **Connecting the Objects: Relational Occlusion Graphs for Amodal Segmentation (Arxiv 2025)**
    * Keywords: Amodal Segmentation, Occlusion-aware instance Segmentation
9.  **Intra-inter modal attention blocks for RGB-D... (ICMR 2023)**
    * Keywords: Multimodal Learning, Sensor Fusion, RGB-D Semantic Segmentation
10. **CAT-TPT: Class-Agnostic Text-based Test-Time Prompt Tuning... (IJCV 2025)**
    * Keywords: Test-Time Adaptation, Vision-Language Model, Prompt Tuning
11. **Memory-Efficient Cross-Modal Attention for RGB-X... (PR 2025)**
    * Keywords: Multimodal Learning, Sensor Fusion, Semantic Segmentation
12. **Simultaneous In‐Hand Shape and Temperature Recognition... (Advanced Sensor Research 2025)**
    * Keywords: Robot Manipulation, Multimodal Learning, Sensor Fusion, Tactile
"""

# -------------------------------------------------------------------
# 4. [업데이트됨] 메인 프롬프트 (새로운 분석 섹션)
# -------------------------------------------------------------------
def get_gap_analysis_prompt(oral_md, highlight_md):
    """
    ICCV 트렌드 2개와 업데이트된 랩 프로필을 합쳐 최종 프롬프트를 생성합니다.
    """
    
    prompt = f"""
    당신은 AI 연구 트렌드 분석가이자, 'AIM Lab'의 연구 방향을 컨설팅하는 전문 전략가입니다.
    ICCV 2025 트렌드와 AIM Lab의 최신 연구 프로필을 비교하여 심층 분석 리포트를 작성해야 합니다.

    [데이터 1: ICCV 2025 Oral 논문 트렌드 (2단계 분석 결과)]
    ```markdown
    {oral_md}
    ```

    [데이터 2: ICCV 2025 Highlight 논문 트렌드 (2단계 분석 결과)]
    ```markdown
    {highlight_md}
    ```

    {UPDATED_LAB_PROFILE_TEXT}

    [요청]
    위 3가지 데이터를 기반으로, "ICCV 2025 트렌드와 AIM Lab 전략적 방향성"에 대한 심층 분석 리포트를 작성해 주십시오.

    반드시 다음 5가지 섹션을 포함해야 합니다.

    ## 1. 강점 일치 (Strengths & Alignment)
    * AIM Lab의 **'기존' 핵심 주제** (예: TTA, Model Merging, Multimodal-Sensor Fusion)가 ICCV 2025 (Oral/Highlight)에서도 '주류' 트렌드인지 분석해 주십시오.
    * 우리 랩의 ICCV/CVPR 논문 (예: 'Task Vector Quantization', 'Question-Aware Gaussian Experts')이 이 트렌드와 얼마나 잘 부합하는지 짚어주십시오.

    ## 2. 신규 주제 교차검증 (Emerging Topic Cross-Validation)
    * AIM Lab이 주목하는 **'[신규 주제]'** (예: Omnimodal, Dense Video Captioning, Token Pruning, VLA)가 이번 ICCV 2025 트렌드와 얼마나 일치합니까?
    * 우리 ICLR 2026 제출 논문('Training-Free Token Pruning')이 이 흐름(예: Efficient LMM)에서 선도적인 위치에 있는지 평가해 주십시오.

    ## 3. 전략적 기회 제안 (Strategic Opportunity Gaps)
    * [중요 지침] 제안하는 아이디어는 AIM Lab의 현재 강점(Efficient ML, Multimodal, TTA, Robotics AI)을 활용하고 신규 관심사(Omnimodal, Token Pruning, VLA)와 연결되어야 합니다.
    * [매우 중요] **'Gaussian Splatting'**이나 거대 'World Model' 훈련처럼, 랩의 기존 전문성과 거리가 멀고 막대한 리소스(GPU, 대규모 데이터셋)가 필요한 주제는 **적극적으로 배제**해 주십시오. (랩 구성원 아무도 해당 전문성이 없습니다.)
    * 대신, **'알고리즘적 효율성', '경량화', '새로운 모달리티 결합', 'Training-Free'** 방식 등, 랩의 강점을 살릴 수 있는 (예: 'Mamba Merging', 'Efficient VLA') 영리한(clever) 접근법을 제안해 주십시오.
    * 위 지침을 바탕으로, ICCV 2025 트렌드와 랩의 강점을 접목할 수 있는 **현실적이고 독창적인** 연구 아이디어 3-5가지를 제안해 주십시오.

    ## 4. 잠재적 격차 (Potential Gaps)
    * ICCV 2025 (특히 Oral)에서 매우 중요하게 다뤄지지만, 현재 AIM Lab 프로필(기존+신규)에서는 상대적으로 약한 부분은 무엇입니까? 

    ## 5. 독창적 포지셔닝 (Unique Positioning)
    * AIM Lab의 '독창적' 틈새 주제가 ICCV의 거대 트렌드 속에서 어떤 독자적인(niche) 가치를 가지는지 평가해 주십시오.
    * (참고: 'PRIMT' 논문은 공저자이므로, 랩의 메인 주제와는 분리하여 가볍게 언급)

    [출력 형식]
    연구실 세미나에서 바로 발표할 수 있도록, 설득력 있고 전문적인 톤의 **Markdown 리포트**로 작성해 주십시오.
    """
    return prompt

# -------------------------------------------------------------------
# 5. 메인 실행 함수 (API 호출 부분)
# -------------------------------------------------------------------
def main():

    # 이미 결과 파일이 있으면 건너뛰기
    if os.path.exists(OUTPUT_REPORT_FILE):
        print(f"'{OUTPUT_REPORT_FILE}' 파일이 이미 존재합니다. 분석을 건너뜁니다.")
        return

    # 1. 입력 파일 2개 읽기 (step3_lab_profile.json은 더 이상 읽지 않음)
    try:
        print(f"'{ORAL_ANALYSIS_FILE}' 파일 읽는 중...")
        with open(ORAL_ANALYSIS_FILE, 'r', encoding='utf-8') as f:
            oral_md_content = f.read()

        print(f"'{HIGHLIGHT_ANALYSIS_FILE}' 파일 읽는 중...")
        with open(HIGHLIGHT_ANALYSIS_FILE, 'r', encoding='utf-8') as f:
            highlight_md_content = f.read()

    except FileNotFoundError as e:
        print(f"[오류] 입력 파일 '{e.filename}'을(를) 찾을 수 없습니다.")
        print("2단계 스크립트를 먼저 실행해야 합니다.")
        return
    except Exception as e:
        print(f"파일 읽기 중 오류 발생: {e}")
        return

    # 2. 최종 프롬프트 생성
    final_prompt = get_gap_analysis_prompt(oral_md_content, highlight_md_content)
    
    # (디버깅용) 프롬프트가 너무 길 경우를 대비해 길이 체크
    # print(f"총 프롬프트 길이: {len(final_prompt)} 자") 

    # 3. API 호출하여 격차 분석 실행
    print("\n--- 3개 데이터(Oral MD, Highlight MD, Lab Profile)를 취합하여 Gemini API에 최종 분석 요청 ---")
    print(" (최신 랩 정보를 반영하여 분석 중... 시간이 다소 걸릴 수 있습니다.)")
    
    try:
        response = model.generate_content(final_prompt)
        final_report = response.text
    except Exception as e:
        print(f"  [오류] API 호출 실패: {e}")
        try:
            print(f"  [오류 세부 정보] {e.response.prompt_feedback}")
        except:
            pass
        final_report = f"분석 중 오류 발생: {e}"

    # 4. 최종 리포트 저장
    if "오류 발생" not in final_report:
        with open(OUTPUT_REPORT_FILE, 'w', encoding='utf-8') as f:
            f.write(final_report)
        print(f"\n--- 최종 분석 리포트 '{OUTPUT_REPORT_FILE}' 저장 완료! ---")
    else:
        print("\n--- 분석 중 오류가 발생하여 리포트를 저장하지 않았습니다. ---")

# 스크립트 실행
if __name__ == "__main__":
    main()