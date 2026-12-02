"""Sorting, copying, moving and removing (rows 058-122)."""
from engine import R, Scenario
from _h import printed

INV = ["ElevatorTrucks", "FarmCombines", "FarmTractors"]
TRUCKS = ["Truck   brakes  200", "Truck   tires   400", "Truck   tires   400", "Truck   tires   400", "Truck   winch   100"]
ALL_11 = TRUCKS + ["Combine motor   1500", "Combine brakes  400", "Combine tires   2500",
                   "Tractor motor   1000", "Tractor brakes  300", "Tractor tires   2000"]
UNIQUE_8 = ["Truck   winch   100", "Truck   brakes  200", "Tractor brakes  300", "Truck   tires   400",
            "Tractor motor   1000", "Combine motor   1500", "Tractor tires   2000", "Combine tires   2500"]

# The book prints `sort -k 3 *` with Combine brakes before the three Truck tires lines. In the
# reader image (en_US.UTF-8, glibc 2.39) the equal-amount lines come out in another order.
K3_PRINTED = printed("sort -k 3 *")
K3_ACTUAL = K3_PRINTED[:7] + ["Truck   tires   400"] * 3 + ["Combine brakes  400"]

sorting = Scenario("files/sorting", "sorting", [
    R("C-Step02-058", "cd Invoices/", out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/Invoices" ]']),
    R("C-Step02-059", "ls", out=INV),
    R("C-Step02-060", "cat ElevatorTrucks", out=printed("cat ElevatorTrucks")),
    R("C-Step02-061", "cat *", out=printed("cat *")),
    R("C-Step02-062", "sort *", out=printed("sort *")),
    R("C-Step02-063", "sort -k 2 *", out=printed("sort -k 2 *")),
    R("C-Step02-064", "sort -k 3 *", out=K3_ACTUAL,
      py=[lambda r: r.lines != K3_PRINTED and r.lines[:7] == K3_PRINTED[:7]],
      detail="the order of the four 400 lines differs from the printed text (historical output)"),
    R("C-Step02-065", "sort -k 3 -n *", out=printed("sort -k 3 -n *")),
    R("C-Step02-066", "sort -k 3 -n * | tail -n 3", out=printed("sort -k 3 -n * | tail -n 3")),
    R("C-Step02-067", "sort -k 3 -n -u *", out=printed("sort -k 3 -n -u *"), py=[lambda r: len(r.lines) == 8]),
    R("C-Step02-068", "sort --key 3 --numeric-sort --unique *",
      out=printed("sort --key 3 --numeric-sort --unique *"),
      sh=['[ "$(sort --key 3 --numeric-sort --unique *)" = "$(sort -k 3 -n -u *)" ]']),
    # the Try it, from the practice directory
    R("C-Step02-069", "cd Invoices", pre=["cd ~/practice"], out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/Invoices" ]']),
    R("C-Step02-070", "cd Invoices", pre=["cd ~/practice"], out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/Invoices" ]']),
    R("C-Step02-071", "cat * | wc -l", out=["11"]),
    R("C-Step02-072", "sort * | head -n 2", out=["Combine brakes  400", "Combine motor   1500"]),
    R("C-Step02-073", "sort -b -k 3 * | head -n 4",
      out=["Truck   winch   100", "Tractor motor   1000", "Combine motor   1500", "Truck   brakes  200"]),
    R("C-Step02-074", "sort -k 3 -n * | head -n 3", out=["Truck   winch   100", "Truck   brakes  200", "Tractor brakes  300"]),
    R("C-Step02-075", "sort -k 3 -n * | tail -n 3", out=["Combine motor   1500", "Tractor tires   2000", "Combine tires   2500"]),
    R("C-Step02-076", "sort -k 3 -n -u *", out=UNIQUE_8),
    R("C-Step02-077", "sort --key 3 --numeric-sort --unique *", out=UNIQUE_8),
    R("C-Step02-078", "cat * | wc -l", out=["11"],
      sh=['[ "$(sort -b -k 3 * | sed -n 1p)" = "Truck   winch   100" ]',
          # text sort: 100, 1000, 1500 before 200 ...
          '[ "$(sort -b -k 3 * | sed -n 2,3p | tr -s " " | tr "\\n" "|")" = "Tractor motor 1000|Combine motor 1500|" ]',
          '[ "$(sort -b -k 3 * | sed -n 4p)" = "Truck   brakes  200" ]',
          # ... numeric sort: 200 before 1500
          '[ "$(sort -k 3 -n * | sed -n 2p)" = "Truck   brakes  200" ]',
          '[ "$(sort -k 3 -n * | sed -n 8p)" = "Tractor motor   1000" ]',
          '[ "$(sort -k 3 -n -u * | wc -l)" = 8 ]',
          '[ "$(sort --key 3 --numeric-sort --unique * | wc -l)" = 8 ]']),
    R("C-Step02-079", "LC_ALL=C sort -k 2 * | head -n 2; LC_ALL=C sort -b -k 2 * | head -n 2",
      out=["Truck   brakes  200", "Truck   tires   400", "Truck   brakes  200", "Tractor brakes  300"]),
])



# ---- copying and moving --------------------------------------------------------
TWO = ["one", "two"]
copying = Scenario("files/copying", "copying", [
    R("C-Step02-080", "cp diary.txt diary.bak", pre=["cd ~/sandbox/cp-demo"], out=[], err=[],
      sh=["cmp diary.txt diary.bak", '[ "$(cat diary.bak)" = "dear diary" ]']),
    R("C-Step02-081", "cp -r thisdir thatdir", pre=["cd ~/sandbox/cpr-demo"], out=[], err=[],
      pre_sh=["[ ! -e thatdir ]"], sh=['[ "$(ls thatdir)" = "$(printf "one\\ntwo")" ]']),
    R("C-Step02-082", "cp --recursive thisdir thatdir", pre=["cd ~/sandbox/cpr-demo", "rm -rf thatdir"], out=[], err=[],
      sh=['[ "$(ls thatdir)" = "$(printf "one\\ntwo")" ]', "[ ! -e thatdir/thisdir ]"]),
    R("C-Step02-083", "mv thismonth.log lastmonth.log", pre=["cd ~/sandbox/mv-demo"], out=[], err=[],
      sh=["[ ! -e thismonth.log ]", "test -e lastmonth.log", '[ "$(ls *.log)" = lastmonth.log ]']),
    # the Try it, from ~/practice/Invoices
    R("C-Step02-085", "cd ..", pre=["cd ~/practice/Invoices"], out=[], err=[], sh=['[ "$PWD" = "$HOME/practice" ]']),
    R("C-Step02-086", "cd ..", pre=["cd ~/practice/Invoices"], out=[], err=[], sh=['[ "$PWD" = "$HOME/practice" ]']),
    R("C-Step02-087", "mkdir scratch", out=[], err=[], pre_sh=["[ ! -e scratch ]"],
      sh=['[ -d scratch ]', '[ -z "$(ls -A scratch)" ]']),
    R("C-Step02-088", "cd scratch", out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/scratch" ]']),
    R("C-Step02-089", 'echo "dear diary" > diary.txt', out=[], err=[], sh=['[ "$(cat diary.txt)" = "dear diary" ]']),
    R("C-Step02-090", "cp diary.txt diary.bak", out=[], err=[], sh=["test -f diary.bak"]),
    R("C-Step02-091", "cmp diary.txt diary.bak", out=[], err=[]),
    R("C-Step02-092", "mkdir thisdir", out=[], err=[], sh=["[ -d thisdir ]"]),
    R("C-Step02-093", "touch thisdir/one thisdir/two", out=[], err=[],
      sh=["[ -f thisdir/one -a ! -s thisdir/one ]", "[ -f thisdir/two -a ! -s thisdir/two ]"]),
    R("C-Step02-094", "cp -r thisdir thatdir", out=[], err=[], sh=['[ "$(ls thatdir)" = "$(printf "one\\ntwo")" ]']),
    R("C-Step02-095", "cp --recursive thisdir thatdir2", out=[], err=[],
      sh=['[ "$(ls thatdir2)" = "$(printf "one\\ntwo")" ]']),
    R("C-Step02-096", "ls thatdir thatdir2", out=["thatdir:"] + TWO + ["", "thatdir2:"] + TWO),
    R("C-Step02-097", "touch thismonth.log", out=[], err=[], sh=["[ -f thismonth.log -a ! -s thismonth.log ]"]),
    R("C-Step02-098", "mv thismonth.log lastmonth.log", out=[], err=[],
      sh=["[ ! -e thismonth.log ]", "[ -e lastmonth.log ]"]),
    R("C-Step02-099", "ls *.log", out=["lastmonth.log"]),
    R("C-Step02-100", "ls *.log", out=["lastmonth.log"],
      sh=['[ -z "$(cmp diary.txt diary.bak 2>&1)" ]', '[ "$(ls thatdir)" = "$(printf "one\\ntwo")" ]',
          '[ "$(ls thatdir2)" = "$(printf "one\\ntwo")" ]']),
    R("C-Step02-101", "mv diary.bak old.txt", out=[], err=[],
      sh=["[ ! -e diary.bak ]", '[ "$(cat old.txt)" = "dear diary" ]', "cmp diary.txt old.txt"]),
])

# ---- removing -------------------------------------------------------------------
FOUR = ["Bibliography.bak", "Bibliography.doc", "Dissertation.bak", "Dissertation.doc"]
BAK_DIAG = r"cannot remove '\.bak': No such file or directory"
removing = Scenario("files/removing", "removing", [
    R("C-Step02-102", "rm desktop.ini", pre=["cd ~/sandbox/rm-one"], pre_sh=["test -e desktop.ini"],
      out=[], err=[], sh=["[ ! -e desktop.ini ]"]),
    R("C-Step02-103", "cd MyDissertation/", pre=["cd ~/sandbox/oops"], out=[], err=[],
      sh=['[ "$PWD" = "$HOME/sandbox/oops/MyDissertation" ]']),
    R("C-Step02-104", "ls", out=FOUR),
    R("C-Step02-105", "rm * .bak", out=[], diag=BAK_DIAG, err_re=[r"^rm: "],
      sh=['[ -z "$(ls -A)" ]']),
    R("C-Step02-106", "ls", out=[], err=[]),
    R("C-Step02-107", "ls *.bak", pre=["cd ~/sandbox/bak"], out=["Citations.bak", "Dissertation.bak"],
      sh=["test -e Thesis.doc"]),
    # the Try it: delete only inside scratch
    R("C-Step02-108", "touch desktop.ini", pre=["cd ~/practice/scratch"], out=[], err=[], sh=["test -f desktop.ini"]),
    R("C-Step02-109", "touch desktop.ini", pre=["rm -f desktop.ini"], out=[], err=[],
      sh=["[ -f desktop.ini -a ! -s desktop.ini ]"]),
    R("C-Step02-110", "rm desktop.ini", out=[], err=[], sh=["[ ! -e desktop.ini ]"]),
    R("C-Step02-111", "mkdir MyDissertation", out=[], err=[], sh=["[ -d MyDissertation ]"]),
    R("C-Step02-112", "cd MyDissertation", out=[], err=[], sh=['[ "$PWD" = "$HOME/practice/scratch/MyDissertation" ]']),
    R("C-Step02-113", "touch Bibliography.bak Bibliography.doc Dissertation.bak Dissertation.doc", out=[], err=[],
      sh=['[ "$(ls)" = "$(printf "Bibliography.bak\\nBibliography.doc\\nDissertation.bak\\nDissertation.doc")" ]']),
    R("C-Step02-114", "rm * .bak", out=[], diag=BAK_DIAG, sh=['[ -z "$(ls -A)" ]']),
    R("C-Step02-115", "ls", out=[], err=[]),
    R("C-Step02-116", "ls", out=[], err=[]),
    R("C-Step02-117", "touch Bibliography.bak Bibliography.doc Dissertation.bak Dissertation.doc", out=[], err=[],
      sh=['[ "$(ls | wc -l)" = 4 ]']),
    R("C-Step02-118", "ls *.bak", out=["Bibliography.bak", "Dissertation.bak"]),
    R("C-Step02-119", "rm *.bak", out=[], err=[], sh=["[ ! -e Bibliography.bak -a ! -e Dissertation.bak ]"]),
    R("C-Step02-120", "ls", out=["Bibliography.doc", "Dissertation.doc"]),
    R("C-Step02-121", "ls", out=["Bibliography.doc", "Dissertation.doc"]),
    R("C-Step02-122", "rm -rf *; ls", out=[], err=[], sh=['[ -z "$(ls -A)" ]']),
])

SCENARIOS = [sorting, copying, removing]
