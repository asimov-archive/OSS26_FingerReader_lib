# 팀 규칙(Team Rules)

이 규칙은 라이브러리 레포(OSS26_FruitNinja)와 앱 레포(OSS26_FingerSlash)에 똑같이 적용한다.
"반드시"로 적힌 항목을 어긴 PR은 머지하지 않는다.

(These rules apply equally to the library repo and the app repo. A PR that breaks a "must" item is not merged.)

## 0. 작업 흐름(Workflow)

모든 변경은 아래 순서를 따른다. `main`에 들어가는 길은 PR뿐이고, PR은 반드시 이슈에서 시작한다.

이슈 → 브랜치 → 커밋 → PR(이슈 연결) → 리뷰·승인 → Squash and Merge

(Every change follows this order. The only way into `main` is a PR, and every PR starts from an issue.)

- 모든 작업은 이슈에서 시작한다. 새 이슈를 만들거나 기존 이슈를 맡은(assign) 뒤 브랜치를 만든다.
- 모든 개발은 `main`이 아닌 별도 브랜치에서 한다.
- 예외는 없다. 긴급 수정과 오타 수정도 PR로 한다.

- All work starts from an issue. Create a new issue or get assigned an existing one, then create a branch.
- All development happens on a separate branch, not on `main`.
- There are no exceptions. Urgent fixes and typo fixes also go through a PR.

## 1. 풀 리퀘스트(PR) 규칙(Pull Request Rules)

- PR 하나는 **이슈 하나를 주로 다룬다**. 기능 하나, 버그 수정 하나, 또는 특정 작업 하나에만 집중한다.
- PR 변경 줄 수는 **150줄 이하**로 한다(추가+삭제, GitHub Files changed 기준).
- 150줄 초과는 특수한 경우만 허용한다: 자동 생성 파일, 파일 이동·이름 변경, 에셋·데이터 파일, 나눌 수 없는 규칙·설정 변경. PR 본문 `크기 예외:`에 이유를 적고, 리뷰어가 나눌 수 있다고 보면 나눈다.
- 한 사람이 동시에 열어 둘 수 있는 PR은 **최대 3개**다(쌓인 PR 포함). 3개가 열려 있으면 새 PR을 올리기 전에 다른 팀원의 PR을 먼저 리뷰한다.
- PR을 올리면 **카카오톡에 리뷰를 요청**한다: PR 링크와 무엇을 하는지 한두 줄. 48시간 안에 리뷰가 없으면 다시 알리고 다른 리뷰어를 요청한다.
- 리뷰가 개발보다 느리면 PR을 쌓아서(stacked PR) 올린다. 아래 PR부터 순서대로 머지한다.
- PR 제목과 설명은 **한국어**로 쓰고, 제목은 커밋 규칙의 `type: 설명` 형식을 따른다.
- 모든 PR은 **PR 템플릿**(`.github/PULL_REQUEST_TEMPLATE.md`)의 항목을 모두 채운다. 해당 없는 항목은 "없음"으로 적고 지우지 않는다.
- 모든 PR은 **이슈를 하나 이상 연결**한다. 이슈를 끝내면 `Closes #N`, 일부만 하면 `Refs #N`. 연결 없는 PR은 머지하지 않는다.
    - `Refs #N`일 때는 남은 작업을 PR에 적는다.
    - 자동 닫힘은 `main`에 머지될 때만 동작한다. 쌓인 PR은 아래 PR이 머지되어 대상이 `main`으로 바뀐 뒤 닫힌다.
- PR 설명에는 다음을 적는다.
    - **무엇을** 바꿨는지, **왜** 바꿨는지(이슈의 요구사항)
    - **테스트 방법**: 실행한 명령, 입력, 기대한 결과, 실제 결과
    - 검토했다가 버린 다른 방법과 남은 질문(있으면)
- 작성자는 PR을 올리기 전에 자기 diff를 한 줄씩 읽고, 모든 줄을 설명할 수 있어야 한다.
- `main` 브랜치에 직접 push하지 않는다.

