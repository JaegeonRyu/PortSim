# STS 레일 거리 감지와 본체 간격 보호

## 확인한 원인

- `gantry_collision` 설정은 있었지만 STS 거리 관측이나 제어에 연결되지 않았다. 기존 `bCraneClear`는 화물 이송 경로 검사 결과였다.
- `CanSTSGantryMove`와 `CanSTSService`는 정상 운전 중 레일 간격 검사를 우회했다. 고장·재배정이 발생한 때만 검사가 켜졌다.
- 구동부의 `I==1` 검사도 수직축 전용 `else` 안에 있어 실제 수평축 적분에는 실행되지 않았다.
- 고정 25m 기준은 표시 모델보다 작았다. 현재 외형 메시들의 레일 방향 반폭은 13.75m다.

## 수정한 동작

`gantry_collision`을 레일축 양방향 가상 거리 감지로 사용한다. 같은 레일의 다른 STS 본체 위치와 외형 폭에서 가장 가까운 표면 간격을 계산한다. 화물이나 트롤리 경로의 여유와 분리한다. 작업 중뿐 아니라 공차 대기 중에도 설정된 센서 주기로 갱신한다.

외형 메시의 로컬 Y 경계를 읽어 본체 반폭을 정한다. 중심 간 최소 거리는 `max(25m, 두 반폭의 합 + 0.5m)`다. 현재 메시에서는 28m다. 정상 배차의 작업 구간 예약과 실제 갠트리 이동에 같은 기준을 적용한다. 센서에는 설정된 감지 범위와 안개 가시거리를 적용한다. 감지가 비활성화되거나 유효 범위를 확보하지 못하면 이동을 차단하며, 오래된 관측으로도 이동할 수 없다.

접근 속도 제한은 남은 거리 안에 `속도 × 반응시간 + 속도² / (2 × 레일 감속도)`가 들어가도록 계산한다. 상대 크레인의 접근 속도·정지 거리와 센서 최대 지연도 포함한다. 이 제한으로 먼저 감속하고, 실제 수평 구동 적분 직전에 거리 인터록을 다시 검사한다. 거리 대기는 기존 작업 시간 제한을 소모하지 않으며 정상 작업은 여유가 생기면 계속된다.

관제 데이터에는 `gantry_collision.value`, 센서 유효 여부와 `distance_m`, STS 관측의 `rail_clear`, `rail_sensor_valid`, `rail_sensor_age_seconds`, `rail_half_span_m`, `crane_distance_m`을 내보낸다. 거리 값은 중심 거리가 아니라 모델 표면 사이 거리다. 범위 안에 대상이 없으면 거리 필드를 생략한다.

이는 시뮬레이션의 양방향 가상 센서 모델이다. 제조사 인증 안전 거리나 실제 장착된 레이저의 빔·반사·사각지대 검증을 의미하지 않는다. 0.5m 여유, 25m 하한과 양방향 감지 배치는 모델 가정이다.

## 검증

- `PortSim.STS.RailAntiCollision`: 대기 중 거리 갱신, 양방향 접근 차단, 정상 운전의 레일 경계, 이탈 방향 허용, 오래된 관측·짙은 안개 차단, 외형 크기 반영을 검사한다. 두 크레인을 실제 갠트리 적분으로 서로 접근시켜 매 스텝 간격 유지, 양쪽 감속·대기와 현수 모델의 무고장을 검사한다.
- `PortSim.STS.CoordinatedTransfer`: 기존 20/40/45ft 화물, 바람, 장애물 및 순차 경로 이송의 회귀 검사다.
- 통합 운송의 `Validate`는 매 검사마다 모든 인접 STS 중심 간격을 외형 기준과 비교한다. 간격 위반은 `STS rail clearance violated`로 실패한다.

긴 운송 검사 중 기존 차고의 두 번째 대기 예약을 실제 안벽 대기 차량으로 오판하는 검사 오류도 확인했다. `bDepotStandbyReservation`은 차고에 정지한 공차이며 아직 `NextVehicles`를 소유하지 않는다. 해당 상태를 별도로 검사하되 정지 위치·무화물·경로 없음 조건을 확인한다. 배차나 차량 이동 정책은 변경하지 않는다.

2026-12-08 검증 결과: Editor Development 및 Win64 Shipping 빌드 성공. `RailAntiCollision`, 기존 `CoordinatedTransfer`와 `Recovery.EquipmentFailures` 자동 검사가 성공했다. 선박 3척·각 200개, 환경 시드 `-949517871`, NullRHI·고정 FPS 10의 120건 운송 검사도 `PORTSIM_SITE_PASS`로 완료됐다. 이 실행은 매 검사에서 위 레일 간격 불변 조건을 확인하며 혼합 규격·물리 적치·동시 운송·일시정지·E-stop·초기화를 포함한다. 한 시나리오의 기능 검증이며 전체 600건 완료나 모든 환경 조합을 검증했다는 의미는 아니다.

관련 로컬 로그는 `PortSim/Saved/Logs/STSRailNativeFinal.log`, `STSRailTwoMoving.log`, `STSRailTransferRegression.log`, `STSRailRecovery.log`, `STSRail120Complete.log`, `STSRailShippingBuild.log`에 있다. 중간 시험 실행 로그와 최종 성공 실행을 구분한다.
