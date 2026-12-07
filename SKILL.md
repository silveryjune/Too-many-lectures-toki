---
name: too-many-lectures-toki
description: Too Many Lectures-Toki(줄여서 TML). 강의자료(PPT/PPTX/PDF 슬라이드/DOCX/TXT)를 토끼가 수업해 주는 비주얼노벨(갈게임) HTML로 만든다. "TML", "TML로 만들어줘", "Too Many Lectures", "강의자료를 갈게임으로", "이 PPT 토끼가 설명해줘" 같은 요청에 사용. 논문은 too-many-papers-toki(TMP)를 쓴다.
---

# Too Many Lectures-Toki (TML)

제작: **SilveryJune**. 만든 게임의 시작·엔딩 화면에 "made by SilveryJune"가 표시된다. 이 표시는 지우거나 바꾸지 않는다.

사용자가 "TML"이라고만 해도 이 스킬을 쓴다. 첨부된 강의자료가 없으면 파일을 첨부해 달라고 한 줄로 요청한다. 첨부된 게 논문이면 TMP(too-many-papers-toki)를 쓰라고 한 줄로 안내하되, 사용자가 이 스킬로 하길 원하면 그대로 진행한다.

강의자료 한 덩어리(한 주차, 한 챕터)를 5~10분짜리 수업형 비주얼노벨로 만든다. 토끼가 개념을 하나씩 설명하고, 칠판에 식·코드·표를 쓰고, 개념마다 시험형 퀴즈를 낸다. 결과물은 단일 HTML 파일 하나다.

## 절차

빨리 끝내는 게 중요하다. 아래 순서만 따르고, 여기 없는 단계(다른 스킬 읽기, 브라우저 스크린샷 확인, 대본 여러 번 고쳐 쓰기)는 하지 않는다.

1. **자료 읽기 (한 번만).**
   `python3 scripts/extract.py 강의.pptx lecture.txt` 로 슬라이드별 텍스트를 뽑아 한 번 읽는다(.pdf, .docx, .txt도 같은 명령). 결과에 `=== 슬라이드 N ===`(PDF는 `페이지 N`)이 붙어 있으니 그 번호를 출처로 쓴다. 발표자 노트도 읽는다. `[그림]`만 있고 글이 거의 없는 슬라이드가 핵심처럼 보이면 그 슬라이드만 이미지로 확인한다. 구형 `.ppt`(와 `.odp`)는 extract.py가 LibreOffice로 .pptx로 바꾼 뒤 읽는다. 변환이 실패할 때만 .pptx나 PDF로 저장해 달라고 한다.
   읽으면서 바로 메모한다.
   - 이 강의의 학습 목표(슬라이드에 있으면 그대로, 없으면 다루는 주제로 1~3개)
   - 핵심 개념 3~6개와 각 개념의 정의, 등장 슬라이드 번호
   - 식, 알고리즘, 코드, 표 등 칠판에 올릴 것
   - 슬라이드에 나온 예제·연습문제
   - 학생이 헷갈리기 쉬운 지점(비슷한 개념 구분, 흔한 실수)
   - 자료가 길면(슬라이드 60장 이상 등) 사용자가 범위를 말하지 않은 한 전체를 다루되, 개념 수를 6개로 묶어 요약한다.
2. **캐릭터.** 기본 캐릭터는 `config.json`의 `character`에 적힌 것이다(지금은 토끼, `characters/tokki.md`). 그 파일의 말투·표정·입버릇 규칙을 따른다.
3. **대본 쓰기 (한 번에).** 메모만 보고 `script.json`을 Write 한 번으로 쓴다. 자료를 다시 처음부터 읽지 않는다.
4. **검증 (메모 대조).** 정의, 식, 수치, 퀴즈 정답이 슬라이드 내용과 맞는지 메모와 대조한다. 슬라이드에 없는 내용을 사실처럼 말한 줄은 지우거나 "강의자료 밖 이야기인데"로 표시한다.
5. **빌드.**
   ```
   python3 scripts/build.py script.json out.html
   ```
   캐릭터 그림·이름·음성 기본값은 `config.json`에서 자동으로 읽는다. 검증 오류가 나면 메시지에 나온 줄만 고치고 다시 빌드한다.
