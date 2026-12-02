# About This Curriculum

*Ten Steps to Linux Survival Curriculum* is the route through a set of three volumes. This page tells you what the three are and how to get the lab that the route uses.

## The three volumes

Each volume is a PDF and an EPUB. They have fixed names, and every volume prints them, so you can find the other two from the one you hold.

File names are given without the extension (`.pdf` or `.epub`).

- *Ten Steps to Linux Survival* (the book): `TenStepsToLinuxSurvival`
- *Ten Steps to Linux Survival Study Guide* (the practice units): `TenStepsToLinuxSurvivalStudyGuide`
- *Ten Steps to Linux Survival Curriculum* (this volume): `TenStepsToLinuxSurvivalCurriculum`

Download them from the releases of the book's repository, `https://github.com/dullroar/ten-steps-to-linux-survival/releases`. The repository holds the same six files in its `build/pdf` and `build/epub` folders.

A PDF or an EPUB holds one volume, so a pointer to another volume cannot be a link. It is printed as the volume title and the name of the place, for example *Ten Steps to Linux Survival*, section "Looking at Files", or *Ten Steps to Linux Survival Study Guide*, unit U-Step02. Open that volume and look for the name. A guide unit prints its ID in its heading (`Unit U-Step02`). A module of this curriculum prints its ID the same way (`Module M06`).

## Get the repository and open the lab

The practice lab runs on your own computer (the host). You need a Docker engine that you can reach from a terminal, and Bash. The first build needs the network, because it downloads packages once.

*Host shell:*

```sh
git clone https://github.com/dullroar/ten-steps-to-linux-survival
cd ten-steps-to-linux-survival
bash exercises/linux/env/docker.sh build
bash exercises/linux/env/docker.sh shell start
```

The Docker quick start is in the file `exercises/linux/README.md` of the repository. The next chapter of this volume, "Audience and prerequisites", says what else you need.

## Credits and license

*Ten Steps to Linux Survival* is by Jim Lehmer, and this curriculum and the study guide go with it. All three volumes are licensed under a [Creative Commons Attribution-ShareAlike 4.0 International License](http://creativecommons.org/licenses/by-sa/4.0/).
