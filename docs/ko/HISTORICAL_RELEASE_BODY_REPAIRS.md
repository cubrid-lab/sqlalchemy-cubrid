# sqlalchemy-cubrid 과거 GitHub Release 설명 수정

이 절차는 이미 공개한 정식 Release의 본문을 검토하고 수정할 때 사용합니다. 태그와 제목, 게시일, 초안 및 사전 릴리스 상태, 첨부 자산, PyPI 배포본을 보존합니다.

## 읽기 전용 점검

1. 대상 태그의 코드와 병합된 PR 또는 커밋을 대조합니다. 기능, 보안, 업그레이드, 마이그레이션, 지원 범위, 작성자와 첫 기여 표기를 확인합니다.
2. 해당 버전의 `CHANGELOG.md` 수정안이 최종 커밋에서 CI와 독립 리뷰를 통과하고 병합되면 승인된 커밋 SHA를 기록합니다.
3. 검토한 `main` 커밋을 깨끗한 작업 디렉터리에 체크아웃합니다. GitHub CLI에는 기존 Release를 읽을 권한이 필요합니다.
4. 저장소 최상위 디렉터리에서 다음 명령을 실행합니다.

   ```sh
   python scripts/reconcile_historical_release_bodies.py --tag v1.12.4
   ```

   공개 본문과 원본에서 추출한 본문의 SHA-256 및 차이를 확인합니다. 게시 승인 전에 Release ID, 본문, 첨부 자산과 해시를 확인하고 GitHub API에서 받은 원본 JSON을 보관합니다.

## 별도 승인을 받은 본문 수정

권한 있는 관리자가 해당 Release를 단독으로 편집할 시간대를 기록하고, 본문 변경에 대한 독립 승인을 받은 뒤 실행합니다. 이 시간에는 GitHub 화면, API와 Actions를 통한 다른 편집도 중지합니다. GitHub의 Release PATCH에서는 비교와 갱신을 원자적으로 수행할 수 없습니다. `--exclusive-edit-window`는 관리자가 단독 편집을 확인했다는 표시입니다.

```sh
python scripts/reconcile_historical_release_bodies.py \
  --tag v1.12.4 --apply --approved-body-only --exclusive-edit-window \
  --source-sha <approved-40-character-main-SHA> \
  --expected-release-id <confirmed-existing-release-id> \
  --expected-remote-sha256 <dry-run-public-body-sha256> \
  --expected-canonical-sha256 <reviewed-extraction-sha256> \
  --backup-dir <secure-durable-backup-directory>
```

도구는 체크아웃 상태, 원본 커밋, 태그와 Release ID, 공개 상태, 승인 인수, 본문 해시와 백업 경로를 확인합니다. 원격 본문·메타데이터·자산이 달라졌거나 승인된 본문을 추출할 수 없으면 중단합니다.

수정 직전에 기존 JSON을 새 파일로 백업하고 디스크 기록을 완료한 뒤 Release를 다시 조회합니다. PATCH로는 본문만 바꿉니다. GitHub 문서상 수정 요청의 `make_latest` 기본값은 true이므로, 대상이 현재 Latest 릴리스가 아니면 `make_latest: "false"`도 함께 보냅니다. 마지막 GET에서 게시 본문과 Release 식별 정보, 자산을 다시 대조하고, 별도 조회로 Latest 릴리스가 수정 전과 같은지 확인합니다.

승인한 SHA는 로컬 `origin/main`에 포함돼 있어야 하므로 적용 전에 `git fetch origin`을 실행합니다.

일부 변경만 반영됐거나 재조회 검증에 실패했다면 먼저 원격 상태와 백업을 조사합니다. 기능 설명과 기여자 근거는 별도로 검토해야 합니다. 해당 버전의 추적 항목은 실제 게시와 원격 재검증을 마친 뒤 닫습니다.
