#!/bin/bash
# Lesson entry point of the editor lab: prepare.sh --list | prepare.sh [LESSON].
# Runs as the learner in the practice root (~/practice). Safe to repeat: every lesson rewrites
# its own files from nothing and touches nothing else.
# Reader command: lab prepare editor [LESSON]
#
# Lessons (the starting state each one gives, in ~/practice; exact bytes, every line ends in LF
# unless a lesson says otherwise):
#   words      pos.txt (abc def), dw.txt, 3dw.txt, rw.txt, cw.txt (each: This is a word and so is this.),
#              rx.txt (This is a wothis.): the one-line files of the Command Me section
#   word       word.txt (This is a word and so is this.): what the Step 6 Try it makes with echo
#   quit       q.txt (abcd), q2.txt (abc), undo.txt (one, two, three, four), arrow.txt (This is a word and so is this.)
#   insert     ins.txt (alpha beta / gamma delta)
#   registers  dd.txt (two lines), p.txt (line one / line two), d3.txt (a b c d e, five lines),
#              y5.txt (one two three four five six seven)
#   move       move.txt: the three lines of the "move around" Try it
#   lines      lines.txt: the two lines of the cut-and-paste Try it
#   this       this.txt: the five-line sample text of the substitute section
#   template   gen.txt (from here / From there / from from): a file for the template :1,$s/from/to/gi
#   anchors    anchors.txt: the five "Finally!" lines (the start of the line-anchor Try it)
#   marks      marks.txt: the five-line file of the marks Try it
#   fruit      fruit.txt: pear cherry banana apple zebra melon, one per line
#   crlf       Agenda.md: two lines, a and b, each ending in CR LF (bytes 61 0d 0a 62 0d 0a)
#   tabs       tabs.txt: name TAB value / TAB indented / plain
#   notes      notes.txt: one line (line one); nano.txt does not exist
#   sql        mysqlbak.sql: the two-line stand-in for the MySQL backup
set -eu
lesson=${1:-words}

w() { # FILE LINE...   write the lines, each ending in LF
    local f=$1; shift
    printf '%s\n' "$@" > "$f"
}

case $lesson in
    --list)
        printf '%s\n' words word quit insert registers move lines this template anchors marks fruit crlf tabs notes sql
        ;;
    words)
        w pos.txt 'abc def'
        for f in dw.txt 3dw.txt rw.txt cw.txt; do w "$f" 'This is a word and so is this.'; done
        w rx.txt 'This is a wothis.'
        echo "prepared editor/words: pos.txt dw.txt 3dw.txt rw.txt cw.txt rx.txt"
        ;;
    word)
        w word.txt 'This is a word and so is this.'
        echo "prepared editor/word: word.txt"
        ;;
    quit)
        w q.txt abcd
        w q2.txt abc
        w undo.txt one two three four
        w arrow.txt 'This is a word and so is this.'
        echo "prepared editor/quit: q.txt q2.txt undo.txt arrow.txt"
        ;;
    insert)
        w ins.txt 'alpha beta' 'gamma delta'
        echo "prepared editor/insert: ins.txt"
        ;;
    registers)
        w dd.txt 'This is a word and so is this.' 'This is a new line.'
        w p.txt 'line one' 'line two'
        w d3.txt a b c d e
        w y5.txt 'one two three four five six seven'
        echo "prepared editor/registers: dd.txt p.txt d3.txt y5.txt"
        ;;
    move)
        w move.txt 'This is a word and so is this.' 'This is a new line.' 'A last line, with foo and foo.'
        echo "prepared editor/move: move.txt"
        ;;
    lines)
        w lines.txt 'This is a word and so is this.' 'This is a new line.'
        echo "prepared editor/lines: lines.txt"
        ;;
    this)
        w this.txt 'This is a new line' 'This is a word' 'and so is this' 'This and thus' 'This and this and this'
        echo "prepared editor/this: this.txt"
        ;;
    template)
        w gen.txt 'from here' 'From there' 'from from'
        echo "prepared editor/template: gen.txt"
        ;;
    anchors)
        w anchors.txt 'that is a new line' 'that is a word' 'and so is that' 'that and thus' 'that and that and that'
        echo "prepared editor/anchors: anchors.txt"
        ;;
    marks)
        w marks.txt 'This is a line' 'This is also a line' 'This, too' 'This is next' 'This is last'
        echo "prepared editor/marks: marks.txt"
        ;;
    fruit)
        w fruit.txt pear cherry banana apple zebra melon
        echo "prepared editor/fruit: fruit.txt"
        ;;
    crlf)
        printf 'a\r\nb\r\n' > Agenda.md
        echo "prepared editor/crlf: Agenda.md (CRLF line ends)"
        ;;
    tabs)
        printf 'name\tvalue\n\tindented\nplain\n' > tabs.txt
        echo "prepared editor/tabs: tabs.txt"
        ;;
    notes)
        w notes.txt 'line one'
        rm -f nano.txt
        echo "prepared editor/notes: notes.txt (nano.txt removed)"
        ;;
    sql)
        w mysqlbak.sql "INSERT INTO options VALUES ('siteurl','http://www.mysite.com');" '-- odd name wwwXmysiteYcom'
        echo "prepared editor/sql: mysqlbak.sql"
        ;;
    *)
        echo "prepare.sh: unknown lesson $lesson (try --list)" >&2
        exit 1
        ;;
esac
