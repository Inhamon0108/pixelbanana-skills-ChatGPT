# PixelBanana for ChatGPT · 비공개 검토본

[pkid9212의 PixelBanana Skills](https://github.com/pkid9212/pixelbanana-skills) 기반의 비공식 이식판입니다. 원작자와 공동 개발하거나 원작자가 승인한 배포판이 아닙니다. [기준 버전](https://github.com/pkid9212/pixelbanana-skills/tree/acab8217c0d7454c0efe533ebc512aebda4132c2) · [원본 MIT 고지](LICENSE) · [이식판 설치 방법 및 예제](ports/chatgpt/README.md)

## 사용 가이드

현재 검증한 범위는 **기존 Google Flow 참조 이미지를 활용한 32×32 단일 아이콘**입니다. ChatGPT가 브라우저로 생성을 요청하고, PC의 Bridge가 다운로드한 이미지를 Google Drive에 복사합니다. ChatGPT는 해당 작업의 파일을 찾아 픽셀을 복원합니다.

### 설정이 끝났다면

PC에서 Chrome, Google Drive 동기화, Bridge가 실행 중인지 확인하고 ChatGPT에 아래처럼 요청합니다.

> PixelBanana로 32×32 마법 물약을 만들어줘. 둥근 유리병에 보라색 액체를 담고 코르크 마개를 씌워줘. 투명 PNG와 8배 미리보기를 같이 줘.

게임에는 [32×32 원본](ports/chatgpt/examples/magic_potion_32x32.png)을 사용합니다. [8배 미리보기](ports/chatgpt/examples/magic_potion_x8.png)는 외곽선과 잘림을 확인하는 용도입니다. 아래 이미지처럼 코르크와 병 바닥이 모두 보여야 합니다.

![물약 확대](ports/chatgpt/examples/magic_potion_x8.png)

### 처음 설정하기

Windows 기준입니다. 아래 PowerShell 명령은 이 저장소의 루트에서 실행합니다.

1. **연결 준비** — ChatGPT에서 개인 스킬, Python 실행, PC의 Chrome 제어, Google Drive 파일 읽기를 사용할 수 있어야 합니다. Chrome에서 Google Flow에 로그인합니다. 이 워크플로는 생성 직전에 Nano Banana 3, 2K, 정사각형, 0크레딧 표시를 확인하며 조건이 맞지 않으면 중단합니다.
2. **수신함 만들기** — Google Drive에 비공개 폴더 `PixelBanana-Flow-Inbox`를 만들고 데스크톱용 Drive에서 열리는지 확인합니다. 브라우저의 폴더 URL은 스킬에, 파일 탐색기의 로컬 경로는 Bridge에 사용합니다.
3. **참조 준비** — Flow에서 중앙 32칸 영역에 아이콘이 있는 2048×2048 이미지의 편집 화면을 엽니다. 한 칸은 16×16픽셀이며 배경은 단색 마젠타입니다. 참조가 없다면 아래 준비 절차를 먼저 진행합니다.
4. **개인 스킬 등록** — [pixelbanana 폴더](ports/chatgpt/pixelbanana)를 저장소 밖에 복사합니다. 사본의 [references/flow-backend.md](ports/chatgpt/pixelbanana/references/flow-backend.md)에서 `<YOUR_PRIVATE_DRIVE_INBOX_URL>`과 `<YOUR_PRIVATE_FLOW_EDITOR_URL>`을 각각 수신함과 Flow 편집 화면의 URL로 교체합니다. 이 사본을 ChatGPT의 개인 스킬로 등록합니다. 실제 주소가 들어간 사본은 커밋하지 않습니다.

<details>
<summary>Flow에 참조 이미지가 없을 때</summary>

Python 3.11 이상에서 다음 명령으로 첫 캔버스와 프롬프트를 만듭니다. 픽셀 복원을 실행하는 환경에도 같은 Python 패키지가 필요합니다. Bridge만 실행하는 PC에는 외부 패키지가 필요 없습니다.

```powershell
$env:PIXELBANANA_LAB = (Resolve-Path ".\ports\chatgpt\pixelbanana\scripts\pixelbanana\lab").Path
$env:PIXELBANANA_WORK = Join-Path $env:TEMP "pixelbanana-first-icon"
python -m pip install -r "$env:PIXELBANANA_LAB\requirements.txt"
python "$env:PIXELBANANA_LAB\tools\gemini_pixel.py" prep first_icon 32 "a small violet potion bottle" --kind object
```

Flow에 출력된 `canvas` PNG를 첨부하고 `prompt` 텍스트 파일의 내용을 입력합니다. 모델과 비용을 확인한 뒤 한 번 생성합니다. 가운데 도끼가 물약으로 교체되고 배경이 단색인지 확인한 후 결과의 편집 화면 URL을 사용합니다. 이 단계는 수동이며 새 환경에서의 전체 재현은 아직 검증하지 않았습니다.

</details>

### Bridge 실행하기

이미 자동 실행 중이면 이 단계를 건너뜁니다. 아래 두 경로는 실제 Chrome 다운로드 폴더와 Drive 수신함에 맞게 바꿉니다. 두 폴더는 미리 존재해야 합니다.

```powershell
$downloads = Join-Path $HOME "Downloads"
$inbox = "G:\My Drive\PixelBanana-Flow-Inbox"
python .\ports\chatgpt\bridge\bridge.py --source "$downloads" --inbox "$inbox" --prefix "PixelBanana-"
```

`Watching`과 `Copying only`가 표시되면 창을 열어 둔 상태에서 위의 물약 요청을 실행합니다. 직접 시작한 Bridge는 Ctrl+C로 종료합니다.

> **복사 범위** — 감시 폴더에서 `PixelBanana-`로 시작하는 기존 PNG, WebP, JPEG도 복사될 수 있습니다. 전용 폴더를 권장합니다. 원본은 삭제하지 않습니다.

### 결과가 나오지 않을 때

| 증상 | 확인할 항목 |
|---|---|
| 생성이 시작되지 않음 | Chrome 연결, Flow 로그인, 편집 화면 URL, 모델과 크레딧 표시 |
| 다운로드 후 수신함이 비어 있음 | 파일명 접두사, 실제 다운로드 위치, Bridge의 `Copied` 로그, Drive 동기화 상태 |
| 120초 안에 결과를 찾지 못함 | 스킬에 등록된 수신함과 작업 ID를 확인합니다. 가장 최근 파일을 임의로 사용하지 않습니다. |
| 격자 검사를 통과했지만 그림이 잘림 | 미리보기에서 가장자리를 확인하고 “병 전체가 중앙 26칸 안에 들어오도록 다시 그려줘”처럼 요청합니다. |


## 기여 범위

- 원작자 pkid9212가 Claude Code에서 Chrome과 Gemini를 제어해 캔버스를 업로드하고 결과를 다운로드하는 흐름, 격자 생성·복원, 팔레트 정리, 애니메이션 도구를 만들었습니다.
- 이식판은 ChatGPT와 PC가 같은 파일 시스템을 쓰지 않는 문제를 다룹니다. Google Flow 결과를 지정된 파일명으로 내려받고, PC의 감시 프로그램이 Drive에 복사하면 ChatGPT가 작업 ID와 새 파일 ID를 대조해 회수합니다. 개발 과정에 AI 도구를 사용했습니다.
- 폴더 안에는 포팅된 원작 코드도 포함됩니다. 원작에 기여할 때는 엔진 중복을 줄이는 패치와 독립 배포 방식 중 유지관리자가 선호하는 방식을 먼저 확인합니다.

## 실제 검증

한 환경에서 기존 참조로 32×32 투명 PNG 두 종류를 만들었습니다. 상자는 가로·세로 격자 정합률 98.6%와 100%, 물약은 100%와 100%였습니다. 첫 물약은 자동 검사를 통과했지만 세로 34칸으로 잘렸습니다. 시각 검토 후 한 번 다시 생성했습니다. 새 격자 업로드와 다른 PC에서의 재현, Flow 애니메이션은 검증하지 않았습니다. 각 요청의 화면에는 0크레딧이 표시됐습니다. 사용 가능 여부와 한도는 계정별로 확인해야 합니다.

이 사본의 Bridge는 연구랩에서 작성한 소스입니다. PC에서 별도로 설치된 자동 실행 설정과 실행 파일의 동일성은 확인하지 않았습니다.

[유사 구현 및 검토 체크리스트](REVIEW.md)