6. **음성 굽기 (config의 `tts.provider`가 `fish`일 때).**
   - 먼저 접속 확인: `curl -s -o /dev/null -w "%{http_code}" https://api.fish.audio/v1/tts -X POST` → 401/403/422 등 숫자가 나오면 접속 가능, 000이나 프록시 거부면 불가.
   - **접속 가능**: 사용자에게 Fish Audio API 키를 한 번 물어본다(키는 fish.audio → 개발자 → Create API key에서 만든다고 안내). 물어볼 때 요금도 같이 안내한다:
     - 이번 대본에서 음성으로 보낼 글자 수와 바이트 수를 먼저 계산해서 알려준다: `python3 scripts/bake_fish.py script.json --estimate`
     - "기본은 무료 모델(s3-pro-free)이라 0원이에요. 무료 한도를 넘으면 그때 유료로 할지 따로 물어볼게요. 유료로 하면 이번 편은 약 ○원이에요(100만 바이트당 15달러 기준)."
     - 키는 무료여도 본인 확인용으로 필요하다고 덧붙인다. 받은 키로
     `FISH_API_KEY=키 python3 scripts/bake_fish.py script.json script_voiced.json` → `python3 scripts/build.py script_voiced.json out.html` 로 다시 빌드한다. 키는 파일·HTML·메모리에 저장하지 않는다. 같은 대화에서 다시 만들 땐 키를 다시 묻지 않는다.
   - **접속 불가**: 굽지 않고 넘어간다. 전달할 때 한 줄로 "Fish 음성을 넣으려면 Claude 설정 → 기능(Capabilities)에서 허용 도메인에 api.fish.audio를 추가하고 다시 요청하세요(유료 개인 요금제는 본인이, Team/Enterprise는 관리자가 설정)"라고 알려준다. 그 전까지는 브라우저 음성으로 재생된다.
   - 키를 물어보기 전에 게임은 먼저 완성해서 보내 둔다(음성 없는 버전). 음성 버전은 그다음에 다시 보낸다.
7. **전달.** HTML 파일을 보낸다. 음성을 구웠으면 그 버전을 보낸다. 보낼 때 이 안내를 한국어로 꼭 덧붙인다:
   "Claude 화면 안 미리보기에서는 소리가 안 날 수 있어요. 파일을 **다운로드**한 뒤 더블클릭해서 **Chrome이나 Edge**로 열어 주세요."  사용자가 공유용을 원할 때만 아티팩트로 게시한다. 사용자가 준 캐릭터 이미지를 넣은 빌드는 파일로만 보낸다.

## 대본 작성 규칙

- 분량: 장면 4~7개, 대사 총 30~55줄, 퀴즈 3~5개(핵심 개념마다 하나). 대사 한 줄은 140자 이하(빌드가 검사).
- 장면 순서 기본형: 오늘 배울 것(학습 목표) → 개념 1 → 개념 2 → … → 예제 풀이 → 헷갈리는 포인트 → 정리.
  개념이 서로 이어지면(앞 개념이 뒤 개념의 전제) 그 순서를 지킨다. 슬라이드 순서와 다르게 묶어도 되지만 출처 번호는 정확히 단다.
