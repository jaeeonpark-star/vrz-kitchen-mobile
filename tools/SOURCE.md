# PC 원본 기준 위치 (이 한 곳만 사용)

```
C:\Users\user\AppData\Roaming\SketchUp\SketchUp 2024\SketchUp\Plugins\vrz_lower_cabinet_step_final_v140
```

- 사용자가 지정한 최신 원본. 모든 작업은 이 폴더만 기준으로 한다.
- **참조하지 않는 곳:** `SketchUp 2026`, `SketchUp 2027`(테스트용), `D:\박재언\vrz_lower_cabinet_step_final_v140.rb`(옛 단일 파일)

## 선택 부속 (모바일 계약, 2026-12-07)

화면을 바꿀 때 이 세 파일을 같이 고친다. 카드05 대조표보다 이 계약이 우선이다.

| 용도 | 경로 |
|---|---|
| 설명 | `docs\선택부속.md` |
| 키·기본값 | `docs\선택부속.json` |
| 읽는 표 | `docs\선택부속.html` |

PC 선택 씬 수치의 원본은 플러그인 `docs\vrz_json_card_shared_ui.json`의 `selection_scene_*`이다. 모바일 파일은 그 씬 중 전화에 넣은 범위만 적는다.

## 하부수납장(카드05)에서 보는 파일

| 용도 | 경로 (기준 폴더 아래) |
|---|---|
| 화면 구조(ui_tree) | `docs\vrz_05_workflow.json` |
| 공통 규격 토큰 | `docs\vrz_json_card_shared_ui.json` |
| 선택창 항목·동작 규칙·CSS | `ui\main_dialog.html` |
| 하부수납 규칙 | `storage_cabinet_rules.rb` |
| 생성 로직 | `cabinet_builder_storage.rb` |

## 작업 방식

- 스크립트에는 기준 폴더 경로를 한 번만 적고, 다른 경로는 받지 않는다.
- 작업을 시작할 때 위 파일의 수정 날짜를 확인하고, 바뀌었으면 대조표(`card05_diff.md`)를 다시 만든다.
