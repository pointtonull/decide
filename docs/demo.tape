# The demo GIF in the README: the yes/no screen, then the choose screen, each followed by its JSON answer.
# Rebuild from the repo root (needs `vhs` and a synced .venv):  vhs docs/demo.tape
# The made-up question and options are the README's own. The answers are written in a scratch directory, not here.
Output docs/demo.gif
Set Shell "bash"
Set FontSize 16
Set Width 1160
Set Height 480
Set Padding 24
Set TypingSpeed 40ms

Hide
Type "source .venv/bin/activate && cd $(mktemp -d) && export PS1='$ ' && clear"
Enter
Sleep 500ms
Show

Type "echo 'Is a week enough to try it?' | decide-yesno --output answer.json"
Sleep 600ms
Enter
Sleep 2500ms
Type "n"
Sleep 800ms
Type "cat answer.json"
Enter
Sleep 2s

Hide
Type "clear"
Enter
Show

Type "printf 'Where do we meet?\n- the office\n- the park\n- online\n' | decide-choose --output choice.json"
Sleep 600ms
Enter
Sleep 2500ms
Type "b"
Sleep 800ms
Type "cat choice.json"
Enter
Sleep 3s
