# PortSim v1.2.1 Windows x64 다운로드

## 권장: 단일 ZIP 다운로드

[PortSim 1.2.1 배포 버전 릴리스](https://github.com/JaegeonRyu/PortSim/releases/tag/v1.2.1)에서 **PortSim-v1.2.1-Windows-x64.zip** 한 개를 받으세요.

[배포 ZIP 바로 다운로드](https://github.com/JaegeonRyu/PortSim/releases/download/v1.2.1/PortSim-v1.2.1-Windows-x64.zip)

ZIP 전체를 압축 해제하고 **StartPortSim.cmd**를 실행하면 됩니다. 아래 분할 파일 복원 절차는 Git 저장소에 보관한 사본을 이용할 때만 필요합니다.

## 대체: Git 저장소의 분할 ZIP 복원

대시보드와 Node.js가 포함된 배포본입니다. Unreal Editor나 Node.js를 별도로 설치하지 않아도 됩니다.

1. [패키징 브랜치 전체 ZIP](https://github.com/JaegeonRyu/PortSim/archive/refs/heads/codex/packaging-windows.zip)을 다운로드해 압축을 풉니다.
2. Releases 폴더에서 **RestorePackage.cmd를 더블클릭**합니다. 분할 파일 5개를 합쳐 원본 ZIP을 만들고 SHA-256을 검사한 뒤 압축을 풉니다.
3. 생성된 PortSim-v1.2.1-Windows-x64 폴더의 **StartPortSim.cmd**를 실행합니다. 시뮬레이션과 대시보드가 함께 실행됩니다.

이 폴더만 따로 받을 때는 .001~.005 5개 파일과 RestorePackage.cmd, RestorePackage.ps1을 모두 같은 폴더에 두세요. 복원에는 PowerShell을 사용하며 별도 압축 프로그램은 필요하지 않습니다.

ZIP이 일반 Git의 단일 파일 한도보다 크고, GitHub가 이 공개 포크에 새 LFS 객체 업로드를 허용하지 않아 90MiB 단위로 나눠 보관합니다. 분할 파일은 실제 ZIP 데이터이며 LFS 포인터가 아닙니다.

- 원본 ZIP 크기: **442,890,853바이트** (약 422.4MiB)
- SHA-256: 3333C2CEA2B1F2921C16793D8DCE5F3E1DC9CF4235EA255CB0A45C0F34BED226
- 실행 파일 소스 기준: 8a355b59ebdcf3058f7f057b48246ceee656d5ca

정상 동작을 확인한 바탕화면 폴더의 231개 파일을 담았습니다. 설정·문서·검증 결과도 포함하며, Ryu의 미커밋 AGV 배차 개선 작업은 제외했습니다. 폴더 안의 PortSim/Binaries, Config, Content, Scripts 구조를 유지하세요.
