# IntegrityChecker

파일의 해시값을 구하고, 배포처가 공개한 해시값과 맞는지 검사하는 Windows 프로그램입니다.

- MD5, SHA-1, SHA-256 지원
- 16진수와 Base64(Microsoft 업데이트 카탈로그 등) 표기를 모두 인식
- 해시 방식은 해시값 길이로 자동 판별

## 사용법

[Releases](../../releases)에서 `IntegrityChecker.exe`를 받아 실행합니다. Python은 필요 없습니다.

- **검사**: 파일을 고르고 해시값을 붙여 넣은 뒤 누르면 일치 여부를 보여 줍니다.
- **해시값 구하기**: 고른 해시 방식으로 파일의 해시값을 계산합니다.

## 명령줄

Python 3.8 이상에서 실행합니다.

```powershell
python integrity.py hash "C:\파일.zip" -a sha256
python integrity.py verify "C:\파일.zip" 해시값
```

## 빌드

```powershell
pip install pyinstaller
.\build.bat
```

결과는 `dist\IntegrityChecker.exe`에 생깁니다.

---

madeby.eunhuit
