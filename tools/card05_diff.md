# 하부수납장(PC 카드05) ↔ 모바일 옵션 대조표

PC 원본 기준 폴더: `SketchUp 2024\SketchUp\Plugins\vrz_lower_cabinet_step_final_v140` (자세한 내용은 `SOURCE.md`)
화면 구조: `docs\vrz_05_workflow.json` (`ui_tree`)
보조 원본: `ui\main_dialog.html` (선택창 항목·동작 규칙), `docs\vrz_json_card_shared_ui.json` (공통 토큰)
모든 파일은 위 2024 폴더 기준.
모바일: `index.html` 하부수납장 카드 (`groups` = channel / door / hinge / shelf)

## 1. 옵션 일치 (이름·항목 모두 확인됨)

| 구획 | PC | 모바일 |
|---|---|---|
| 치수 | W, D, H(읽기전용), Unlink | W, D, H(읽기전용), Unlink |
| Wood Channel | 유형 L/I/U, L W, L H, I W, I H (U는 하위 메뉴 없음) | 유형 L/I/U, L W, L H, I W, I H (U는 하위 메뉴 없음) |
| Door 개수 | 1~4EA | 1~4EA (폭 399 이하이면 1EA) |
| Door 상세 | D1~D4 각각 DW−, H−, DH, L/R, C/O | D1~D4 각각 DW−, H−, DH, L/R, C/O |
| Column Split | 도어 3개일 때 1+2 / 2+1 | 도어 3개일 때 1+2 / 2+1 |
| hinge | 마스터 체크, 개수 1~4EA, Custom Position, Top/Bottom, H1~ 직접 입력 | 마스터 체크, 개수 1~4EA, Custom Position, Top/Bottom, H1~ 직접 입력 |
| Shelf | 사용 체크, 개수 0~3EA, 전체 유형 MOVE/FIXED, 단별 상세 | 사용 체크, 개수 0~3EA, 전체 유형 MOVE/FIXED, 단별 W/D/유형 |

## 2. 차이 / 누락

1. **EP / Filler는 장 카드가 아니라 선택 부속이다.** PC 카드05 EP 행은 꺼져 있다. 모바일 장 카드에도 넣지 않는다. 선택 부속 화면의 제목·칸·기본값은 `docs/선택부속.md`가 맞다. 예전에 적었던 「EP / 휠라」「마감재 두께」「적용」은 지운 화면이다.
2. 헤더의 도움말 / 생성 / 업데이트 버튼은 SketchUp 전용이라 모바일에는 없음 (의도된 제외).
3. Front Preview 캔버스는 PC 전용. 모바일은 평면·입면·3D가 대신함 (의도된 제외).

## 3. 아래 표에서 이미 맞춘 것

도어 2개 이상의 L/R 숨김, 2도어·4도어 경첩, H Unlink 읽기 전용은 아래 「2024 원본 재검증」과 같다. 선택 부속은 이 파일에 다시 적지 않고 `docs/선택부속.json`만 고친다.

## 2024 원본 재검증 결과 (main_dialog.html / 하부수납장.md)

| 항목 | PC 2024 규칙 (줄 번호) | 모바일 |
|---|---|---|
| 가로 범위 | 200~1300, 399 이하는 도어 1개 고정 (21408~21427) | 일치 (200 / 1300 / 399 이하 1개 고정) |
| 도어 수 UI | 1개 고정이면 "1EA fixed" 표시, 선택창 숨김 (21717~21771) | 일치 (가로 ≤399mm 는 비활성 "1EA fixed" 표시, 그 외 1~4EA 선택) |
| 도어 2개 이상 | 퀵 행 L/R 숨김 (22719~22739) | 일치 (1개일 때만 표시) |
| 2도어 경첩 | 왼쪽 좌 · 오른쪽 우 고정 (하부수납장.md 237행) | 일치 (상세 L/R 숨김) |
| 4도어 경첩 | 좌·우·좌·우 기본 (239행) | 일치 (4EA 선택 시 좌/우/좌/우 확인) |
| H Unlink | `storage_body_height_unlinked`, 기본 회색 읽기 전용 (§0.1) | 일치 (readonly + Unlink) |
| 자동 등분 패널 | W/EP/DIV/HALF/D/H (§0.2) | 사용자 결정: 가져오지 않음 |


## EP / Filler 정정 (2024 원본 실측, 2026-12-07 선택 부속 재작성)

- PC 2024 `config.rb` `@@card_ep_filler_ui_enabled = false` → 카드05의 EP/Filler 행은 화면에서 숨김 (`body.vrz-card-epf-ui-off`, display:none).
- `params_parser.rb`는 이 값이 false이면 `ep_use`·`filler_use`를 항상 "no"로 덮어씀. 카드에서 입력해도 반영되지 않음.
- EP/Filler·걸레받이·상판은 PC 선택 씬에서만 만든다. 모바일도 같은 네 구역(EP / Filler, Wood Channel, Kickboard, Countertop)이다. 계약은 `docs/선택부속.json`.
- 하부수납장 카드 순서: W/D/H(Unlink) → Wood Channel → Door → hinge → Shelf (PC 실측과 동일, 모바일 4행).

## 크기 실측 (PC 384px 뷰포트 vs 모바일 384px)

| 항목 | PC | 모바일 |
|---|---|---|
| 카드 폭 | 300 (내용 270) | 330 |
| 행 높이 | 30 | 44 |
| 행 제목 글자 | 12px / 700 | 14.8px / 700 |
| 아이콘 | 14px | 16px |
| 컨트롤 높이·글자 | 22px / 12px | 터치용 크기 (커스텀 선택창) |
| 컨트롤 테두리 | 1px #98a3b3, 모서리 4px | 동일 |

모바일은 터치용으로 전체를 키운 기준 디자인이며, 이것이 앞으로 다른 하부장 이식 시 간격 기준.
