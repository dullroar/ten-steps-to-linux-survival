#!/bin/bash
# Lesson entry point of the search lab: prepare.sh --list | prepare.sh [LESSON].
# Runs as the learner in the practice root (~/practice). Safe to repeat: every
# lesson rebuilds its own files from nothing and touches nothing else.
# Reader command: lab prepare search [LESSON]
#
# Lessons (the starting state each one gives, in ~/practice):
#   scratch       an empty directory scratch/ (the book's "empty scratch directory")
#   invoices      the file invoices: 11 sorted lines of Invoices/* (Step 4 builds it)
#   filecheckers  FileCheckers/ with otschecker, pdfchecker and README.md (Step 4)
#   chain         scratch/ holding a.txt, b.txt and the stub ./mycmd (Step 5 pipeline)
set -eu
lesson=${1:-scratch}

make_scratch() { rm -rf -- scratch; mkdir scratch; }

case $lesson in
    --list)
        printf '%s\n' scratch invoices filecheckers chain
        ;;
    scratch)
        make_scratch
        echo "prepared search/scratch: ~/practice/scratch is empty"
        ;;
    invoices)
        cat Invoices/* | sort > invoices
        echo "prepared search/invoices: ~/practice/invoices has $(wc -l < invoices) lines"
        ;;
    filecheckers)
        rm -rf -- FileCheckers
        mkdir -p FileCheckers
        echo '# pdfinfo, too. If pdfinfo thinks it is junk' > FileCheckers/otschecker
        echo 'pdfinfo=`pdfinfo "$1"`' > FileCheckers/pdfchecker
        echo 'nothing to see' > FileCheckers/README.md
        echo "prepared search/filecheckers: ~/practice/FileCheckers has 3 files"
        ;;
    chain)
        make_scratch
        printf '%s\n' 'dir\one' > scratch/a.txt
        printf '%s\n' 'dir\two' > scratch/b.txt
        printf '%s\n' '#!/bin/bash' 'echo "mycmd got: $1"' > scratch/mycmd
        chmod u+x scratch/mycmd
        echo "prepared search/chain: ~/practice/scratch holds a.txt, b.txt and ./mycmd"
        ;;
    *)
        echo "prepare.sh: unknown lesson $lesson (try --list)" >&2
        exit 1
        ;;
esac