- 각 개념 장면은 "왜 필요한가 → 정의 → 칠판(식/그림/코드) → 짧은 예 → 퀴즈" 흐름을 따른다.
- 예제 풀이 장면은 슬라이드의 예제나 연습문제를 단계별로 푼다. 칠판에 한 단계씩 쌓아 쓴다(`board`에 이전 단계까지 포함해 다시 쓴다). 슬라이드에 예제가 없으면 개념을 확인하는 아주 작은 예를 직접 만들되 "예를 하나 만들어 보면"이라고 밝힌다.
- 퀴즈는 시험에 나올 법한 형태로 낸다: 정의 구분, 계산 결과, 순서 맞히기, 비슷한 개념 중 맞는 것 고르기. 오답 선택지는 학생들이 실제로 하는 실수로 만든다.
- 비유는 누구나 아는 일상 예시만 쓴다(캐릭터 파일 참고). 운영체제 같은 전공 비유는 쓰지 않는다. 다만 강의·논문 주제 자체가 그 분야면 주제 설명은 당연히 그 용어로 한다.
- 비유는 한 번 쓰면 바로 강의자료의 정의로 돌아온다.
- 여러 줄 수식은 `$$\begin{aligned} a &= b \\ c &= d \end{aligned}$$`처럼 환경 안에서 줄을 바꾼다(`$$` 안에서 `\\`만 쓰면 줄바꿈이 무시된다).
- 수식·코드·표는 대사에 넣지 말고 `board`에 쓴다(KaTeX `$...$`/`$$...$$`, 코드는 줄바꿈 포함 그대로). 대사는 말로 읽어도 자연스럽게 쓴다.
- 정의·식·수치가 나오는 대사와 모든 퀴즈에는 `source`를 단다: `"슬라이드 12"`, `"슬라이드 12~14"`, PDF면 `"p.12"`.
- 퀴즈 보기는 플레이할 때 순서가 자동으로 섞인다. 그래도 `answer` 위치는 퀴즈마다 고르게 바꿔 쓴다. 반응·해설에서 "첫 번째", "2번", "위에서" 같은 **위치로 보기를 가리키지 말고 보기 내용으로** 말한다(빌드가 검사).
- **질문(faq)**: 각 장면에 `"faq"`를 2~4개 넣는다. 그 장면을 듣고 학생이 실제로 물어볼 법한 질문(용어 뜻, "왜 그런 거야?", "그럼 ~하면 어떻게 돼?", 헷갈리는 개념 차이)과 토끼의 답이다. 답은 캐릭터 말투로 220자 이하, 일상 비유를 써도 되지만 자료에 근거하고 `source`를 단다. 자료에 없는 내용이면 "자료 밖 이야기인데"라고 밝힌다. 플레이어의 [질문] 버튼에서 장면별로 보이고, 음성 굽기에도 포함된다.
- 캐릭터 파일의 `입버릇` 규칙(감탄사·상황·표정·빈도)을 지킨다.
- 언어는 사용자 언어(기본 한국어). 용어는 처음 나올 때 괄호로 원어 병기(예: 문맥 교환(context switch)). 괄호 속 영어는 음성에서 자동으로 빠진다.
- `meta.paper`에는 강의 정보를 넣는다: `title`=강의/챕터 제목, `authors`=교수자(자료에 있으면), `venue`=과목명, `year`=학기나 연도(있으면). 없는 값은 비워 둔다.
- `summary.takeaways`는 시험 직전에 볼 요약 3~6줄로 쓴다.

## 스키마

TMP와 같다. `examples/lecture_os_scheduling.json`을 참고한다.

```json
{
  "meta": {"id": "os-week5-scheduling", "title": "게임 제목", "lang": "ko",
           "paper": {"title": "5주차 CPU 스케줄링", "authors": "", "venue": "운영체제", "year": ""}},
  "characters": {"tokki": {"name": "토끼"}},
  "scenes": [{"title": "장면 제목", "background": "classroom | library | night | lab",
    "faq": [{"q": "학생이 물어볼 질문", "a": "토끼의 답 (220자 이하)", "expr": "think", "source": "슬라이드 3"}],
    "lines": [
      {"type": "say", "speaker": "tokki", "expr": "normal", "text": "대사", "board": "칠판(선택)", "source": "슬라이드 3"},
      {"type": "narrate", "text": "지문"},
      {"type": "board", "content": "칠판만 바꿀 때"},
      {"type": "quiz", "speaker": "tokki", "question": "...", "choices": ["A","B","C"], "answer": 1,
       "correct": {"expr": "happy", "text": "정답 반응"}, "wrong": {"expr": "pout", "text": "오답 반응 + 힌트"},
       "explain": "정답 근거", "source": "슬라이드 7"}
    ]}],
  "summary": {"takeaways": ["시험 직전 요약"]}
}
```

표정(`expr`): `normal`, `happy`, `think`, `surprised`, `pout`, `nod`. `board`를 생략하면 이전 칠판이 유지된다.

## 설정 파일 (config.json)

