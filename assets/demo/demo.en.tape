# English version of the README animation (about 15 s). Re-record: ./record.sh
# Everything on screen is the real output of the scripts in this repo, run on synthetic samples.
Set Shell "bash"
Set FontFamily "Fira Code, Noto Sans Mono CJK SC"
Set FontSize 16
Set LineHeight 1.25
Set Width 1200
Set Height 800
Set Padding 24
Set Margin 0
Set WindowBar Colorful
Set BorderRadius 0
Set Theme "Catppuccin Mocha"
Set TypingSpeed 14ms
Set Framerate 20
Set CursorBlink false

Hide
Type "unset NO_COLOR FORCE_COLOR; export LANG=C.UTF-8 TERM=xterm-256color PS1='\[\e[1;35m\]❯\[\e[0m\] ' && cd $DEMO && clear"
Enter
Sleep 400ms
Show

# 1. preflight on a sample app with problems
Sleep 400ms
Type "python3 preflight.py BadMac.app --top 3"
Sleep 250ms
Enter
Sleep 5s

# 2. explain a rejection letter
Hide
Type "clear"
Enter
Sleep 300ms
Show
Sleep 150ms
Type "python3 explain.py rejection.txt | head -n 16"
Sleep 250ms
Enter
Sleep 4.6s

# 3. last frame: the install line
Hide
Type "clear"
Enter
Sleep 300ms
Show
Type@8ms '# install in one line, then tell your AI: "check my app before I submit it"'
Enter
Sleep 250ms
Type@8ms "git clone https://github.com/moastar01/mac-appstore-review-kit && mac-appstore-review-kit/install.sh all"
Sleep 2.6s
