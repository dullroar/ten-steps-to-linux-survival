# About This Study Guide

*Ten Steps to Linux Survival Study Guide* is the hands-on part of a set of three volumes. The book tells the story. This guide gives you one practice unit for each chapter: what to predict, the exact commands to type in a practice lab, the output to expect, a variation that goes wrong on purpose and a question to check yourself. The curriculum puts the units in order, with times, checkpoints and a capstone.

## The three volumes

Each volume is a PDF and an EPUB. They have fixed names, and every volume prints them, so you can find the other two from the one you hold.

File names are given without the extension (`.pdf` or `.epub`).

- *Ten Steps to Linux Survival* (the book): `TenStepsToLinuxSurvival`
- *Ten Steps to Linux Survival Study Guide* (this volume): `TenStepsToLinuxSurvivalStudyGuide`
- *Ten Steps to Linux Survival Curriculum* (the route and the capstone): `TenStepsToLinuxSurvivalCurriculum`

Download them from the releases of the book's repository, `https://github.com/dullroar/ten-steps-to-linux-survival/releases`. The repository holds the same six files in its `build/pdf` and `build/epub` folders.

A PDF or an EPUB holds one volume, so a pointer to another volume cannot be a link. It is printed as the volume title and the name of the place, for example *Ten Steps to Linux Survival*, section "Looking at Files", or *Ten Steps to Linux Survival Study Guide*, unit U-Step02. Open the other volume and look for that name. A unit prints its ID in its heading (`Unit U-Step02`), and a curriculum module prints its ID the same way (`Module M06`). Pointers to places in this volume are ordinary links.

## How to use this guide

1. Read a chapter in the book.
2. Open the lab (see below) and work the unit that goes with the chapter. Every unit has the same moves: **predict**, **run**, **observe**, **explain**, **log**. Write down what you expect before you press Enter, then compare.
3. Keep one line for each unit in a log file on your own computer: your `Prediction`, what you `Observed` and `Why` it differed.
4. When you are not sure what to do next, follow the curriculum.

The units are in seven parts, in the order of the book: [Getting Started](start.md#u-step-1), [Files and Directories](files.md#u-step02), [Search: find, grep and pipes](search.md#u-step03), [Editor: vi, nano and sed](editor.md#u-step06), [The Whole Wide World](network.md#u-step07), [Processes, Logs and Help](operations.md#u-step08) and [And So On](admin.md#u-step10). Each link goes to the first unit of its part.

## Get the repository and open the lab

The lab runs on your own computer (the host), not on a server. You need a Docker engine that you can reach from a terminal, and Bash to type the launcher commands. On Windows, use a Linux terminal such as the one in WSL. The first build needs the network, because it downloads packages once. After that the lab has no network.

*Host shell:*

```sh
git clone https://github.com/dullroar/ten-steps-to-linux-survival
cd ten-steps-to-linux-survival
bash exercises/linux/env/docker.sh build
bash exercises/linux/env/docker.sh shell start
```

The first two lines get the repository (the "book directory") and go into it. The `build` line is needed once. The `shell` line opens a practice shell inside a new container, and the word after `shell` names the lab group. Each part of this guide names its own group in its first `Host shell:` block. If you cannot use `git`, download the repository as an archive from the same address, unpack it and open a terminal in its top folder.

Inside the lab, the prompt looks like `learner@lab:~/practice$`. Typing `exit` removes the container and everything you did in it. The Docker quick start is in the file `exercises/linux/README.md` of the repository.

## Where each command runs

Every code block in this guide has a label.

- *Host shell:* is your own computer's terminal, in the book directory. You use it only to build and open the lab.
- *Container Bash:* is the Bash prompt inside the practice lab. Nothing you do there touches your computer.
- *Output:* is what the lab printed when this guide was written. Dates, sizes, numbers and process lists differ on your machine, and each unit says which.

Long lines in this PDF or EPUB wrap at the edge of the page. A wrapped line in a PDF code block is marked with a small arrow at the start of the continued line. Type it as one line.

## Credits and license

*Ten Steps to Linux Survival* is by Jim Lehmer, and this study guide and the curriculum go with it. All three volumes are licensed under a [Creative Commons Attribution-ShareAlike 4.0 International License](http://creativecommons.org/licenses/by-sa/4.0/).
