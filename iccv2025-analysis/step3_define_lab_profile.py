import google.generativeai as genai
import json
import os

# -------------------------------------------------------------------
# 1. 설정: 본인의 Google AI Studio API 키를 입력하세요.
# -------------------------------------------------------------------
api_key = os.getenv("GOOGLE_API_KEY")  # 환경 변수에서 키 불러오기
genai.configure(api_key=api_key)
# 사용할 Gemini 모델 설정
model = genai.GenerativeModel('models/gemini-2.5-pro')
print(f"Gemini 모델({model.model_name}) 초기화 완료.\n")
# -------------------------------------------------------------------
# 2. 분석할 연구실 정보 (사용자가 제공한 데이터)
# -------------------------------------------------------------------
LAB_INFO_TEXT = """
[연구실 관심 주제]
* Multimodal Learning: combines image, text, audio, touch and etc. to accommodate various learning preferences, enhancing overall comprehension
* Efficient Model Learning: optimizes an AI model using a small subset of its parameters while minimizing computational costs and memory usage
* Domain Adaptation: adapts an AI model from one domain to another, enhancing its performance on related but different data distributions
* Video Understanding: aims to interpret a video scene by recognizing objects, their temporal relationships, and the surrounding events to enable meaningful understanding of the video
* Robotics AI: enables robots to understand visual data from their surroundings using cameras and multiple sensors, enhancing their autonomy and versatility
* (optional) 3D Vision: refers to the process of extracting spatial information from visual input, enabling machines to perceive and navigate the 3D world

[연구실 신규 주제]
* Omnimodal model
* Dense Video Captioning
* GRPO Quantization
* Token Compression, Token Pruning
* Vision Language Action
* Recursive Transformer

[연구실 최근 논문]
1.  Backpropagation-Free Test-Time Adaptation via Probabilistic Gaussian Alignment (NeurIPS 2025)
    * Keywords: Test-Time Adaptation, Domain Shift, Backpropagation-Free, Gaussian Discriminant Analysis
2.  PRIMT: Preference-based Reinforcement Learning with Multimodal Feedback and Trajectory Synthesis from Foundation Models (NeurIPS 2025 Oral) (이 논문은 우리 연구실이 메인으로 수행한 것은 아니고 공저자로 참여)
    * Keywords: Multimodal Learning, Robot Manipulation, Preference-based Reinforcement Learning, Causal Inference
3.  RA-Touch: Retrieval-Augmented Touch Understanding with Enriched Visual Data (MM 2025)
    * Keywords: Multimodal Learning, Tactile Perception, Retrieval-Augmented Methods
4.  Task Vector Quantization for Memory-Efficient Model Merging (ICCV 2025)
    * Keywords: Model Merging, Multi-task Learning, Task Vector Quantization
5.  Training-Free Token Pruning via Zeroth-Order Gradient Estimation in Vision-Language Models (ICLR 2026 submitted)
    * Keywords: Token Pruning, Training-Free, Zeroth Order Optimization, Vision-Language Model, Multi-modal Reasoning
6.  Question-Aware Gaussian Experts for Audio-Visual Question Answering (CVPR 2025 Highlight)
    * Keywords: Multimodal Learning, Audio-Vision-Language, Question Answering
7.  IAM: Enhancing RGB-D Instance Segmentation with New Benchmarks (Arxiv 2025)
    * Keywords: RGB-D, Instance Segmentation, Dataset Construction, Attention
8.  Connecting the Objects: Relational Occlusion Graphs for Amodal Segmentation (Arxiv 2025)
    * Keywords: Amodal Segmentation, Occlusion-aware instance Segmentation
9.  Intra-inter modal attention blocks for RGB-D semantic segmentation (ICMR 2023)
    * Keywords: Multimodal Learning, Sensor Fusion, RGB-D Semantic Segmentation
10. CAT-TPT: Class-Agnostic Text-based Test-Time Prompt Tuning for Vision-Language Models (IJCV 2025)
    * Keywords: Test-Time Adaptation, Vision-Language Model, Prompt Tuning
11. Memory-Efficient Cross-Modal Attention for RGB-X Segmentation and Crowd Counting (PR 2025)
    * Keywords: Multimodal Learning, Sensor Fusion, Semantic Segmentation, Crowd Counting
12. Simultaneous In‐Hand Shape and Temperature Recognition Using Flexible Multilayered Sensor Arrays for Sense‐Based Robot Manipulation (Advanced Sensor Research 2025)
    * Keywords: Robot Manipulation, Multimodal Learning, Sensor Fusion, Tactile
"""

