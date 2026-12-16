"""파일 무결성 검사기 (MD5 / SHA-1 / SHA-256)

  python integrity.py hash   <파일> [-a md5|sha1|sha256]   파일의 해시값 출력
  python integrity.py verify <파일> <해시값>               파일이 입력한 해시값과 맞는지 검사

verify는 해시값 길이로 방식을 알아낸다.
해시값은 16진수와 Base64(Microsoft 업데이트 카탈로그 등) 형식을 모두 받는다.
종료 코드: 0 = 정상(일치), 1 = 불일치, 2 = 오류
"""
import argparse
import base64
import hashlib
import sys
from pathlib import Path

ALGORITHMS = {"md5": "MD5", "sha1": "SHA-1", "sha256": "SHA-256"}
DEFAULT_ALGORITHM = "sha256"


def hash_file(path, algorithm):
    digest = hashlib.new(algorithm)
    with open(path, "rb") as f:
        while chunk := f.read(1024 * 1024):
            digest.update(chunk)
    return digest.hexdigest()


def parse_hash(text):
    """입력한 해시값을 (해시 방식, 16진수 소문자)로 바꾼다. 해시값이 아니면 ValueError."""
    text = text.strip()
    try:
        if len(text) in (32, 40, 64):
            raw = bytes.fromhex(text)
        else:
            unpadded = text.rstrip("=")
            raw = base64.b64decode(unpadded + "=" * (-len(unpadded) % 4), validate=True)
    except ValueError:
        raw = b""
    algorithm = {16: "md5", 20: "sha1", 32: "sha256"}.get(len(raw))
    if not algorithm:
        raise ValueError("MD5, SHA-1, SHA-256 해시값 형식이 아닙니다.")
    return algorithm, raw.hex()


def verify(path, expected):
    algorithm, expected = parse_hash(expected)
    actual = hash_file(path, algorithm)
    if actual == expected:
        print(f"일치 ({ALGORITHMS[algorithm]})")
        return 0
    print(f"불일치 ({ALGORITHMS[algorithm]})\n  입력한 값: {expected}\n  실제 값:   {actual}")
    return 1


def main():
    # 출력을 파일로 넘길 때 콘솔 인코딩에 없는 글자가 있어도 멈추지 않게 한다.
    sys.stdout.reconfigure(errors="replace")
    sys.stderr.reconfigure(errors="replace")

    parser = argparse.ArgumentParser(description="파일 무결성 검사기")
    commands = parser.add_subparsers(dest="command", required=True)
    hash_cmd = commands.add_parser("hash", help="파일의 해시값 출력")
    verify_cmd = commands.add_parser("verify", help="파일이 입력한 해시값과 맞는지 검사")
    for cmd in (hash_cmd, verify_cmd):
        cmd.add_argument("file", type=Path, help="검사할 파일")
    hash_cmd.add_argument("-a", "--algorithm", choices=ALGORITHMS, default=DEFAULT_ALGORITHM,
                          help=f"해시 방식 (기본: {DEFAULT_ALGORITHM})")
    verify_cmd.add_argument("expected", help="비교할 해시값")
    args = parser.parse_args()

    try:
        if args.command == "hash":
            print(hash_file(args.file, args.algorithm))
            return 0
        return verify(args.file, args.expected)
    except ValueError as e:
        print(e, file=sys.stderr)
        return 2
    except OSError as e:
        print(f"파일을 읽을 수 없습니다: {e}", file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
