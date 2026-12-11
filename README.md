# PixelBanana for ChatGPT · 비공개 검토본

[pkid9212의 PixelBanana Skills](https://github.com/pkid9212/pixelbanana-skills) 기반의 비공식 이식판입니다. 원작자와 공동 개발하거나 원작자가 승인한 배포판이 아닙니다. [기준 버전](https://github.com/pkid9212/pixelbanana-skills/tree/acab8217c0d7454c0efe533ebc512aebda4132c2) · [원본 MIT 고지](LICENSE) · [이식판 설치 방법 및 예제](ports/chatgpt/README.md)

![물약 확대](ports/chatgpt/examples/magic_potion_x8.png)

## 기여 범위

- 원작자 pkid9212가 Claude Code에서 Chrome과 Gemini를 제어해 캔버스를 업로드하고 결과를 다운로드하는 흐름, 격자 생성·복원, 팔레트 정리, 애니메이션 도구를 만들었습니다.
- 이식판은 ChatGPT와 PC가 같은 파일 시스템을 쓰지 않는 문제를 다룹니다. Google Flow 결과를 지정된 파일명으로 내려받고, PC의 감시 프로그램이 Drive에 복사하면 ChatGPT가 작업 ID와 새 파일 ID를 대조해 회수합니다. 개발 과정에 AI 도구를 사용했습니다.
- 폴더 안에는 포팅된 원작 코드도 포함됩니다. 원작에 기여할 때는 엔진 중복을 줄이는 패치와 독립 배포 방식 중 유지관리자가 선호하는 방식을 먼저 확인합니다.

## 실제 검증

한 환경에서 기존 참조로 32×32 투명 PNG 두 종류를 만들었습니다. 상자는 가로·세로 격자 정합률 98.6%와 100%, 물약은 100%와 100%였습니다. 첫 물약은 자동 검사를 통과했지만 세로 34칸으로 잘렸습니다. 시각 검토 후 한 번 다시 생성했습니다. 새 격자 업로드와 다른 PC에서의 재현, Flow 애니메이션은 검증하지 않았습니다. 각 요청의 화면에는 0크레딧이 표시됐습니다. 사용 가능 여부와 한도는 계정별로 확인해야 합니다.

이 사본의 Bridge는 연구랩에서 작성한 소스입니다. PC에서 별도로 설치된 자동 실행 설정과 실행 파일의 동일성은 확인하지 않았습니다.

[유사 구현 및 검토 체크리스트](REVIEW.md)