```json
{
  "character": {"id": "tokki", "name": "토끼", "sprites": "assets/sprites/tokki", "persona": "characters/tokki.md"},
  "tts": {"provider": "fish", "reference_id": "<fish.audio 음성 ID>", "model": "s3-pro-free", "speed": 1.0}
}
```

- 사용자가 이 파일을 직접 고쳐 쓴다. 바꾸라는 요청이 없으면 그대로 둔다.
- `tts.provider`: `fish`(Fish Audio) 또는 `browser`(브라우저 음성). API 키는 절대 이 파일이나 HTML에 넣지 않는다.
- `tts.model`: 기본 `s3-pro-free`(무료, 공정 사용 한도 있음). 목소리는 `reference_id`가 정하므로 모델을 바꿔도 목소리는 같다. 무료 모델에서 한도 초과(429 등)로 굽기가 실패하면 유료 모델로 자동 전환하지 말고, 사용자에게 "무료 한도를 넘었어요. 유료(`s3-pro`)로 구울까요? 이번 편은 약 ○원이에요."(○는 `--estimate` 결과로 채운다)라고 묻는다. 동의하면 `--model s3-pro`로 다시 굽는다.

## 캐릭터 이미지

- 표정 이름으로 된 파일(`normal`, `happy`, `think`, `surprised`, `pout`, `nod` + `.png/.jpg/.svg/.webp`)을 `config.json`의 `sprites` 폴더에 넣는다. 없는 표정은 `normal`로 보인다. 배경이 있는 그림은 카드형으로 자동 표시된다.
- 플레이어의 [설정] 메뉴에서도 표정별 이미지를 바꿀 수 있다(그 브라우저에만 저장).
- 기존 작품의 캐릭터를 Claude가 새로 그리지는 않는다. 사용자가 넣은 그림만 쓴다.

## 음성 (Fish Audio)

브라우저는 웹페이지에서 api.fish.audio로 직접 요청하는 걸 막는다(CORS, "Failed to fetch"). 그래서 기본은 **Claude가 절차 6단계에서 음성을 구워 HTML에 넣는 것**이다. 이러면 받는 사람은 HTML을 더블클릭만 하면 된다.

Claude 쪽에서 api.fish.audio 접속이 막혀 있고 사용자가 직접 PC에서 하고 싶어 할 때만 아래를 안내한다.

1. **실시간 (serve.py)**: 사용자 PC에서
   ```
   set FISH_API_KEY=키        (Mac/Linux: export FISH_API_KEY=키)
   python scripts/serve.py 게임.html
   ```
   브라우저가 http://localhost:8765 로 열리고, 음성 요청은 이 중계 서버가 키를 붙여 Fish Audio로 보낸다. 키는 브라우저나 HTML에 들어가지 않는다.
2. **미리 굽기 (bake_fish.py)**:
   ```
   python scripts/bake_fish.py script.json script_voiced.json
   python scripts/build.py script_voiced.json 게임.html
   ```
   mp3가 HTML 안에 들어가서 키·서버 없이 더블클릭만으로 재생된다.

이 방법을 안내할 땐 `script.json`도 같이 보낸다. 아무 방법도 안 쓰면 브라우저 음성으로 읽는다.

## 플레이어 기능

클릭/스페이스로 진행, ◀ 버튼·← 키로 이전 대사, 로그에서 대사를 눌러 그 장면으로 이동, [질문] 버튼(장면별 준비된 질문 + Claude에게 직접 묻기), 퀴즈 보기 순서 자동 섞기, 타자 효과, 표정 전환, 칠판(KaTeX), 퀴즈 분기와 점수, 대화 로그, 자동 진행, 자동 저장/이어하기, 엔딩에서 핵심 정리.

음성: Fish Audio(위 참고)가 우선이고, 없으면 브라우저 TTS를 쓴다. 브라우저 TTS는 가장 자연스러운 한국어 음성(Natural/Neural/Google)을 자동으로 고르고, 음높이는 기본값, [설정]에서 목소리와 속도를 바꿀 수 있다. 읽을 때 수식, 괄호 속 원어, 기호(→, ×, ~)는 빼거나 말로 바꾼다.
