# 06 · Git і Gerrit

Робоча папка містить поточні файли. Index містить підготовлений знімок. Commit фіксує знімок в історії. Гілка вказує на останній commit, HEAD зазвичай вказує на поточну гілку. `fetch` отримує зміни remote, `pull` отримує та інтегрує їх, а `push` надсилає локальні commits.

## Лабораторна з локальним remote

У новій копії тимчасової лабораторії виконай:

```bash
git_lab="$(mktemp -d)"
git init --bare -b main "$git_lab/remote.git"
git clone "$git_lab/remote.git" "$git_lab/client"
cd "$git_lab/client"
git config user.name 'BAD Student'
git config user.email 'student@example.test'
printf 'status=initial\n' > settings.txt
git add settings.txt
git diff --staged
git commit -m 'Add settings'
git push -u origin main
git switch -c change-status
printf 'status=feature\n' > settings.txt
git commit -am 'Change feature status'
git switch main
printf 'status=main\n' > settings.txt
git commit -am 'Change main status'
git push
git fetch origin
git merge change-status
```

Merge створить конфлікт. Прочитай `git status`, відредагуй файл до одного обраного значення, прибери маркери, виконай `git add settings.txt` і `git commit`. Зклонуй remote у другу папку і порівняй `git pull --ff-only` до й після публікації merge. Подивися граф командою `git log --oneline --graph --all`.

Далі створи локальну гілку від батька поточного коміту, зроби зміну в новому файлі, виконай `git rebase main` і порівняй хеші. Merge інтегрує історії, rebase відтворює коміти поверх іншої бази і змінює їхні ідентифікатори. `git show COMMIT:settings.txt` читає стару версію. `git restore --source=COMMIT -- settings.txt` копіює її в робочу папку. Для скасування вже опублікованої зміни використай `git revert`, який створює новий commit.

**Gerrit.** Review організовано навколо change із послідовними patch sets. У типовому workflow надсилання в `refs/for/main` відкриває review, а Change-Id допомагає прив’язати оновлений commit до того самого change. У вправі локально переглянь diff товариша або власний і залиш один коментар про коректність та один про тест.

[Pro Git](https://git-scm.com/book/en/v2) · [Workflow Gerrit](https://gerrit-review.googlesource.com/Documentation/intro-user.html)