- One PR **mainly addresses one issue** and focuses on one feature, one fix, or one task.
- A PR changes **150 lines or fewer** (additions + deletions, as counted in GitHub's Files changed).
- More than 150 lines is allowed only in special cases: generated files, file moves or renames, asset or data files, and rule or config changes that cannot be split. Give the reason under `크기 예외:` in the PR description; if a reviewer thinks it can be split, split it.
- One person can have **at most 3 open PRs** at a time (stacked PRs included). With 3 open, review a teammate's PR before opening a new one.
- After opening a PR, **request a review on KakaoTalk** with the PR link and one or two lines on what it does. If there is no review within 48 hours, remind the team and ask for another reviewer.
- If review is slower than development, stack PRs and merge them bottom-up.
- Write PR titles and descriptions in **Korean**; the title uses the `type: description` commit format.
- Every PR fills in every section of the **PR template**. Write "없음" for sections that do not apply; do not delete them.
- Every PR **links at least one issue**: `Closes #N` if it finishes the issue, `Refs #N` if it does part of it (list what remains). A PR with no linked issue is not merged. Auto-close only happens on merge into `main`.
- The description states **what** changed, **why** (the issue requirement), **how it was tested** (command, input, expected result, actual result), and rejected alternatives or open questions if any.
- The author reads every line of their own diff before opening the PR and can explain every line.
- Do not push directly to `main`.

## 2. 코드 리뷰 규칙(Code Review Rules)

- 모든 PR은 머지 전에 **작성자가 아닌 팀원 최소 1명의 승인**을 받아야 한다. 승인은 사람이 한다. AI 리뷰는 참고용이다.
- 리뷰어는 **48시간 이내**에 피드백을 준다. 못 하면 팀에 알리고 다른 리뷰어를 요청한다.
- 리뷰어는 다음을 확인한다.
    1. 이슈의 요구사항을 **모두**, 그리고 **그것만** 했는가
    2. 테스트나 실행 결과 같은 **확인 가능한 근거**가 있는가 (필요하면 직접 실행한다)
    3. 코드와 문서(docstring, README)를 팀원이 이해할 수 있는가
- 리뷰 코멘트는 아래 접두어를 붙이고, 특정 줄이나 동작을 가리키며 **왜** 문제인지 적는다.
    - `blocking:` 머지 전에 반드시 고칠 것
    - `question:` 이유 설명 요청
    - `suggestion:` 개선 제안 (선택)
    - `nit:` 사소한 다듬기 (선택)
- 승인할 때는 **무엇을 확인했는지** 한두 줄로 적는다. 예: "pytest 통과 확인, 빈 리스트 입력도 직접 실행해 봄"
- 작성자는 모든 코멘트에 답하고, 수정은 같은 브랜치에 push한 뒤 재리뷰를 요청한다.
- 새 push가 있으면 기존 승인은 자동으로 취소된다. 리뷰어는 **마지막 push 이후의 diff**를 확인하고 다시 승인한다.
- 같은 문제로 **두 번 주고받아도 합의가 안 되면** 세 번째 팀원을 리뷰에 부른다.
- 모든 리뷰 스레드가 해결(resolve)되지 않았거나, 실패한 테스트·머지 충돌이 있으면 머지하지 않는다.
- 리뷰어는 건설적이고 정중하게 피드백한다.

- Every PR needs **at least one approval from a team member other than the author**. A person approves; AI review is advisory only.
- Reviewers respond within **48 hours**, or tell the team and ask for another reviewer.
- Reviewers check: (1) does it do all of the issue and only that, (2) is there verifiable evidence (run it if needed), (3) can a teammate understand the code and docs.
- Review comments use a prefix (`blocking:`, `question:`, `suggestion:`, `nit:`), point to a specific line or behavior, and say why it matters.
- An approval states in one or two lines what was checked.
- The author replies to every comment, pushes fixes to the same branch, and requests re-review.
- A new push dismisses existing approvals. Reviewers check the diff **after the last push** and approve again.
- After two unresolved rounds on the same point, invite a third teammate.
- No merge until every review thread is resolved, tests pass, and there are no merge conflicts.
- Give constructive and respectful feedback.

## 3. 머지 규칙(Merge Rules)

- 승인을 받은 뒤 머지는 PR 작성자가 아닌 다른 팀원이 한다.
- **Squash and Merge**를 사용한다. 머지 담당자는 커밋 제목과 본문을 5번 규칙에 맞게 정리한다.
- PR을 머지한 사람은 바로 원격 브랜치를 삭제한다(저장소 설정 "Automatically delete head branches" 사용).
- 작성자는 PR이 머지된 것을 확인한 뒤 로컬 브랜치도 정리한다: `git switch main` → `git pull` → `git fetch --prune` → `git branch -D <브랜치>`.
    - Squash and Merge는 커밋을 새로 만들기 때문에 `-d`는 "not fully merged"로 실패한다. 그래서 `-D`를 쓴다. `-D`는 확인 없이 지우므로 머지 여부를 먼저 확인한다.
- 머지하지 않고 닫은 PR의 브랜치도 더 쓰지 않으면 삭제한다.
- 다른 팀원도 `git switch main && git pull`로 최신 상태를 받는다.
- `main` 브랜치는 항상 안정적인 상태로 유지하고, 절대 force-push하지 않는다.
- 두 레포 모두 `main`에 ruleset을 적용한다: PR 필수, 승인 1명, 새 push 시 승인 취소, 마지막 push 이후 승인, 리뷰 스레드 해결 필수, force-push 차단.
- ruleset 우회(bypass)는 누구에게도 허용하지 않는다(관리자 포함).

- After approval, a team member other than the author merges.
- Use **Squash and Merge**; the merger edits the commit title and body to follow rule 5.
- The person who merges deletes the remote branch right away (enable the repo setting "Automatically delete head branches").
- After confirming the PR is merged, the author cleans up the local branch: `git switch main` → `git pull` → `git fetch --prune` → `git branch -D <branch>`. Squash and Merge creates a new commit, so `-d` fails with "not fully merged"; `-D` deletes without that check, so confirm the merge first.
- Delete the branch of a PR closed without merging, too, once it is no longer needed.
- Other members run `git switch main && git pull` to stay up to date.
- Keep `main` stable and never force-push to it.
- Both repos apply a ruleset to `main`: PR required, 1 approval, dismiss approvals on new push, approval after the last push, all review threads resolved, force pushes blocked.
- Nobody can bypass the ruleset, admins included.

## 4. 브랜치 이름 규칙(Branch Naming Rules)

- 브랜치 하나는 이슈 하나를 다룬다. 항상 최신 `main`에서 만든다 (쌓인 PR은 아래 브랜치에서).
- 이름은 아래 형식으로 통일한다.

(One branch per issue, created from the latest `main`, or from the branch below for stacked PRs.)

- `feature/description` — 새 기능(New features)
- `fix/description` — 버그 수정(Bug fixes)
- `docs/description` — 문서(Documentation)
- `test/description` — 테스트(Tests)
- `chore/description` — 유지보수 작업(Maintenance tasks)

예시(Example): `feature/user-login`

- 다른 사람이 이미 받았을 수 있는 커밋(push한 커밋)은 rebase하지 않는다.
- (Do not rebase commits you have already pushed.)

## 5. 커밋 메시지 규칙(Commit Message Rules)

- 커밋 템플릿 `.gitmessage`를 쓴다. 각자 한 번 실행: `cp .gitmessage .git/gitmessage` → `git config commit.template .git/gitmessage`
    - 상대 경로 `.gitmessage`는 지금 체크아웃한 브랜치에서 찾기 때문에, 이 파일이 없는 브랜치에서는 `git commit`이 실패한다. 그래서 `.git/` 안에 복사해 둔다. `.gitmessage`가 바뀌면 `cp`를 다시 실행한다.

- Use the commit template `.gitmessage`. Each member runs once: `cp .gitmessage .git/gitmessage` → `git config commit.template .git/gitmessage`
    - A relative `.gitmessage` path is looked up on the current branch, so `git commit` fails on branches without the file. Copying it into `.git/` avoids that. Re-run `cp` when `.gitmessage` changes.

### 첫 줄(Subject)

커밋 메시지 첫 줄은 `type: 짧은 설명` 형식으로 쓴다. `type` 접두어는 영어로 쓰고, 설명은 **한국어**로 짧고 명확하게 쓴다.

(The first line uses the format `type: short description`. Keep the `type` prefix in English, and write the description in **Korean**, short and clear.)

예시(Examples):

- `feat: 로그인 기능 추가`
- `fix: 로그인 오류 수정`
- `docs: README 업데이트`
- `test: 로그인 테스트 추가`
- `refactor: 인증 코드 단순화`
- `chore: 패키지 설정 변경`

### 본문(Body)

- `feat`, `fix`, `refactor` 커밋은 **본문을 반드시 쓴다.** `docs`, `test`, `chore`는 변경이 작으면 첫 줄만 써도 된다.
- 첫 줄 다음에 빈 줄을 하나 두고 본문을 쓴다.
- 본문에는 다음을 적는다.
    - **변경 파일**: 생성·수정·삭제한 파일 경로와, 무엇을 어떻게 바꿨는지
    - **함수 요약** (함수를 추가하거나 동작을 바꾼 경우): 입력, 출력, 예외
    - **관련 이슈**: 본문 마지막 줄에 `Refs #N` (이슈를 끝내는 커밋이면 `Closes #N`)
- 본문은 한국어로 쓰고, 한 줄은 72자 이내를 권장한다.

- `feat`, `fix`, and `refactor` commits **must include a body.** For small `docs`, `test`, and `chore` changes, the first line alone is enough.
- Leave one blank line after the first line, then write the body.
- The body must include:
    - **Changed files**: paths of files created, updated, or deleted, and what was changed and how
    - **Function summary** (when a function is added or its behavior changes): inputs, outputs, and exceptions
    - **Related issue**: `Refs #N` on the last line of the body (`Closes #N` if the commit finishes the issue)
- Write the body in Korean, keeping lines under about 72 characters.

예시(Example):

    feat: 손끝 좌표를 화면 픽셀 좌표로 변환하는 track_fingertip 구현

    변경 파일
    - src/fruit_ninja/core.py (수정): track_fingertip 구현, 입력 검증 추가
    - src/fruit_ninja/__init__.py (수정): track_fingertip 공개 API에 추가

    함수 요약: track_fingertip(x, y, width, height)
    - 입력: 정규화 좌표 x, y (0~1), 화면 크기 width, height (픽셀)
    - 출력: (px, py) 픽셀 좌표 튜플, 화면 밖으로 나가지 않게 제한
    - 예외: 좌표가 0~1 밖이거나 크기가 0 이하이면 ValueError

    Refs #12

### 스쿼시 머지 메시지(Squash merge message)

- Squash and Merge 시 `main`에 남는 커밋 메시지는 **PR 제목**과 머지 담당자가 입력한 본문이다.
- 따라서 PR 제목도 `type: 설명` 형식을 따르고, 머지 담당자는 위 본문 규칙에 맞게 본문을 정리해 머지한다.
- 본문 끝에 `Closes #번호` 또는 `Refs #번호`를 남긴다.

- With Squash and Merge, the commit on `main` uses the **PR title** and the body entered by the person merging.
- PR titles must therefore follow the `type: description` format, and the merger should edit the body to follow the rules above.
- Keep `Closes #N` or `Refs #N` at the end of the body.

## 6. 이슈 규칙(Issue Rules)

- 이슈 하나는 작업 하나다 (버그 하나, 기능 하나, 질문 하나). 이슈 템플릿을 사용한다.
- 제목은 목록만 보고도 알 수 있게 한 줄로 쓴다. "버그", "수정" 같은 제목은 쓰지 않는다.
- 버그 이슈: 기대 동작, 실제 동작, 재현 방법, 환경(OS, Python 버전)
- 기능 이슈: 해결할 문제를 먼저, 그다음 제안하는 변경, 완료 조건
- 만들 때 담당자(assignee)와 라벨(bug, enhancement, documentation, question)을 지정한다.
- 다른 레포의 이슈는 `owner/repo#번호`로 연결한다.

- One issue is one unit of work. Use the issue templates.
- The title is understandable from the list alone.
- Bug: expected behavior, actual behavior, steps to reproduce, environment. Feature: the problem first, then the proposed change and the done condition.
- Set an assignee and a label when opening it.
- Link issues across repos with `owner/repo#N`.

## 7. 팀 소통 규칙(Team Communication Rules)

- 일상적인 소통과 간단한 질문은 **카카오톡**을 사용한다.
- 작업, 버그, 기능 요청은 **GitHub Issues**로 관리한다.
- 카카오톡에서 정한 기술적 결정은 관련 이슈나 PR에 요약해 남긴다. GitHub에 없는 결정은 결정이 아니다.
- 작업이 늦어지거나 막히면 최대한 빨리 팀에 알리고, 해당 이슈에도 적는다.

- Use **KakaoTalk** for daily communication and quick questions.
- Use **GitHub Issues** to track tasks, bugs, and feature requests.
- Summarize any technical decision made on KakaoTalk in the related issue or PR.
- Tell the team as early as possible if a task is delayed or blocked, and note it on the issue.

## 8. AI 사용 규칙(AI Usage Rules)

- **모든 PR**에 `## AI use` 항목을 쓴다(수업 형식). AI를 쓰지 않았으면 "없음"이라고 쓴다. 비워 두지 않는다.
  (수업 규칙: 빈 항목은 해당 PR 작성자 기여 0점, 팀 점수 감점)
- 아래 네 가지를 두세 줄로 적는다. "ChatGPT 사용"처럼 쓰면 빈 항목으로 본다.
    - **도구**: 어떤 AI, 어떤 제품
    - **위치**: 파일, 함수, 줄 범위
    - **방식**: 생성, 자동완성, 리팩터링, 설명, 리뷰 중 무엇
    - **직접 한 것**: 내가 고치거나 지우거나 확인한 것
- 코드 생성 없이 설명만 받은 경우도 적는다.
- AI가 만든 코드는 제출자가 직접 검토하고, 이해하고, 테스트한다. 설명할 수 없는 코드는 제출하지 않는다.
- AI가 쓴 함수는 실제로 쓰는 라이브러리 버전에 그 함수가 있는지 확인한다.
- PR 승인은 사람만 한다.
- 민감한 정보, 인증 정보, 비공개 데이터를 AI 도구와 공유하지 않는다.

- **Every PR** has an `## AI use` section (the course format). Write "없음" if no AI was used; never leave it blank.
- State four facts in two or three lines: **tool**, **where** (files, functions, lines), **how** (generated, completed, refactored, explained, reviewed), and **what you changed or verified yourself**. "Used ChatGPT" counts as blank.
- Explanation-only use is also disclosed.
- The submitter reviews, understands, and tests all AI output. Never submit code you cannot explain.
- Check that functions the AI used exist in the library version we actually use.
- Only people approve PRs.
- Never share sensitive information, credentials, or private data with AI tools.

## 9. 보안과 파일 규칙(Security and File Rules)

- 토큰, 비밀번호, API 키(TestPyPI 토큰 포함)는 레포, 커밋, PR, 이슈, **카카오톡** 어디에도 올리지 않는다. 비밀번호 관리자에 보관한다.
- 키가 한 번이라도 올라가면 지우는 것으로는 부족하다. 즉시 폐기하고 새로 발급한 뒤 팀에 알린다.
- 생성된 파일(`.venv/`, `dist/`, `build/`, `site/`, `__pycache__/`, `*.egg-info/`)과 편집기 설정은 커밋하지 않는다. `.gitignore`에 넣는다.
- 큰 데이터, 영상, 모델 파일은 커밋하지 않는다. 필요한 샘플 입력만 작게 넣는다.

- Never put tokens, passwords, or API keys (including the TestPyPI token) in the repo, commits, PRs, issues, or **KakaoTalk**.
- If a key is ever pushed, deleting it is not enough: revoke it, issue a new one, and tell the team.
- Never commit generated files or editor settings; keep them in `.gitignore`.
- Do not commit large data, video, or model files; only small sample inputs.

## 10. 두 레포와 의존성 규칙(Two Repos and Dependencies)

- 처리 코드(손 인식, 좌표 변환 등)는 **라이브러리 레포에만** 둔다. 앱 레포는 라이브러리를 `pip install`해서 import한다. 파일을 복사하지 않는다.
- 앱에 필요한 기능이 라이브러리에 없으면 라이브러리 레포에 이슈를 만들고, 앱 이슈에서 `owner/repo#번호`로 연결한다.
- 새 의존성을 추가할 때는 `pyproject.toml`의 `dependencies`(최소 버전 `>=`)와 README 의존성 섹션(라이선스 포함)을 같은 PR에서 고친다.
- GPL 계열 의존성은 머지 전에 교수님과 상의한다. 가능하면 MIT, BSD, Apache 라이선스 대안을 쓴다.

- Processing code lives **only in the library repo**. The app installs the library with `pip install` and imports it; never copy its files.
- If the app needs something the library lacks, open a library issue and link it from the app issue.
- A new dependency updates `pyproject.toml` (`>=` minimum version) and the README dependency section (with its license) in the same PR.
- Talk to the instructor before merging any GPL dependency.

## 11. 테스트와 문서 규칙(Tests and Documentation)

- 라이브러리의 공개 함수를 추가하거나 동작을 바꾸는 PR은 **같은 PR에** pytest 테스트를 넣는다.
    - 최소: docstring 예시(정상 입력) 하나
    - 권장: 경계 입력 하나, docstring `Raises`에 적은 예외마다 `pytest.raises` 하나
    - 테스트는 `tmp_path`를 쓰고 레포 안에 파일을 만들지 않는다.
- 앱 레포는 화면 없이 실행할 수 있는 부분을 테스트한다.
- 모든 공개 함수는 Google 형식 docstring(요약, Args, Returns, Raises, Examples)을 가진다.
- 동작이 바뀌면 docstring과 README를 같은 PR에서 고친다.
- PR을 올리기 전에 `pytest`를 로컬에서 실행하고 결과를 PR에 적는다. CI가 있으면 초록색일 때만 머지한다.

- A PR that adds or changes a public library function includes pytest tests in the **same PR**: at least the docstring example; ideally one boundary input and one `pytest.raises` per `Raises` entry. Tests use `tmp_path`.
- The app repo tests what can run without a display.
- Every public function has a Google-style docstring.
- When behavior changes, update the docstring and README in the same PR.
- Run `pytest` locally before opening the PR and paste the result. If CI exists, merge only when it is green.

## 12. 릴리스 규칙(Release Rules)

- 버전은 `MAJOR.MINOR.PATCH`(0.y.z부터)를 따르고, `pyproject.toml`의 버전 변경은 PR로 한다.
- `pyproject.toml` 버전, Git 태그(`v` + 버전), TestPyPI 버전은 항상 같은 숫자다.
- 태그와 업로드는 팀장이 한다. 순서: `main`에서 테스트 통과 → 태그 push → GitHub Release(자동 생성 노트) → `dist/` 다시 빌드 후 업로드.
- 업로드 후 다른 팀원이 새 가상환경에서 그 버전을 설치하고 README 예제를 실행해 확인한다.
- 앱 레포는 확인된 라이브러리 버전을 최소 버전으로 지정한다.

- Versions follow `MAJOR.MINOR.PATCH` (starting at 0.y.z); version bumps go through a PR.
- The `pyproject.toml` version, the Git tag (`v` + version) and the TestPyPI version are always identical.
- The team leader tags and uploads: tests pass on `main` → push tag → GitHub Release with generated notes → rebuild `dist/` and upload.
- Another member installs that version in a fresh venv and runs the README example.
- The app pins the verified library version as its minimum.

## 13. 동의 및 개정(Agreement and Updates)

- 이 규칙은 팀원 전원이 동의한 뒤에 적용한다.
- 이 규칙은 이 문서를 바꾼 PR이 `main`에 머지된 날부터 적용한다. 그 전에 연 PR은 기존 규칙을 따른다.
- 규칙을 바꿀 때는 PR을 통해 논의하고, **팀원 전원**이 PR에 승인하거나 동의 코멘트를 남긴 뒤 머지한다.
- 규칙은 라이브러리 레포의 이 파일이 원본이다. 바뀌면 앱 레포의 사본도 같은 날 맞춘다.
- 이 규칙은 모든 팀원에게 똑같이 적용된다.

- All team members must agree on these rules before adoption.
- These rules apply from the day the PR that changed this file is merged into `main`. PRs opened before then follow the previous rules.
- Rule changes go through a PR and are merged only after **every member** approves or comments agreement.
- This file in the library repo is the source; update the app repo's copy the same day.
- These rules apply equally to every team member.
