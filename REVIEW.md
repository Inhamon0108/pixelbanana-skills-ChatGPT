# 공개 전 검토 메모

## 유사 사례

- [PixelBanana Skills](https://github.com/pkid9212/pixelbanana-skills) 자체에 이미 브라우저를 통한 생성·회수와 격자 복원이 있습니다.
- [Dilantha-Wijesinghe/google-flow-mcp](https://github.com/Dilantha-Wijesinghe/google-flow-mcp)는 로그인한 Chrome에서 Flow 이미지 생성·다운로드를 지원합니다.
- [miyakejima/google-flow-mcp](https://github.com/miyakejima/google-flow-mcp)는 Flow 미디어 생성·회수와 로컬 파일 검증을 다룹니다.
- GitHub에서 pixelbanana fork:true, "pixelbanana-skills" in:readme fork:true, "pixelbanana" "ChatGPT" in:readme fork:true 및 원작 이슈·PR을 조회했습니다. Hahyuck, LEESANGTAK, sh-game-studio, NiniToto의 동명 저장소 README는 원작과 동일했습니다. 코드 전체가 같다는 뜻은 아닙니다. 해당 검색 범위에서는 PixelBanana와 ChatGPT, Drive의 작업별 매칭을 결합한 동일 구현을 발견하지 못했습니다. 최초 구현 주장은 피합니다.

## 승인 전 비공개 유지

- [ ] 원작 출처, 변경 내역, 저작권 고지와 예제 공개 여부 검토
- [ ] 전용 다운로드 폴더로 범위 제한 확인. 접두사가 같은 기존 이미지도 전송 대상입니다.
- [ ] 개인 주소는 저장소 외부 사본에서만 설정. 쿠키·토큰·기기 경로·작업 기록 제외
- [ ] 별도 PC에서 설치 재현, 잘림과 중복 파일 확인. 자동 검사만으로 잘림을 판정할 수 없습니다.
- [ ] 공개 승인을 받은 후 원작자에게 선택형 포트에 대한 의견 문의. 이 문서와 루트 README는 비공개 검토 전용입니다.
- [ ] 원작자와 협의가 되면 최신 공개 Fork에서 별도 브랜치를 만들고 필요한 변경만 반영. 비공개 검토 이력은 공개 브랜치로 옮기지 않습니다.

## 원작자에게 보낼 초안 · 미발송

안녕하세요, pkid9212님. PixelBanana의 격자 기반 복원과 브라우저 자동화 도구를 공개해 주셔서 감사합니다. 기존 도구를 ChatGPT 환경에서 사용하면서 PC의 Google Flow 다운로드 결과를 Drive를 통해 작업별로 회수하는 방식을 실험했습니다. 기존 참조를 사용한 32×32 아이콘 두 종류를 확인했습니다. Claude Code 사용 흐름을 유지하면서 선택형 포트 문서와 연결 도구를 별도로 기여해도 괜찮을까요? 별도 프로젝트로 유지하는 편을 선호하시면 그 방향을 따르겠습니다.