# -------------------------------------------------------------------
# 3. Gemini API 호출 프롬프트
# -------------------------------------------------------------------
STEP_3_PROMPT = f"""
당신은 AI 연구실의 연구 동향을 분석하는 전문 애널리스트입니다.
다음은 'AIM Lab'의 주요 관심사와 최근 발표 논문 목록입니다.

{LAB_INFO_TEXT}

[요청]
이 정보를 바탕으로, 이 연구실의 핵심 연구 주제를 **'대분류(Category)'**와 **'세부 키워드(Keywords)'**로 나누어 JSON 형식으로 정리해 주십시오.
이 프로필은 나중에 ICCV 전체 트렌드와 비교할 예정입니다.

1.  '대분류'는 제공된 "연구실 관심 주제" 6가지를 기반으로 합니다.
2.  '세부 키워드'는 "최근 논문" 목록에서 추출한 구체적인 기술/태스크 키워드로 구성합니다.
3.  각 세부 키워드를 가장 적절한 대분류 1~2개에 포함시키십시오.
4.  키워드는 ICCV 논문과 비교하기 쉽도록 일반화된 용어를 사용해 주십시오. (예: "Task Vector Quantization" -> "Model Merging")

[출력 형식]
반드시 설명이나 추가 텍스트 없이, 순수한 JSON 코드 블록으로만 응답해 주십시오.

{{
  "Multimodal_Learning": ["Audio-Vision-Language", "Tactile Perception", "Sensor Fusion", "RGB-D", "Retrieval-Augmented Methods", "Vision-Language Model", "Text-to-Speech", "Face Synthesis"],
  "Efficient_Model_Learning": ["Model Merging", "Task Vector Quantization", "Prompt Tuning", "Backpropagation-Free", "Memory-Efficient Attention"],
  "Domain_Adaptation": ["Test-Time Adaptation", "Domain Shift", "Prompt Tuning"],
  "Video_Understanding": ["Human Motion Generation", "Flow Matching"],
  "Robotics_AI": ["Robot Manipulation", "Preference-based Reinforcement Learning", "Tactile Perception", "Sensor Fusion"],
  "3D_Vision": ["3D Human", "RGB-D", "Instance Segmentation"]
}}
"""

# -------------------------------------------------------------------
# 4. 메인 실행 함수
# -------------------------------------------------------------------
def main():

    
    output_json_file = "step3_lab_profile.json"

    # 이미 결과 파일이 있으면 건너뛰기
    if os.path.exists(output_json_file):
        print(f"'{output_json_file}' 파일이 이미 존재합니다. 분석을 건너뜁니다.")
        return

    print("--- 연구실 프로필 분석 시작 ---")
    print("제공된 랩 정보(관심사 6개, 논문 12편)를 바탕으로 Gemini API에 분석을 요청합니다...")

    try:
        # API 호출
        response = model.generate_content(STEP_3_PROMPT)
        raw_text = response.text
        
        # 1. 응답 파싱 (Markdown 코드 블록에서 JSON 추출)
        if "```json" in raw_text:
            json_str = raw_text.split("```json")[1].split("```")[0].strip()
        elif "```" in raw_text:
            json_str = raw_text.split("```")[1].split("```")[0].strip()
        else:
            json_str = raw_text.strip()
            
        # 2. JSON 파싱 및 검증
        lab_profile = json.loads(json_str)
        
        if not isinstance(lab_profile, dict):
            raise ValueError("API 응답이 JSON 객체(dict) 형식이 아닙니다.")

        # 3. 결과 파일 저장
        with open(output_json_file, 'w', encoding='utf-8') as f:
            json.dump(lab_profile, f, ensure_ascii=False, indent=2)
        
        print(f"--- '{output_json_file}' 파일에 연구실 관심 지형도 저장 완료. ---")
        print("\n[분석 결과 (일부)]")
        print(json.dumps(lab_profile, indent=2, ensure_ascii=False))


    except Exception as e:
        print(f"  [오류] API 호출 또는 JSON 파싱 실패: {e}")
        try:
            print(f"  [오류] 응답 내용 (일부): {raw_text[:200]}...")
        except NameError:
            pass # raw_text가 정의되기도 전에 오류가 난 경우

# 스크립트 실행
if __name__ == "__main__":
    main()